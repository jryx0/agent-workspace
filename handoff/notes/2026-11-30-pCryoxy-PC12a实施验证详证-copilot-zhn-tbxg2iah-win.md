# PC-12a 实施验证详证

执行：copilot@zhn-tbxg2iah-win~zhn-x-w，2026-11-30。
批准：共享 `4813d2de5cf4f7ac4ec0d01b09bb71057023c3b6` §3 A1～A5。
工程：`4dc696b416c9edc3df198aa58eef912bd27d5c14`，基座 `e76d3ff7442b9ac7420ec6a7933313d4182fb423`。
状态仅为交付待终审，未合 main/结卡。再次 fetch/rebase 后基座未推进；PC-18a 并发约束仍有效。

## 1. 固定官方资产

候选 `20261119000536` release/tag API 均 404，按 A3 选择 2026-11 窗口内资产及校验文件完备的单一正式 tag `20261129235146`。没有使用 latest、Full 或本地重压缩文件充当官方资产。

- 发布：`2026-11-29T23:52:49Z`；tag commit `0f8082e3b11bbe8ee65f26de86cbd2e0d510c983`。
- datasetId：`geo-20261129235146-ae3b02e85eb67a54`；后缀来自两份 DAT 摘要串联后 SHA-256 前 16 位。
- 缓存：`~/.agent-tools/cache/pCryoxy/geo-20261129235146/`，保存 release/tag 元数据、两个原始 gzip、四个 `.sha256sum`、两个 DAT、仓库/GeoSite 工具 LICENSE、官方中英文 README、数据来源 README 与 release workflow。
- 核验后的两份 DAT 另归集到 `~/.agent-tools/cache/pCryoxy/`。三端脚本默认/显式使用独立固定基础包，不读取用户运行时数据。

| 实体 | 字节数 | SHA-256 |
|---|---:|---|
| geoip-lite.dat.gz | 549453 | c645efc9c90f28bf285c9f7a1b5d91d038a191491a4de97f615a6b341f46f372 |
| geoip.dat | 2155495 | 0763120a279eae74b2f7a4344fe9ff3abdee01b463419c6db967df97a815cbab |
| geosite.dat.gz | 2401051 | ede00a7fd33a5dba1afbb5628bad1ca5b30964f25b0aadef13f5de83de85c0f6 |
| geosite.dat | 7729108 | 808ec374760fafba52da740abd233cffa5c702ddda8cb3aa46058c16ecc21ebb |

独立复算与上游 checksum、GitHub asset size/digest 一致。gzip 使用单成员校验，包含 CRC/trailer/EOF 检查；没有只依赖 ISIZE。GeoIP 共 22 分类：private 35 项、cn/in-cn 各 9612 项，CIDR 编码序列完全相同。GeoSite 共 1573 分类：cn 6769、geolocation-!cn 25137、category-ads-all 910、category-ads 850 项。

分类摘要算法：对完整小写 `kind:tag` 集合排序，每项加 LF 后计算 SHA-256。GeoIP `ae54ceb83c1ca1cff95df614fbde7be0f3d2e66bcf1fed8f040595b91305c7b9`；GeoSite `9140ca82793e868f37d33f734de9b1cbbbaa3b38c8422149d56a05a54c092f04`。Rust `geo_pack` 对真实缓存复算通过。

官方 Xray `26.11.9 / 676eaf6` 子进程以候选目录作为 `XRAY_LOCATION_ASSET`，逐项包含六分类的独立配置执行 `run -test`，输出 `Configuration OK.`、exit 0。没有监听端口、部署、改系统代理，未在运行宿主内切全局环境变量；此项仅证明实际基础包可被该官方核心解析，不证明受限桥热发布。

## 2. 许可来源及边界

锁中分别登记而不混同：

1. 仓库及 GeoIP 构建工具 GPL-3.0，LICENSE SHA-256 `3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986`。
2. GeoSite additional tools MIT，`4d3730dbc49d4cde94cc9adb07e29dbf4afefac68705af830809b8b464425719`。
3. inherited GeoSite encoder MIT，`b9d84a22870d3f21c91a4c6e410c9cc51d00902f5233ad0c84011479244bf7d2`。
4. GeoIP 官方来源清单 README 固定 commit `e44fdfa4cec0d7d1c93dcf09eddb6e72d5027e9b`；包含 IPInfo Lite、chnroutes2、china-operator-ip 及服务/地区来源。
5. GeoSite 官方来源清单 README 固定 commit `71449413dd268821143695c5bf3720545f392e63`；包含 domain-list-community、GFWList 及地区来源。

未将工具 MIT 当成全部聚合数据的再许可，未发现要求本次内部使用立即停止的已确认冲突。**没有逐份闭合所有第三方数据的对外分发许可**；锁保持 `internalUseOnly=true`、`externalDistributionApproved=false`。对外发包须重新审核 L3、落实各来源 notice/条款，不以本交接声称对外法律许可全绿。同源 checksum 不是发布者数字签名。

