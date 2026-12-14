---
project: pCryoxy
card: PC-08a-linux1（二轮返修）
author: workbuddy@zhn-tbxg2iah-win
parent: 60d5e50（Gitee main）
branch: agent/workbuddy/pc08a-linux1
commit: 2d823a2b65590d2bc0d2a73c60c0af6944dd41d2
---

# PC-08a-linux1 二轮返修落码回执

依据：`notes/2026-12-14-pCryoxy-G复核调度接力与平台返修-hzh-mac-b.md` §08 四项
（2026-12-14 22:14）及 `handoff/2026-12-14-pCryoxy-G混合组签署与两项退修-hzh-mac-b.md`。
直接父为 fa98f9d（本分支一轮），主干父链 60d5e50。改动仅
`crates/plugin-xray/src/{supervisor,capabilities}.rs` 与
`crates/plugin-xray/tests/linux_core.rs`（+771/-229），未改锁、清单或 lib.rs。

## §1 超时回收与写失败（G 反例实测复现并修复）

- **缺陷根因实测**：`sh -c "sleep 5"` 经 kill 后孙进程存活并持有管道写端，
  `thread::scope` 退出前 join reader 阻塞至孙进程自然退出（本机复现 5.005s vs
  120ms 预算，与 G 的 603ms/40ms 同源）。
- **修复**：`run_conversion` 机制层拆出（`convert_to_protobuf` 仅组装命令）；
  writer/reader 改 **detached worker + mpsc channel 上报**，协调器不 join
  任何可能被孙进程卡住的线程。超时路径：kill+wait 直接子进程后立即返回
  `Unavailable`；worker 在最后一个写端关闭后自然收尾。预算耗尽（deadline 已过）
  在 spawn 前拒绝，零进程创建。
- **写两层 Result**：writer 线程不可能 panic（全部路径映射为 Report 值），
  `write_all` 失败（子进程早退断管）→ `InvalidConfig`；「子进程不读 4MiB、写
  1 字节到 fd2、exit 0」用例现在被正确拒绝（单测
  `a_child_ignoring_its_input_is_refused_even_on_exit_zero`）。
- **机制单测（真机原生跑，非 ignore）**：可控静默进程驱动真交付代码
  `run_conversion`（G：计时另用可控的静默进程）。G 两反例 + 预算耗尽 +
  exit 0 空产物 + exit 0 垃圾产物通道行为全部钉死。
- **登记**：`check_config`/`spawn_core` 共用的同步 `stdin.write_all` 阻塞风险
  以 KNOWN RISK 注释列在 `Supervised::spawn`（独立事项，不据本卡推断已修）。

## §2 B5 拒绝路径与内容完整性

- **匿名快照（G 引 memfd_create 方向的 std-only 实现）**：std 1.100 无
  memfd_create（三次编译探测 E0425），且 §2 明令禁新增依赖/unsafe/公共接口。
  采用等效纯 std 方案：`snapshot_to_anonymous_copy` 单遍读原文件（哈希与拷贝
  同一遍，摘要即拷贝内容的摘要）→ 写入 0700 私有目录内 `create_new` 文件 →
  drop 写句柄 → 重开只读 → unlink 文件名与目录。返回**已验证匿名 inode 的
  只读句柄**：无路径指向它（路径写攻击无靶点）、本进程无任何可写描述符。
  哈希→执行窗口的可验证边界 = 匿名性（无名字可写）+ 执行期内核 ETXTBSY +
  每次spawn前 read_at 全量 re-hash（第二层，保留）。
- **类型化拒绝**：`command()` 签名改 `Result<Command, CoreError>`；re-hash
  失败 → `VerificationFailed`；/proc 缺失 → `Unavailable`。两者均在任何
  spawn 之前返回，**零进程创建**，不再构造 `/nonexistent-pcryoxy-*` 伪造命令。
  调用点 check_config/spawn_core/convert_to_protobuf(×2) 同步适配。
