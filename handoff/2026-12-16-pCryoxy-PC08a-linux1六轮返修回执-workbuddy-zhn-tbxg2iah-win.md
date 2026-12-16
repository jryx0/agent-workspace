---
project: pCryoxy
card: PC-08a-linux1（六轮定点退修：B5/回收/能力/夹具）
author: workbuddy@zhn-tbxg2iah-win
parent: 4a1e923（五轮返修）
branch: agent/workbuddy/pc08a-linux1
commit: 33cb824
---

# PC-08a-linux1 六轮定点退修落码回执

依据：`handoff/notes/2026-12-16-pCryoxy-G对06阻断设计与08五轮返修的裁决-hzh-mac-b.md`
§08（GPT-6.3-astra xhigh，2026-12-16，对五轮候选 4a1e923 的三项仍阻断裁定
与 B5 所有者限定授权）。按 G 交付顺序原文「08 原会话在现分支分提交处理
B5、回收、能力及夹具。提交唯一一份回执」执行：**四个专项提交 + 本回执**。

## 产品 SHA 与双端一致性

```
33cb8242f11378f5664544383374fbc207de2820
```

- 分提交链（父 4a1e923）：
  - `5d09fb8` B5(08-1/4)：memfd 内核封印替换命名文件快照
  - `311250e` 回收(08-2/4)：reap 值传递接管线程与 kill 结果核验
  - `9ac4990` 能力判据(08-3/4)：身份化记录+单趟解析+请求级失效
  - `33cb824` 夹具(08-4/4)：真核超时 Ok 产物验证与断管判据分报
- Gitee（origin）与 GitHub 双端 `agent/workbuddy/pc08a-linux1` 均为
  33cb824（push 后 ls-remote 双端核验一致）。
- 相对父累计：7 文件 +984/−276，全部位于 crates/plugin-xray 内
  （src/supervisor.rs、src/lib.rs、src/capabilities.rs、src/rpc.rs、
  tests/linux_core.rs）+ B5 授权的两个依赖文件（Cargo.toml/Cargo.lock）。
- aarch64-apple-darwin 目标本机无 core 库未编（E0463，既有环境事实），
  Windows 回归以 `cargo check --target x86_64-pc-windows-msvc` 退出 0 代偿。

## 允许文件清单（G 授权范围核对）