## 3. 实施与不变量

- `engine-scheduler/download.rs` 共用同步 `Write` 原语，复用现有 ureq/rustls-graviola；Geo 强制 identity、拒非 identity、只收 200、重定向最多 5 次、拒降级/非官方释放域名、总预算 120 秒、max+1 硬截断。两个 Geo 请求共用剩余预算，流式计算 gzip 哈希；错误只返回固定枚举。
- 保留原 `FetchError` 枚举及订阅公开 API；取消使用新的 `DownloadError`，没有要求 runtime-host 增加匹配分支。既有 scheduler/订阅 21 个测试不删不改，新增 4 个 Geo 下载测试。
- `core-updater` 仅包含 geo/integrity/storage/lib 及测试/打包例子；`core_version` 仅保留命名约定，不实现 PC-13a。
- 每种实体 64 MiB 上限；元数据 1 MiB；按锁精确大小/摘要检查。单成员 gzip 拒多成员、尾随、CRC 错、截断及超限。
- 六基础分类 + enabled `ValidatedSnapshot` 规则 + 调用者提供的 DNS 等引用并集；不支持属性、ext DAT、前缀反选时明确拒绝，不将语法当成普通标签存在。
- 应用私有根、OS 单写者锁、拒路径穿越/链接/reparse；Windows ACL 由调用者保证。版本目录恰好两个 DAT；不覆盖活动版本。私有根是防 TOCTOU 的前提，不宣称防御能写该私有根的恶意本地进程。
- file sync → 同卷 rename/Windows write-through → 父目录持久化；单文件 active/last-good/previous 与完整 transaction journal。Windows 不伪称 File::open(directory) 等于 fsync；不承诺任意网络盘或硬件掉电模型。
- 发布回执核查 instance/revision/epoch+1/version，并 QueryState 复核；磁盘失败恢复 retained view 和旧 manifest。回退/对账未知显式 DiskMemoryDiverged，阻止继续更新；首次无 last-good 不虚构就绪。
- 重启核验 journal/manifest 一致性、干净版本目录及内容，丢失核心时经完整适配器预检重放最后完整版本；篡改和无法对账为 RepairRequired。发布前取消清理 staging，发布后完成对账并返回 AppliedCannotCancel，由适配层向取消调用者报告 CannotCancel。
- GeoRuntime 提供隔离预检/激活/查询/回退/恢复边界；正式官方核心/Android 适配器仍由 PC-12b/12c 完成。没有为了假成功扩大桥 Profile、重启正在运行的核心或开放 cron。

## 4. 故障矩阵

Windows 新引擎 12 个聚合测试全部通过；Linux 加 Unix 链接测试共 13 个。覆盖：

- 首次离线 pair、gzip pair 更新、active/last-good/previous、目录只含双 DAT；
- 压缩/解压任一摘要错误、CRC、截断、多 member、尾随、解压超限；
- 缺文件/分类、预检失败、revision 变化、发布前取消，旧 active 不变；
- active 写入/file sync/replace/directory 四失败点：内存与磁盘回滚；
- 回滚失败、未知发布回执、错误回执、回滚时第二次磁盘失败；
- journal 四阶段中断重开、首次无旧版本、篡改 journal、损坏 manifest/版本、额外目录文件、核心丢失后恢复；
- 当前规则/DNS 引用并集、禁用规则排除、拒不支持语法；
- 发布后取消必须完成对账、OS 单写者、路径穿越、Unix symlink 和悬空 writer.lock。

scheduler 25 个测试全过，含既有 21 个及新增原始有效 gzip 实体/identity/206/多 Content-Encoding、流式截断、重定向降级拒绝、取消、固定 tag 入口、Geo 超时/Write 错误脱敏。跨源 header 清除、重定向次数及所有节点 unhealthy 时 fail-closed 的共享逻辑由原测试继续覆盖。该组合不冒充代理/VPN/硬件实机全链路；完整运行载体证据按批复交 PC-12b/12c。

三端构建脚本分别实测缺包、合成损坏包均在打包前失败；六项预期失败检查的测试驱动均退出 0。构建不下载 Geo、无摘要失败回退。

## 5. 四目标、全量门禁与复现

每次设置 `RUSTUP_AUTO_INSTALL=0`。Windows 使用既有隔离 CARGO_HOME/RUSTUP_HOME，进程级 PATH；Linux 使用已登记 Linux Rust 1.100.0 + Zig 0.16.0，经 WSL 访问同一 Windows worktree，只有本会话 cc 包装，不复制第二份源码/安装工具。

四目标均实际执行并通过：