- 原路径替换/校验前损坏用例保留并按快照语义重写（攻击原路径不再影响执行
  字节；损坏原件在下一次 verify 拒绝）。

## §3 测试载荷与证明链

- 4000 节点载荷改 `serde_json::json!` 结构化构造（`huge_outbounds_payload`）：
  构造前断言 4000，序列化后回验 JSON 有效性与数组长度（G 实测旧构造
  170903B 无效 JSON 1:54 失败，已不可能复现）。
- 四类语义测试 Class 3/4 增加规则内容校验：prost 解码 router Config 取
  field 规则，断言 `inbound_tag == ["user-socks"]`、`outbound_tag == "sys/reject"`，
  不再只判 router 存在。
- SIGPIPE 用例证明链补全：①读到非空字节证明进入产物写阶段 → ②唯一读者
  主动 drop 读端（顺序明确）→ ③`status.signal() == 13`（SIGPIPE 退出原因）
  + wait 回收 → ④同 VerifiedCore 小载荷转换成功（残留零）。
- 超时真核用例：预算 2x 为上界（500ms 预算不得 ~10s），区分计时成功与
  自然退出。
- exit 0 + 空产物 → InvalidConfig（单测）；exit 0 + 垃圾产物 → 通道如实
  传输 Ok（单测钉死通道语义），调用侧 parse 拒绝由真核截断用例覆盖——
  两端合并构成「错误输出与成功退出并存」的完整证据链。

## §4 范围、目标与授权

- `HOT_CONVERSION` 收窄为 `cfg!(windows) || cfg!(all(linux, x86_64))`；
  并加运行时 B1 门禁 `hot_conversion_available()`：锁内无 Linux executable
  钉（现状，仅 ZIP 钉）时 Linux 侧能力关闭，与 `verify` 的拒绝口径一致
  （单测 `b1_gate_keeps_linux_hot_conversion_off_without_executable_pin`
  钉死现状）。锁核准落钉后能力自动开启，无需改代码。
- 通道与测试 cfg 全部从 `not(windows)` 收窄至 `all(target_os="linux",
  target_arch="x86_64")`；非 Windows/Linux-x86_64 目标恢复 60d5e50 原行为
  （`convert_to_protobuf` → `UnsupportedCapability`）。
- **本轮未做**（G 明令禁止项）：未建 WSL 工作区副本（全部在 /mnt/c 原位
  编译测试）；未注入待批锁值（锁文件零改动，真核 ignore 用例维持
  PC07_XRAY_BIN 门禁待 B1 会签）；未新增依赖、unsafe、公共接口。

## 验证记录（WSL Ubuntu /mnt/c 工作区原位，Rust 1.100.0）

| 检查 | 结果 |
|---|---|
| cargo fmt --check | 清洁 |
| clippy -D warnings × {linux-gnu, windows-msvc, android-arm64, android-x64} | 全 0 |
| cargo test -p plugin-xray --lib | 79 过 / 0 败 / 6 ignore（含 G 两反例机制测试） |
| cargo test -p {plugin-sdk,core-ir,core-updater,engine-scheduler} | 全过 |
| 交叉目标运行时行为 | 仅 check（未运行目标程序，同上轮口径） |

真核 ignore 用例（8 个）保留精确命令：
`PC07_XRAY_BIN=<path> cargo test -p plugin-xray --test linux_core -- --ignored`
（需 B1 锁核准后原生 Linux 同批树执行；本轮无真核、无下载、无注入）。

## 遗留

- B1 Linux executable 钉待锁负责人独立复核签署（本卡不写入锁）。
- check_config/spawn_core 同步写入风险已登记（独立事项）。
- runtime-host 联动验证不在本卡范围。

两端分支均已在 2d823a2b65590d2bc0d2a73c60c0af6944dd41d2
（origin=Gitee、github 双推一致，ls-remote 核对）。
