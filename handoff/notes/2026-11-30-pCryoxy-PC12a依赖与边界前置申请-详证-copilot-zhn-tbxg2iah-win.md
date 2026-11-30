---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#20103d67
date: 2026-11-30
status: awaiting-approval
---

# PC-12a 完整前置申请与只读证据

审批入口：[前置申请](../2026-11-30-pCryoxy-PC12a依赖与边界前置申请-copilot-zhn-tbxg2iah-win.md)。所有“拟/申请”均为未批准设计；不构成改文件或下载依赖的授权。

## 1. 权威输入、防撞与调研基座

- `global/rules.md` v3.0.1：已执行 `startup-check.sh --project pCryoxy`，锁未锁定、工具基线通过、共享仓干净；全局两条挂起均属 prnmgt，pCryoxy/PC-12a 不在其中。
- 已读 worktree/accounts/layout/projects/secrets 对应分卷，复核登记身份；Git 写操作持 `~/.agent-tools/run/git.lock` 文件排他锁，最长等待 60 秒，未改全局配置。
- 需求 v1.3、工程蓝图 v0.3 + v0.4 日志增量、API Spec v1.2 + v1.3 日志增量、11-26 实施任务卡 v2.0 重排交接，以及项目 `AGENTS.md`、`docs/01-需求总表.md`、`docs/02-任务卡总表.md`、`docs/BUILD.md` 为输入。
- 卡面 M4：PC-12a 依赖 PC-07/PC-14a；分别已由 `8954eb0`、`21cb839`（含 `e491572`、`d798403`）完成。PC-12b 负责 Win/Linux 真实热加载，PC-12c 负责 Android 隔离预检/热更；不将后置硬件卡验收倒置到本卡。
- 认领前全部 PC-12a/PC-13a 命中均为规划/进展说明，无有效 doing/open；追加认领 `3f71d6020665351d6b8a4121578c37b66b77d7ca`，已由 Git Bash 的 `env/git-sync.sh` 推送 origin + backup。
- 独立 worktree `~/source/pCryoxy.wt/copilot-pc12a`，分支 `agent/copilot/pc12a`，基座为实际 fetch 后的 `origin/main e7e41ac08a10f5b96e452770b5ce03517af1c4b4`。全部代码证据取该干净树，不以主树未提交版本作基线。
- 主树当时有 `public_dto.rs`、`proto.lock`、`relay.rs` 与部分 UI 文件未提交；不读取其改动用于申请、不暂存、不覆盖、不代提交。PC-00c 正在独立 worktree 处理 ADR/任务表/.gitignore，本轮不碰。

## 2. Geo 实物来源、大小、哈希与分类

### 2.1 只读实测

缓存根 `~/.agent-tools/cache/pCryoxy/` 递归查找 `*geo*.dat*`，仅发现 `xray-v26.11.9-windows-64/` 中两份 DAT，未发现 `.dat.gz`。便携包目录为 `~/source/pCryoxy/dist/windows-x64/cores/xray/v26.11.9/`。

| 文件 | 缓存、ZIP 成员与 dist 三处字节数 | 三处 SHA-256 |
|---|---:|---|
| `geoip.dat` | 2,950,563 | `283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4` |
| `geosite.dat` | 7,760,982 | `daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7` |
| 合计 | 10,711,545 | 两文件分别校验，不以合并摘要替代 |

源 ZIP：`~/.agent-tools/cache/pCryoxy/Xray-windows-64.zip`，16,697,596 B，SHA-256 `1262522266337b824f07beb8e1375786b437683b3890105469088f8e17e0a69d`；与基座 `contracts/core-lock.json` Windows 资产 pin 一致。使用标准库 `zipfile` 只读流出成员并独立计算大小/SHA-256，与缓存及 dist 完全一致。

来源可确定到 `XTLS/Xray-core` 的 `v26.11.9` 官方发行 ZIP（地址形态 `https://github.com/XTLS/Xray-core/releases/download/v26.11.9/Xray-windows-64.zip`）。**该证据不能推出 DAT 的独立 Xray-rules-dat tag 或其上游 gzip 哈希。** ZIP 内存在 LICENSE/ LICENSE-Wintun，但不能把核心/驱动许可直接当作两种数据集及其聚合上游的许可证结论。