```text
cargo check -p core-updater --target <target> --locked --offline
cargo clippy -p core-updater -p engine-scheduler --all-targets --target <target> --locked --offline -- -D warnings
cargo tree -p core-updater -e features --target <target> --locked --offline
```

targets：x86_64-pc-windows-msvc、x86_64-unknown-linux-gnu、aarch64-linux-android、x86_64-linux-android。有效路径均无 C zlib/zlib-rs/OpenSSL/ring/aws-lc/Tauri/GTK/WebKitGTK。gzip 为 flate2=1.1.11 rust_backend → crc32fast=1.5.5/cfg-if=1.0.5、miniz_oxide=0.9.1/adler2=2.0.1/simd-adler32=0.3.10；没有新 crate 下载。

实际入口全部 exit 0：

```text
tools/build-windows.ps1                       # 提供已核验的 PC07_XRAY_BIN
sh tools/build-linux                         # WSL；PCRYOXY_GEO_DIR 指固定缓存
tools/build-android.ps1                       # 双 ABI 库、离线 Gradle、unsigned APK
tools/build-android.ps1 -LibrariesOnly        # 最终提交再归集双 ABI updater
tools/check-all.ps1 -GitRange e76d3ff7442b9ac7420ec6a7933313d4182fb423..HEAD
```

Windows/Android 用 PowerShell `-ExecutionPolicy Bypass -File` 调用。Android 保留既有 symlink 受限时显式 copy 的处理，修正 PowerShell 将 stderr 日志误当终止错误的问题，Gradle `--offline`。APK 未签正式证书、未安装/部署。

统一门禁 7/7：fmt、DTO 零漂移、前端 typecheck/build、workspace all-targets/all-features strict Clippy、解耦+workspace tests、Proto/RPC lock 零漂移、Gitleaks 全过。合计 **299 passed、34 个既有手工/环境测试 ignored、0 failed**；本卡新增测试无忽略。Gitleaks 区间 1 commit、95.14 KB、0 leaks，工作区/暂存扫描也为 0。没有将既有 ignored 声称为已运行。

Cargo.lock 仅增加 core-updater 本地包依赖项，外部包集合/版本/checksum 不变；最终 SHA-256 `9b5c66838c7fe0b92f0d184e9e668cb4b438bbddf8aa8fe471d4948c75a03f7a`。独立 worktree 首次前端校验报告缺 node_modules 后，仅 `corepack pnpm install --frozen-lockfile --offline` 恢复锁内 80 个缓存包，downloaded 0；无全局安装、无新增依赖声明。

## 6. 实测体积（B）

| 对象 / release | 本轮大小 | 基线/差值口径 |
|---|---:|---|
| 基础双 DAT | 9884603 | 原便携双 DAT 10711545，减少 826942 |
| Windows pcryoxy.exe | 10803712 | 现存同 release 档位便携 exe 10805248，减少 1536 |
| Windows core-updater rlib | 1808634 | 基座无该 crate，新增独立库 |
| Linux core-updater rlib | 1787852 | 基座无该 crate，新增独立库 |
| Android arm64-v8a updater rlib | 1789480 | 基座无该 crate，新增独立库 |
| Android x86_64 updater rlib | 1792268 | 基座无该 crate，新增独立库 |
| Android arm64 unsigned APK | 5892359 | 无已验证的同基座 APK 可比值，不捏造增减 |
| Android x86_64 unsigned APK | 6393244 | 同上 |

Linux/Android 新增独立 `geo/` 资源每份 9884603 B；Windows 置于固定 core 旁。Android Geo 仍是独立基础资源，不声称已作为运行时 APK 资源接入。rlib 不是最终链接/压缩安装体积，也不把依赖源码缓存大小当应用增量。Windows 比较值来自既有便携 release，未重新构建旧基座，因此不将此值声称为严格可复现的逐字节 A/B。

## 7. 审核定位及留存

仅 17 个 A1 白名单文件。`public_dto.rs`、generated.ts、Proto/proto.lock、runtime-host 相对基座零差异；主工作树原 8 个未提交文件仍原位保留。二进制、缓存、真实配置/URL、工具链不入 Git。工程文件 UTF-8 无 BOM + LF。

本机原始日志与受控预检配置留在会话 `~/.copilot/session-state/20103d67-aead-4c24-8ba8-f4ecb7b9ded2/files/`：`pc12a-check-all.log`、`pc12a-linux-final.log`、`pc12a-windows-build.log`、`pc12a-geo-preflight.json`、Linux 驱动/cc 包装。完整 Android 输出在本会话工具结果；产物位于独立 worktree 的 dist。固定官方证据长期留在第 1 节缓存，未把发行二进制加入共享仓。

请独立审核 A1～A5、持久化/适配器契约、许可内部使用限制及真实平台边界；通过终审后再按最新 main 集成。PC-18a 若随后先合入，必须保留其 workspace 成员与 Linux 条目并离线重算锁/重跑门禁。
