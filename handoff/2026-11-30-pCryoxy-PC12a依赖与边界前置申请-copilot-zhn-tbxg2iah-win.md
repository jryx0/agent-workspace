---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#20103d67
date: 2026-11-30
status: awaiting-approval
reviewer: antigravity
---

# PC-12a 依赖与边界前置申请

**请人类与审核方逐项批准 A1～A5；批准前不编码。** 本文件与[完整申请及证据附录](notes/2026-11-30-pCryoxy-PC12a依赖与边界前置申请-详证-copilot-zhn-tbxg2iah-win.md)共同构成申请；依 S3.4a 将长篇 schema、依赖树、事务与验收细节放入 notes，不改历史权威正文。

## 已完成

- T2 v3.0.1 自检与共享仓拉取通过；无本卡挂起/先行认领，PC-07、PC-14a 已 done。
- 认领 `3f71d60` 已同步双远端，PC-12a 保持 **doing（等前置批复）**，不是实现交付。
- 基座 `origin/main e7e41ac08a10f5b96e452770b5ce03517af1c4b4`；分支 `agent/copilot/pc12a`；worktree `~/source/pCryoxy.wt/copilot-pc12a`，保留供本卡审批核查/续作，禁止其他会话复用。
- 主工作树他人未提交改动与 PC-00c 在途文档均未触碰；本轮项目代码/契约/依赖零修改、零安装、零部署。

## 申请决策

| 项 | 建议批准的精确边界 |
|---|---|
| A1 Workspace/文件 | 新建 `crates/core-updater/**`，根 `Cargo.toml` 仅加成员，`Cargo.lock` 仅生成必要本地依赖边；新增 `contracts/geo-lock.json`；相关构建/说明文件白名单见附录 §4。与 PC-00c 协调后再改构建说明，不改其 ADR/任务表。 |
| A2 依赖/共享下载 | 复用锁内 `flate2 =1.1.11`，关闭默认 feature，仅开 `rust_backend`；六包纯 Rust 闭包已缓存。复用 scheduler 的 `ureq + rustls-graviola`，申请抽取有界流式下载公共入口，保持订阅行为；无新外部包、无联网补依赖。精确依赖边见 §3。 |
| A3 基础包来源 | **先补证再冻结**：现有 DAT 与锁定核心 ZIP 逐字节一致，所需标签存在，但独立 rules-dat tag、原始 `.gz` 摘要及数据许可链未闭合。申请后续仅获取固定 `XTLS/Xray-rules-dat` tag 的元数据/校验表/两份 gzip/许可证据；历史 `20261119000536` 仅候选，不自动选 latest、不切 Full。不允许以缺失摘要、现场自压 gzip 或推测 tag 入锁。详见 §2、§5。 |
| A4 共用设计/状态机 | PC-12a 拥有 `geo`，PC-13a 仅预留 `core_version` 命名空间、不认领不实现；复用存储/完整性原语。固定版本根、双哈希、真实分类/配置预检、单写者与 durable active/last-good；磁盘与内存不是跨进程原子事务，必须显式对账/回滚。详见 §6～7。 |
| A5 契约/验收 | 现有 Update/Operation/Runtime DTO 足以承载本卡基础投影；**不申请修改** `public_dto.rs`、Proto 或生成物。完整 Geo 状态页投影留后续专项。四目标离线编译与故障测试为编码后硬门禁，实机热更留 PC-12b/12c；详见 §8。 |

## 当前证据与停手条件

现有 Geo 合计 **10,711,545 B**；gzip 六包归档合计 **258,857 B**，本机均已存在，新增下载 **0 B**。四目标 `cargo tree --locked --offline` 均通过，未见 HTTP 路径引入 GUI/C TLS；这只是依赖解析，**不是新引擎已编译通过**。未运行会安装前端依赖的全量构建脚本。

等待人类与 antigravity 明确批复 A1～A5。若 A3 的固定 tag/双哈希/许可无法补齐，基础包冻结和 PC-12a 结卡必须阻断，不借本次申请宣称已获批准或已经支持在线热更。