`tools/build-windows.ps1:64` 起只对 xray.exe 的大小/摘要强校验；两轮 Geo 复制均是“存在就复制”，没有 Geo pin 校验且缺失不阻断。PC-12a 打包路径应在获批后改为缺失/错误摘要即失败；本轮没有修该脚本，也没有改 dist。

### 2.2 分类取证（非运行时预检）

对实际 DAT 只读解析 protobuf 顶层 entry，严格检查 varint/字段长度，并读取每项 code 与 field 2 的条目数量：

| 数据集 | 分类总数 | 分类 | 条目数 |
|---|---:|---|---:|
| GeoIP | 22 | `private` | 35 |
| GeoIP | 22 | `cn` / `in-cn` | 各 9,578；两项 CIDR 编码序列逐字节相同 |
| GeoSite | 1,570 | `private` | 133 |
| GeoSite | 1,570 | `cn` | 6,730 |
| GeoSite | 1,570 | `geolocation-!cn` | 25,209 |
| GeoSite | 1,570 | `category-ads` | 849 |
| GeoSite | 1,570 | `category-ads-all` | 909 |

这支持当前包具有 Lite 的 `cn == in-cn` 特征，**不是完整来源/语义证明**。基础必需集合建议为 `geoip:private`、`geoip:cn`、`geosite:cn`、`geosite:geolocation-!cn`，广告策略明确采用 `geosite:category-ads-all`，另保留 `category-ads` 存在性证据；实际必需集合还须并入所选预置及 ValidatedSnapshot 的全部引用，不能因候选缺标签而删规则。

`plugin-xray/src/config.rs:134` 已有可复用 `load_geo_labels`，返回带 `geoip:`/`geosite:` 前缀的小写标签；每文件上限 64 MiB、分类数 100,000、标签 ASCII 且最长 128。它会跳过缺失文件，也只解析 code、不验证 CIDR/域规则语义。因此更新器须先要求两个文件完整且哈希正确，再调用该函数做集合校验；最后由核心/桥隔离预检验证完整内容，不能将标签扫描宣称为完整预检。

### 2.3 A3 请求与来源缺口处理

推荐：来源继续固定 `XTLS/Xray-rules-dat`，GeoIP 选择 `geoip-lite.dat.gz`、GeoSite 选择 `geosite.dat.gz`，解压目标固定为 `geoip.dat`/`geosite.dat`。批准后先获取一个**固定 tag** 的发布元数据、校验清单、两个原始 gzip 和许可来源，再冻结 `geo-lock.json`。历史蓝图观察 tag `20261119000536` 只是可核验候选，尚未当次验证其资产/许可；不能把它套到已有 DAT，也不随意选择最新版本。

申请授权的后续访问仅为公开数据资产/元数据与许可取证，不含任何 Rust/Go/npm 工具或依赖安装；只下载到本项目工具缓存，不进 Git。不调用不明脚本，不上传本地数据。对固定 release URL 的跳转逐项验证 HTTPS 与 GitHub 发行资产域名，允许实际记录的公开 CDN 主机，不接受任意 URL。若候选 tag 缺所需 gzip 或摘要来源不足，追加申请明确 tag，不偷偷降级成 Full/raw DAT。

批准前的现有 DAT 仅为实物候选与测试资产。若人类希望直接采用核心 ZIP 内两文件作为基础包，必须另明确批准“间接核心包来源”的偏离，并补齐真实数据版本/许可链；本申请**不默认**该例外。不得本地重新压缩再冒充上游 gzip；“自压 gzip 的 SHA-256”不是上游摘要。

首次断网保证的含义：发行流水线在联网获批获取并校验基础包后，将两个 DAT 和其锁定清单作为独立资源随交付提供；用户第一次运行断网时复制/校验本地基础包并预检，不发网、不补包。包不存在/损坏/缺必需分类则阻断发行或就绪，不能报成功后等待联网。

## 3. gzip 与下载依赖申请（A2）

### 3.1 精确最小 gzip 闭包

`Cargo.lock:907` 已锁 `flate2 1.1.11`；拟声明 `flate2 = { version = "=1.1.11", default-features = false, features = ["rust_backend"] }`。不手写 gzip/CRC，不调用系统 gzip，不启用 C zlib、zlib-ng、libz-sys。