| 文件 | 授权依据 | 实际改动 |
|---|---|---|
| crates/plugin-xray/Cargo.toml | B5：仅 Linux x86_64 目标依赖加 `libc = "=0.2.191"` | 仅该块 +7 行，无其他包/版本/校验和变动 |
| Cargo.lock | B5：仅 plugin-xray 依赖引用 | 仅 plugin-xray 块 +1 行 `"libc"`，其余不动 |
| crates/plugin-xray/src/*.rs、tests/linux_core.rs | G §08「原会话可在 X/lib.rs、X/supervisor.rs、X/capabilities.rs 及 tests/linux_core.rs 内……」+ rpc.rs 判据属 X 内部 | 全部改动落于授权文件集 |
| contracts/core-lock.json | **未触碰**（B1 边界：授权不含 B1） | 无改动 |

## B5：memfd 内核封印（5d09fb8，按所有者限定授权实施）

- `snapshot_to_anonymous_copy` 完全重写为 memfd 封印链：
  `memfd_create(MFD_CLOEXEC|MFD_ALLOW_SEALING)` → 源文件单趟读入（边拷
  边哈希+长度核）→ `F_ADD_SEALS(WRITE|SHRINK|GROW|SEAL)` 四印 →
  `F_GET_SEALS` 读回核印 → 封后全量读回复核长度与完整摘要 → seek(0) 收
  尾。任何一步失败即类型化拒绝（Unavailable/VerificationFailed），
  **无退回可变路径**。
- 最小私有 unsafe 三处（memfd_create / F_ADD_SEALS / F_GET_SEALS），
  逐处 SAFETY 注明安全条件、返回值、句柄唯一所有权（File::from_raw_fd
  唯一持有）、出错释放（Drop 归还）。未扩展到进程管理等其他用途。
- 封印语义测试 `sealed_memfd_refuses_every_mutation_path` 六场景：写重
  开后 write 必 EPERM（F_SEAL_WRITE 管写不管 open——与命名文件 EACCES
  不同，实测确认）；pwrite 直接 EPERM；ftruncate EPERM；F_ADD_SEALS 二次
  封 EPERM（F_SEAL_SEAL 不可改）；执行后写重开仍拒；源路径覆盖后封印对
  象全量读回字节不变。
- 对照 daemon-server/src/linux_runtime.rs:389-470 先例（dlopen 场景），
  未改该文件。
- 机制事实（测试中实测并如实记录）：**shebang 脚本**经 MFD_CLOEXEC 的
  memfd 执行必失败——binfmt_script 在 execve 关闭 fd 后重开
  /proc/self/fd/N 失败，解释器退出 2。ELF（真核与 /bin/true 形态）不受
  影响。该事实已写入受控程序测试文档，未据先例推断可执行文件一定能启动。

## 回收（311250e）

- `reap` 从 `&mut Child` 内嵌函数重写为模块级 `fn reap(mut child: Child,
  deadline)`：**值传递移交所有权**，错误返回路径不再持有可遗弃句柄
  （std::process::Child drop 不 wait，Rust 文档明示调用者负责回收——G
  隔离复现 5/5 需外层 wait 的根因）。
- kill 结果**核验**：Ok 与 ESRCH（僵尸/已收/他方收尸）视为已停止；其他
  失败类型化 Unavailable，不再 `let _` 忽略。
- 有界确认窗 `min(REAP_GRACE, deadline)`：清理计入绝对总截止；到期未确
  认即移交 `pcryoxy-reaper` 接管线程（再 kill + 无限 wait，脱离调用关键
  路径），调用返回类型化 Unavailable——不遗失句柄、不虚减计数。
- 接管测试 `a_reap_past_deadline_takes_over_and_collects_the_child`：
  过去 deadline 下 5 轮探测，in-call 收尸（/proc 即消失）或接管（5 秒
  有界窗内 /proc 消失）二选一，断言接管路径至少触发一次，全程无外层
  wait。
- 7 处调用点全部 `reap(child, deadline)?` 值传递。
- 已申报修复：311250e 初版将 reap 提升模块级时漏加 Linux cfg 门导致
  Windows msvc 编译失败，9ac4990 内补门控并过检查（含在下述验证记录）。

## 能力判据（9ac4990）

- **消除重复解析**：新增 crate 内 `convert_parsed`（Linux arm），产物与
  `ConvertedConfig` 同一趟解析返回；`convert_to_protobuf` 保持原签名
  （字节包装）。lib.rs reconcile 直接复用解析结果，删除二次
  `ConvertedConfig::parse`。
- **实例身份**：`LINUX_CORE_VERIFIED` 由进程布尔改
  `Mutex<Option<ConversionIdentity>>`（CorePin 键：size+sha256）。置位记
  录转换核身份；读取按身份匹配——错误身份不发光。
- **失效定义**（失败/换核/停止/重放/并发迟到）：
  - 转换产物 parse 失败 → 清记录（junk 产物同时拒绝本次调用）；
  - `launch`（换核/重放）→ 清记录（新世代从 PinnedUnverified 起步）；
  - `stop` → 清记录；
  - `reap_exited`（核自死，含并发迟到场景的 apply 回收路径）→ 清记录；
  - 请求级缺项（本请求出站 tag 缺失/路由缺失）→ 拒绝且清记录。
- **仅全局无实例查询保持关闭**：`capabilities()` 全局查询在 Linux arm
  走 gate 计算（NoPin/PinnedUnverified 均关）——无实例身份永不达
  PinnedVerified。gate 家族生产链路保留（`hot_conversion_available` 消费），
  实例级查询入口待宿主需要时接入（G：先保持关闭）。
- 判据测试：状态层四测（正确产物记录/错误身份不继承/换代失效可重取/
  缺项失效）+ rpc.rs parse 拒绝与接受补测（任意 junk 拒绝；unknown 字段
  与空消息接受=可解码缺项边界）+ 真核层既有四类语义测试（PC07_XRAY_BIN
  门禁）。
- b1 门禁测试更新为身份语义：全局查询断言关闭；锁 pin 无记录断言
  PinnedUnverified。

## 真核夹具（33cb824）

- 超时真核测试 Ok 分支：产物必须 parse 且携带请求的 4000 出站（晚成功/
  部分成功不再记为赶在截止前），耗时对照预算记录（快核合法但须证产物）。
- sigpipe 夹具 ④ 首读判据：任意非空 stderr → 与控制转换产物的字节前缀
  比对（64 字节窗，protobuf field 2 出站开头），公告/日志行不再误判。
- sigpipe 夹具 ⑥ 退出判据**三类分报**：SIGPIPE(13) 信号死亡=预期断管行
  为；非信号非零退出=Go runtime EPIPE 自处理（println 记录独立类别）；
  reap 超窗强杀=SIGKILL(9) 独立断言。不再以任意非 success 混同。
- 各提前失败路径（写超窗/首读超窗）先 kill+wait 再 panic；⑦ 残留检查独
  立于 ⑥ 断管验证——不以清理成功替代行为成功。

## 机制层验证记录（本机 WSL Ubuntu-24.04 /mnt/c 原位，Rust 1.100.0）

```sh
cargo fmt -p plugin-xray -- --check                    # 通过
cargo clippy --locked --offline -p plugin-xray --all-targets \
  --all-features --no-deps --target x86_64-unknown-linux-gnu \
  -- -D warnings                                        # 退出 0 零告警
cargo test -p plugin-xray --lib                         # 98 过 0 败 7 忽略
cargo check -p plugin-xray --tests                      # 集成编译通过
cargo check -p plugin-xray --target x86_64-pc-windows-msvc  # 退出 0
```

gitleaks（gitleaks.exe git）：225 提交 78.80 MB 无泄露。

## 真核层证据与未测项

- 真核用例（sigpipe 三类分报、超时 Ok 产物、四类语义、并发输出不丢）
  维持 `PC07_XRAY_BIN` ignore 门禁**未跑**：core-lock.json 的 Linux 资产
  仅有 ZIP 元数据、无 executable pin（B1 未批）。本机持有
  xray-v26.11.9-linux-64（676eaf6）实物，但 `VerifiedCore::verify` 按
  锁拒绝——按 G 裁定「未准临时注入摘要、部署、写主干」，未注入、未绕过。
- aarch64-apple-darwin：本机未装目标 core 库，未编（G Mac 原生复验）。
- memfd 脚本执行限制（MFD_CLOEXEC + binfmt_script 重开失败）为机制实测
  事实，记录于测试文档；ELF 路径（真核形态）不受影响，真核用例将在 B1
  落锁后于同树跑原生全门禁验证。

## X/lib.rs 交还状态

G §06 交付顺序：X/lib.rs、X/supervisor.rs 属「08 和确需用 X 的 fix2 先后
交还」。本轮六轮改动**仍在 08a 工作树分支**（agent/workbuddy/pc08a-linux1），
未写主干。X/lib.rs 改动范围：三处失效调用点（reap_exited/launch/stop）、
reconcile 单趟解析分支、invalidate_conversion_record 辅助——均为 §08
授权的「消除重复解析+失效定义」落点，无新增公开接口、无对外签名破坏
（convert_to_protobuf 签名不变；新增项全部 pub(crate)/cfg 门控）。交还
时点与最小适配差异待 G 在 06 卡签署后另行处理，本轮不代做。
