---
project: pCryoxy
author: copilot@zhn-tbxg2iah-win~zhn-x-w#review
date: 2026-11-30
status: changes-requested
---

# PC-12a 终审退回修补清单（`4dc696b`｜不合 main，状态保持 doing）

> 人类指定本审查会话代 `antigravity` 独立终审 `origin/agent/copilot/pc12a` @ `4dc696b416c9edc3df198aa58eef912bd27d5c14`（基座 `e76d3ff`）。主工作树 8 个他人未提交文件按 R5 全程零触碰。

## 一、已核验通过项（保持不变）

1. **白名单与零外部依赖**：17 个文件严格位于批准 A1 白名单；`Cargo.lock` 仅增 `core-updater` 本地边（外部包/checksum 零变化）；`public_dto.rs`/`generated.ts`/`.proto`/`proto.lock`/`runtime-host` 零改动。
2. **A3 官方固定资产与许可链独立复核属实**：缓存 `~/.agent-tools/cache/pCryoxy/geo-20261129235146/` 逐文件核对 SHA-256 与官方 `release.json`/`tag.json`/4 份 `.sha256sum` 完全一致（`geoip-lite.dat.gz` `549,453 B` / `c645efc9…`，`geoip.dat` `2,155,495 B` / `0763120a…`；`geosite.dat.gz` `2,401,051 B` / `ede00a7f…`，`geosite.dat` `7,729,108 B` / `808ec374…`）；`geoip`/`geosite` 分支数据源归属与 `internalUseOnly=true`、`externalDistributionApproved=false` 如实登记。
3. **独立实跑验证**：`core-updater` 12 单测、`engine-scheduler` 25 单测、Win+Android 三目标 `-D warnings` 离线 Clippy、`geo_pack` 校验（`9,884,603 B`）与 Gitleaks（`1 commit / 95.14 KB / 0 leaks`）均独立复跑通过；单句柄 seek 单成员 gzip（含 CRC/trailer/EOF）与 `Accept-Encoding: identity` 实现扎实。

## 二、必须修补的 3 项问题（修补后在 `agent/copilot/pc12a` 追加提交复审）

1. **[P0·状态机缺陷 1] 业务快照 `revision` 推进后重启导致 `GeoManager::recover()` 恒报 `RevisionConflict` 并锁死（`crates/core-updater/src/geo.rs:588-610`）**
   - **根因**：`active.json` 的 `config_revision` 仅在 Geo 安装/更新时写入（如 `1`），而日常导入节点/编辑规则会使 `ValidatedSnapshot.revision` 单调递增（如 `2..N`）。重启调用 `recover(&snapshot_rev_n, ...)` 时，第 588 行 `chosen.config_revision != snapshot.revision` 直接报 `RevisionConflict` 且保持 `self.blocked = true`；第 600/607 行又拿 `runtime.query()/restore()` 的 `config_revision` 与陈旧 `chosen.config_revision` 比对（而非当前 `snapshot.revision`），即便放过第 588 行也会误判 `DiskMemoryDiverged`。现有测试因全用固定 `revision = 1` 漏检。
   - **修补**：保留 `journal` 内部一致性校验与后续 `required_tags(snapshot, additional)` + `runtime.preflight(&root, snapshot, &tags)` 对新快照标签的完整校验，删除第 588 行将 `chosen.config_revision` 等同于当前 `snapshot.revision` 的拦截；第 600/607 行统一比对 `current_revision = snapshot.as_snapshot().revision.get()`，并在对账恢复成功且 `chosen.config_revision != current_revision` 时更新 `active.json` 的 `config_revision`。补单测覆盖：`rev=1` 装 Geo → `snapshot` 升至 `rev=3`（合法标签通过并同步 `active.json`；引用缺失标签则 fail-closed 报 `GeoTagMissing`）。

2. **[P0·状态机缺陷 2] 首次安装回滚遗留 `versions/<id>` 致重启变砖 + 已存在不可变版本无法重试或回切 `previous_version`（`crates/core-updater/src/geo.rs:285-296, 387-455`）**
   - **根因**：`apply()` 在写 `transaction.json` 与 `runtime.activate()` 前已将目录发布至 `versions/<dataset_id>`：① 首次安装（`before.is_none()`）若 `activate` 干净拒绝或 `active.json` 故障触发 `Outcome::RolledBack`，`versions/<dataset_id>` 未清理，下次 `open()` 命中 `!has_active && has_versions` 置 `blocked = true`、`recover()` 报 `RepairRequired` 永久变砖；② 第 388 行 `if final_root.exists()` 无条件报 `RequestIdConflict`，导致回滚后重试同一 `dataset_id` 或 `v1 -> v2 -> v1` 回切 `previous_version` 均死锁失败。
   - **修补**：① 若 `before` 的 `active_version == inventory.dataset_id`，显式拒绝重复应用当前活动集；② 若 `final_root` 已存在（非当前 `active_version`），核验其仅含 `{"geoip.dat", "geosite.dat"}` 普通文件且通过 `inventory.verify_directory(&final_root, cancelled)` 后安全复用并清理 `stage`（校验失败报 `RepairRequired`）；③ 本次新创建的 `final_root` 在 `activate` 干净失败或 `RolledBack` 且未被 `before` 引用时予以安全清理（确保首次安装回滚后 `versions/` 为空，重开 `open()+recover()` 返回 `Ok(None)`）。补单测覆盖首次安装回滚重启重试与 `v1 -> v2 -> v1` 往返。

3. **[P1·接口与脚本对齐] 补齐 `Source::Download` 显式本地 SOCKS5h 代理注入 + `tools/build-linux` 默认缓存定位**
   - 兑现前置申请详证 §3.2：为 `Source::Download` 与 `engine_scheduler::download_geo` 增加显式 `local_socks_port: Option<u16>`（`Some(port)` 复用 `port != 0 && port != 10808` → `socks5h://127.0.0.1:{port}`，禁读隐式环境变量、禁失败静默回退直连），补 1 个本地 SOCKS5h 代理下载单测；
   - 对齐 Win/Android 脚本：`tools/build-linux` 在未显式传入 `PCRYOXY_GEO_DIR` 时默认定位 `${AGENT_TOOLS:-$HOME/.agent-tools}/cache/pCryoxy/geo-$tag`（仍保持缺失或 `geo_pack` 校验失败即 `fail 30` 阻断），同步更新 `docs/BUILD.md` 对应一句话说明。