```text
flate2 1.1.11 [rust_backend]
├── crc32fast 1.5.5
│   └── cfg-if 1.0.5
└── miniz_oxide 0.9.1 [with-alloc, simd]
    ├── adler2 2.0.1
    └── simd-adler32 0.3.10
```

| 包 | 许可证（缓存 manifest） | `.crate` 字节数 | 解包目录表观字节数 |
|---|---|---:|---:|
| flate2 1.1.11 | MIT OR Apache-2.0 | 89,270 | 386,960 |
| crc32fast 1.5.5 | MIT OR Apache-2.0 | 57,364 | 159,608 |
| cfg-if 1.0.5 | MIT OR Apache-2.0 | 9,578 | 26,441 |
| miniz_oxide 0.9.1 | MIT OR Zlib OR Apache-2.0 | 70,519 | 296,007 |
| adler2 2.0.1 | 0BSD OR MIT OR Apache-2.0 | 13,366 | 38,839 |
| simd-adler32 0.3.10 | MIT | 18,760 | 82,414 |
| 合计 | 纯 Rust | **258,857** | **990,269** |

六份归档均在 `~/.agent-tools/runtimes/rust/cargo/registry/cache/`，每份 SHA-256 与锁文件 checksum 一致；解包目录也存在。**新增外部包 0、新下载 0 B**，新增的是 updater 对既有包的依赖边。Windows 当前由 png 路径启用 flate2，故“锁内已有”不等于“无桌面运行库原本已链接它”。

锁内另有 `miniz_oxide 0.8.9`（非本次 flate2 路径）和 `zlib-rs 0.6.8`（Zlib，归档 215,857 B，解包 786,965 B），不为本卡新增引用或 feature。不同 Cargo 目标的 feature 合并结果必须实查；不能仅见锁中 zlib-rs 就认定本卡走它。

新增最终机器码大小 **尚未测量**；不能拿归档/源码大小冒充产物增量或承诺 0 B。编码后比较同工具链/同 profile 的本体及 updater rlib，并另列基础 DAT 10,711,545 B 候选值；Geo/核心不计入应用本体目标，不掩盖总安装体积。

### 3.2 已有 HTTP 能力与最小复用方式

`engine-scheduler/Cargo.toml` 已锁：

- `ureq =3.5.2`，禁默认 feature，`rustls-no-provider`、`rustls-webpki-roots`、`socks-proxy`；
- `rustls =0.23.46`，禁默认 feature，`std`、`tls12`；
- `rustls-graviola =0.4.0` → `graviola 0.4.5`；`webpki-roots =1.0.12`；不使用 ring/aws-lc/OpenSSL；
- `subscription.rs` 的 `HttpSubscriptionFetcher` 同步获取，16 KiB 缓冲、总超时、最多 5 次手动重定向、跨源不转发敏感 headers、大小上限 + 1 检测、`Zeroizing<Vec<u8>>`；错误为固定类别，不带 URL；
- `tls.rs` 显式传 Graviola provider 与 WebPKI 根，非修改全局 provider；现有 HTTP 没有启用自动 gzip 解压。

直接整包调用 SubscriptionFetcher 可用于小型元数据，但不适合把大型 gzip 全量放进 `Zeroizing<Vec<u8>>` 后再复制。建议在同 crate 抽取共用有界传输原语到 `download.rs`，对外提供面向 `Write` 的同步下载入口，并让现有 subscription 入口适配该原语。保留旧构造/限额/错误/headers/代理策略和测试，Geo 入口仅允许固定源，无任意用户 headers。复用 `tls.rs`，不拷贝 TLS 栈到 updater、不反向依赖 updater。

Geo 模式要求原始 HTTP entity 字节：发送 `Accept-Encoding: identity`，拒绝非 identity 的 `Content-Encoding`，禁自动解压；显式接受 200、拒绝未请求的 206、限制重定向与总时长，校验实际下载数而非相信 Content-Length。失败/取消中断流写入并只清理本事务 staging。代理由宿主显式注入且不回退绕过用户策略，不硬编码系统本地代理端口；请求库仍保留脱敏错误，调度/TLS 日志不输出 URL/header。

### 3.3 拟新增成员的直接依赖边

| 边 | 具体值/feature | 用途 |
|---|---|---|
| core-ir | 本地 path | 已验证快照/规则引用输入；不序列化领域秘密 |
| plugin-sdk | 本地 path，`default-features=false` | 固定 ErrorCode/既有安全 DTO |
| plugin-xray | 本地 path | 复用 `load_geo_labels`/配置预检适配能力 |
| engine-scheduler | 本地 path | 经批准的共享流式 HTTP 入口 |
| serde | `=1.0.229`, `derive` | 锁/本地 manifest 白名单类型 |
| serde_json | `=1.0.154` | 受限 JSON 读写 |
| sha2 | `=0.10.9` | 双 SHA-256 |
| flate2 | `=1.1.11`, defaults off, `rust_backend` | 显式 gzip 解码 |
| windows-sys（仅 cfg(windows)） | `=0.61.2`, `Win32_Foundation`, `Win32_Storage_FileSystem` | 同卷指针持久替换，复用锁内 API |

不额外申请 tokio、prost、ureq 的 updater 直接边，异步宿主用现有 `spawn_blocking` 包裹同步 IO；不为测试新增 tempfile/随机包，使用既有模式的唯一临时目录与合成夹具。上述直接边仍须批准；“锁内已有”不是免审理由。`Cargo.lock` 由 Cargo 离线生成，不人工编辑，不改任何外部版本/checksum；若解析试图新增外部包或变更 feature 范围即停止补申请。

依赖方向：未来 runtime-host → core-updater → engine-scheduler/plugin-xray/plugin-sdk/core-ir，**不让 updater 依赖 runtime-host/Tauri/daemon**。PC-13a 复用本 crate，避免第二次新建 Workspace 成员或循环依赖。

## 4. 申请文件白名单与所有权（A1）

| 文件 | 获批后允许的变化 |
|---|---|
| 根 `Cargo.toml` | 仅追加 Workspace 成员 `crates/core-updater`，不动其他成员/全局 profile |
| 根 `Cargo.lock` | 仅 Cargo 生成的新本地成员与已批准依赖边 |
| `crates/core-updater/Cargo.toml`、`src/**`、`tests/**` | Geo 引擎/共用小型持久化原语、单元与故障注入测试 |
| `contracts/geo-lock.json` | §5 的独立数据锁；A3 补证后方可落正式值 |
| `crates/engine-scheduler/src/download.rs`、`lib.rs`、`subscription.rs` | 抽取/导出共用有界下载，保持订阅行为，直接相关测试；不改其 Cargo feature |
| `tools/build-windows.ps1` | 基础 Geo 从锁验证/缺失即失败并归集，不改变运行数据 |
| `tools/build-linux` | headless 构建与产物清单加 updater；验证基础包独立资源，不引 Tauri |
| `tools/build-android.ps1` | 增加 updater 双 ABI 离线库验证及基础数据资源校验；不改 Gradle/JNI/VPN 或安装 APK |
| `docs/BUILD.md` | 基础包准备/离线门禁与体积说明；与并发维护者核对后改 |

**明确不包含** `public_dto.rs`、`generate_types.rs`、`generated.ts`、`proto.lock`、`core_control.proto`、`contracts/core-lock.json`、`native/xray-bridge/**`、上游补丁、runtime-host/tauri-app 功能接线、UI、PC-00c ADR/任务表/.gitignore。若必要实现越过该表，先追加书面申请。本轮上述文件全部未改。

平台 packaging 的职责分界：本卡验证独立基础数据目录；Windows 既有便携包纳入强校验；Android APK 正式资源装配与运行时载入由 PC-11/12c，Linux 服务安装由 PC-19a/12b。不能仅产出 rlib 就宣称 APK 首启或 daemon 热更完成。

## 5. `contracts/geo-lock.json` schema 建议（A3/A4）

沿用 `core-lock.json` 的 camelCase/schemaVersion 风格，锁内容只保存公开来源，不接受凭据 URL。下列是字段约束说明，不是已落盘 schema/资产实例：

| 字段 | 类型与约束 |
|---|---|
| `schemaVersion` | 整数，固定 1；未知版本/未知字段拒绝 |
| `datasetId` | 后端生成稳定标识，关联不可变内容摘要；禁止目录分隔符、`.`/`..`、空值 |
| `upstream` | repository 固定 `https://github.com/XTLS/Xray-rules-dat`；tag 非空且非 latest；commit/publishedAt 按真实元数据；不伪造提交摘要 |
| `semantics` | `geoipFlavor="lite"`、`cnMeaning="in-cn"`，广告分类明确 `category-ads-all`；不允许升级时静默改 Full |
| `assets` | 恰好两项、kind 唯一为 geoip/geosite；同一 release tag 的一致包对 |
| `assets[].archive` | `filename` 分别 `geoip-lite.dat.gz`、`geosite.dat.gz`；`compression="gzip"`；固定 tag HTTPS `source`；`size` 为正整数；`sha256` 为 64 小写十六进制 |
| `assets[].unpacked` | `filename` 分别 `geoip.dat`、`geosite.dat`；正整数 `size`、64 小写十六进制 `sha256`；无任意相对/绝对路径 |
| `assets[].requiredTags` | 去重小写分类名，ASCII、最长 128，与 kind 绑定；与核心解析口径一致 |
| `assets[].verifiedTags` | 对实际 DAT 枚举的分类集合或稳定集合摘要+计数；必须可复算；不是仅复制发行描述 |
| `licenses` | 公共 SPDX（有证据时）、对应源/版本与 notice/checksum 来源；聚合来源不清楚则冻结失败，不用核心 LICENSE 替代 |
| `verification` | 压缩/解压摘要证据来源、工具/时间、预检 core/bridge 版本和结果摘要；不包含本机绝对路径/配置/秘密 |

类型约束：文件长度用受检查的 u64，JSON 数值在安全整数范围内；本卡拟更严格限额：元数据 ≤1 MiB、每 gzip ≤64 MiB、每 DAT ≤64 MiB、两 DAT 合计 ≤128 MiB，下载总时长 ≤120 s、重定向 ≤5。正常包必须同时满足锁内**精确** size 和应用上限；今后超限必须明确报错并另审，不自动抬限额。不能用 gzip trailer 的 ISIZE 作为唯一大小限制。

独立摘要来源：优先使用固定 tag 发布的两种 checksum；若上游只提供 gzip 摘要，先验证该原始字节，再用已验证工具解压复算 DAT 摘要，记录 derived-from-verified-gzip 证据由审核方确认。双摘要是完整性锁，不是发布者数字签名；同源文件+同源 checksum 不提供独立身份认证，不能宣称抵御上游账号被攻陷。

版本目录由 `datasetId`/内容摘要映射，不直接拼不可信 tag。包清单与运行时 manifest 分开：版本目录仅放 `geoip.dat`/`geosite.dat` 两份资产；metadata、gzip、journal 保存在旁级控制目录，避免桥的“完整目录 inventory”拒绝额外文件。

首次包和在线 offer 均须指向已验证完整锁项。未知/缺失 gzip 摘要不允许填 null、零值或占位；本轮不写实际 lock，因此没有伪装成有效资产的示例值。

## 6. 共用 crate 结构与预检边界（A4）

建议最小结构：

```text
core-updater/src/
  lib.rs          # 受控入口/固定错误映射
  geo.rs          # Geo inventory、下载/解压/预检/提交/恢复
  integrity.rs    # 有界流式哈希/文件核验；PC-13a 可复用
  storage.rs     # 不可变版本目录、持久指针/恢复记录；PC-13a 可复用
  core_version   # 仅保留命名约定，本卡不创建空壳或版本升级实现
```

PC-13a 与 Geo 使用不同命名空间 `core/`、`geo/`；不得相互 GC 对方版本，保留被当前 core/rollback 引用的 Geo。兼容判定输入预留 app/bridge/core/geo/IR 版本，不在本卡杜撰 ABI 清单或修改 core-lock。共用 helper 只覆盖已需要的原子写与完整性，避免通用事务框架。

### 双哈希与必需预检

1. 用户手动选择后端注册 offer；元数据查询不下载 Geo。不接受任意 URL/path，不加 cron。
2. 将响应实体直接流入本次唯一 staging；同时记实际长度并算 gzip SHA-256。达到 max+1 即终止；完全匹配锁后才能开始解压。
3. 从已验证归档解码至新 DAT，限制输出 max+1，同步算 DAT SHA-256；读到 gzip 结束并检查 CRC/trailer。明确采用单 gzip member，拒绝多 member/尾随非 gzip 字节；防止只验证第一段就接受混合内容。两种文件都完成后再形成候选，任何失败 active/last-good 不变。
4. 严格存在性/摘要完成后复用 `load_geo_labels`。从当前 ValidatedSnapshot 的有效规则、DNS 等实际 Geo 消费者提取引用，与基础所需集合取并集；校验种类、标签及属性表达，不把属性匹配错误当普通标签存在。未支持的消费者/语法明确 UnsupportedCapability。
5. 以固定 configRevision/core/bridge/profile/候选 DAT 摘要为键执行隔离完整预检，覆盖当前实际规则和不会被优化掉的必需标签测试规则。Windows/Linux 子进程只设置子进程资产根；Android 由适配器提供隔离实例。不在宿主/桥进程全局 setenv 切 staging。
6. 单写者提交前重验 revision、instanceId、expectedEpoch；发生变化就拒绝旧候选或重新完整预检，不能用旧规则担保新配置。

### 已实现桥能力的真实边界

`native/xray-bridge/geo_reload.go:149` 注册 asset handle → clean absolute root + 完整 SHA inventory，最多两份未发布候选，已使用 ID 不可复用；`restricted_profile.go:142` 要求 geoip.dat/geosite.dat，inventory 2..4096 项。`0009-verified-scoped-geo-publication.patch:164` 对**将被 matcher 使用的同一份字节**校验哈希并冻结，要求目录文件数与 inventory 一致，最大快照预算 512 MiB。

`ReloadGeo:243` 校验 header/asset handle/rollback 名额，经 PublishScoped 检查 epoch 与 snapshotRevision，发布成功返回 epoch+1 和 retained handle。失败不得拿普通标签扫描替代成功回执。桥有条件的全实例证明来自 `RegisterRuntime` 受限配置：仅 localhost DNS、固定 domainStrategy、无未纳管扩展等。

**现有官方 Xray Windows 核心 + G6 宿主直连 gRPC，不自动等于该受限桥实例。** 当前更完整的 DNS/节点出站设置可能不被受限 Profile 接受。PC-12a 只实现可注入的预检/激活/查询/内存回退适配边界及受控 fake 故障测试；PC-12b/12c 负责真实能力映射与整条热更闭环。本卡不得为了“成功”重启官方核心、打开 cron 或扩桥 Profile；正式适配器不具备能力时必须显式 UnsupportedCapability。

## 7. staged → preflight → active/last-good 与恢复

**“原子”只指同卷文件指针替换与桥的一次内存 view 发布，绝不承诺磁盘+内存跨进程原子提交。** 单写者在本卡入口独占事务；宿主后续所有配置/Geo/core_version 提交共用其串行队列，跨进程保证属于 daemon 单写者，不以 crate Mutex 冒充跨进程锁。

目录建议：`geo/staging/<operationId>/`、`geo/versions/<datasetId>/`、`geo/control/{active.json,transaction.json}`；active 单文件内同时保存 `activeVersion`、`lastGoodVersion`、`previousVersion`、manifest 摘要和 revision，防止两个独立指针撕裂。lastGood 指当前最后完整成功版本，previous 留上个成功版本；失败时绝不提前推进。

| 阶段/失败点 | 行为与不变量 |
|---|---|
| staged / verifying / preflight | 只写本事务私有目录；哈希、CRC、标签、核心预检失败保持旧 active/last-good；错误明确返回，不自动切 Full/直连 |
| prepared | 两 DAT 已同步、目录进入不可变 versions；写完整恢复记录 old/new/operationId/configRevision/instanceId/epoch/摘要并持久化；未切 active |
| memory-applied | 适配器确认新 view 已发布，保留旧内存回滚句柄；超时/未知回执先 QueryState/operation 对账，不盲重试、不报 success |
| committing | 写同目录唯一临时 active manifest、file sync、同卷原子 replace、平台持久化；成功后 active=新、lastGood=新、previous=旧，一起提交 |
| complete | durable 记录成功后才返回 Applied/发布安全事件；释放 rollback 句柄，不删除仍被 reader/其他版本引用的文件 |
| manifest 写/replace/sync 失败 | 内存如已切换，直接恢复 retained 旧 view（epoch 递增不倒退），再恢复旧 manifest 并验证；双端恢复成功才报 RolledBack |
| 回退或持久化结果未知 | 返回 DiskMemoryDiverged/Unknown 与真实可证实状态；禁止伪报旧版本或 Applied，阻止下一次更新直到对账；不中断业务新流 |
| 取消 | 发布前可以取消并清理己方 staging；发布后进入不可取消/必须完成对账的区间，返回 CannotCancel，不遗留半更新 |
| 首次安装无旧包 | 两种资产/完整预检必须成功才首次提交；失败不造一个 last-good、不标就绪 |

崩溃恢复：读取并验证 durable manifest/journal、版本内容与摘要；比较 operationId/instance/epoch。如果核心已消失，旧 retained handle 失效，只能按最后完整 last-good 重新预检/重放；若核心仍在，先对账实际 Geo 版本，不凭磁盘推断内存。无法判定或恢复即 RepairRequired/核心未就绪，保留取证记录。

目录安全与持久化：

- 固定私有根，拒绝路径穿越/链接/reparse 跳转；同卷、唯一临时文件、不可变版本，不覆盖正在读的 DAT。状态文件不含用户配置/凭据。
- Unix（Linux/Android）在 file sync 后 rename，再 fsync 父目录，逐步传播错误；Windows 使用锁内 windows-sys 的受控 replace/write-through 路径与文件同步，按真实 API 结果区分提交结果未知，故障注入验证。网络盘/不支持必要语义的文件系统拒绝就绪，不承诺任意介质抗断电。
- prior art：`runtime-host/persistence.rs:498` 有 file sync→rename→directory sync；其 Windows directory sync 当前 no-op，不能直接宣称已保证所有平台耐久性。为了避免 updater→runtime-host 循环，不把该业务持久化整体搬入 updater；只在新增 `storage.rs` 实现本卡所需小型通用原语，本轮不顺手重构宿主。
- 清理只针对已核对 operationId 的己方 staging；旧版本只有确认 active/last-good/previous/core rollback 均未引用时才可清，禁止目录通配递归删除。

## 8. 公开 DTO 结论与四目标门禁（A5）

### 8.1 DTO 已有与缺口

基座 `public_dto.rs` 已有：

- `UpdateComponent::{Core,Geo}`、`UpdateOfferDto`（id/component/version/bridgeVersion/platform/abi/downloadBytes/compatible/reasonCode）；
- `UpdatesCheckRequest/Response`、`UpdateApplyRequest`、`CoreRollbackRequest`、`ConfirmationRequest::ApplyUpdate`；
- `OperationKind::GeoUpdate/CoreUpdate`、OperationDto/progress/状态及 OperationChanged 事件；
- `AppSnapshotDto.geoVersion`、`RuntimeDto`/`SyncState::DiskMemoryDiverged`；
- `PreflightFailed`、`GeoTagMissing`、`IntegrityFailed`、`IncompatibleVersion`、`DiskMemoryDiverged`、`RepairRequired` 等固定错误码。

因此 PC-12a 库级接口/基本更新投影无需新增公开 Geo DTO；内部 GeoLock/PreparedGeo/manifest 不等于 IPC DTO，禁止原样向 UI 序列化。UpdateOffer 的 platform/abi 是宿主兼容投影，数据包本身平台无关，不新增虚构 Platform::Any。

缺口是详细同时展示磁盘/内存/last-good/待提交版本与恢复状态的专门安全投影，目前仅 `geoVersion` + syncState 无法完整表达；不谎称所有未来页面完备。建议由 PC-12b/15b 提交最小专项 DTO 申请；本卡内部保留真实状态，不能把路径/下载地址/完整 journal 塞进 reasonCode 或任意错误文本。任何后续 DTO 改动须修改源定义、生成 TS、校验漂移并同步批准的 proto.lock 摘要，不手改生成物。

### 8.2 本轮实际验证

- Windows 会话设置 `RUSTUP_AUTO_INSTALL=0`、既有隔离 CARGO_HOME/RUSTUP_HOME，并仅临时追加 PATH。
- 对四个目标分别执行 `cargo tree -p engine-scheduler --target <target> --locked --offline` 与 `cargo tree -p flate2 --target <target> --locked --offline`，共 8 次解析全部退出 0。
- 四目标：`x86_64-pc-windows-msvc`、`x86_64-unknown-linux-gnu`、`aarch64-linux-android`、`x86_64-linux-android`。HTTP 闭包均含既定 ureq/rustls/graviola，没有 Tauri/GTK/WebKitGTK/OpenSSL/ring/aws-lc/libz 路径；gzip 四目标均为 §3.1 的六包。
- `cargo tree -i flate2 -e features --target x86_64-pc-windows-msvc --locked --offline --depth 3`：现有 png 路径启用 rust_backend/default/runtime_detection；拟新 crate 显式禁默认 feature，最终 feature 统一情况仍需编码后再查。
- `rustup target list --installed`：Windows 工具链有 Win + Android 双 ABI，**没有 Linux target**；Linux 应走已登记独立 Linux 工具链/获准构建环境，不在 Windows 静默 rustup 下载。
- 基座 `Cargo.lock` SHA-256 `51feefaf40dc5edd168423d30cc87ac0cfc146874b945b44d002566d5c61933b`；解析后 `git diff --exit-code` 退出 0、worktree 干净。
- 本轮未新建 crate，未编译新实现、未运行真实核心、未运行可能安装 npm 依赖的打包脚本，**不声称四目标新引擎已编译/实机更新通过**。

### 8.3 批准后的 L-CI（缺一不交付）

1. 离线生成 lock 后，四目标 `cargo check -p core-updater --target <target> --locked --offline` 和对应 Clippy（`-D warnings`），target/工具缺失即停止报告，禁自装；Win 本地测试、Linux 原生 headless release、Android 双 ABI release 库均离线验证。Linux 在既有批准 Linux 工具链运行，不将项目写入 WSL 文件系统或借本轮安装工具。
2. 针对新引擎集中测试：有效 gzip pair；压缩/解压任一摘要错误；CRC/截断/multi-member/尾随字节/超限；缺文件/分类；首次断网安装；revision 变化；预检失败 active 不变；memory publish 后每个写/rename/sync 故障；回滚失败/未知回执；逐阶段崩溃重启/篡改 journal；取消边界与单写者冲突。合成夹具无真实节点/订阅，解压炸弹测试有硬大小上限。
3. 共享下载原语回归已有订阅测试，并新增 Geo 原始 gzip 响应、headers 跨源脱敏、HTTPS 重定向/降级拒绝、超时/非 200/流式上限/取消测试；不访问真实私人代理或服务。
4. 受控预检覆盖候选基本分类与当前规则/DNS 引用，所有代理节点失效时直连域名及 geoip private/cn 仍可用、代理目标不降级直连；真实运行载体证据按 PC-12b/12c 承接，不以 mock 替代硬件结论。
5. 基础包离线打包失败门禁、许可证与两个源/双摘要证据完整；正式 schema 不得残留占位。对四目标分别检查有效依赖 feature，不以 Windows workspace 总树替代 Linux headless 证明。
6. 最后运行本卡相关测试及 `tools/check-all` 全门禁、生成/Proto 零漂移、Gitleaks 区间 0 命中；未获批准安装依赖时发现缺包即停止，不能自动执行 install。记录与基座同 profile 产物体积差值。

## 9. 本阶段收尾

交付仅为认领、独立调研 worktree 与 A1～A5 前置申请；PC-12a 保持 doing/等待批准，不标 done、不合 main、不发布项目分支、不部署。worktree 特别保留供审批/本卡续作，路径不得他人复用；它不是 suspended 登记，也不以本申请自动解锁 PC-12b/12c。

人类与审核方批复后，先重新 pull/fetch、复核本卡后续登记及并发文件所有权，确认 A3 固定来源/哈希/许可，再在批准白名单内编码。若审核缩小依赖/文件边界，先修订申请而非自行扩权。
