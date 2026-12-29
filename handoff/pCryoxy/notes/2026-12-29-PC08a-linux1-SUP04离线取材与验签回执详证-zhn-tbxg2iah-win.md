---
project: pCryoxy
card: PC-08a-linux1
scope: ops-prep-clerical-only
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-ops-prep
model: Gemini Neon (Medium)
---

# 08 · PC-08a-linux1 · `SUP-04` 离线取材与 `apt-secure(8)` 验签回执详证

> **文书声明**：本文件严格依据所有者 `ROLE-OPS-OWNER` 于 `2026-12-29 16:30 UTC+8` 提供的脱敏实操回执整理，对应 G `b0f678c42da24d20e3402d195d1155152b45cf74` 所登记之「`SUP-04` 独立有效批准」。**文书人未访问 `evi` 保管区、`PC08-VM01`、原宿主或任何产品仓；未导入、未安装、未执行；对所有者回执中前 8 后 4–5 位省略摘要原样登记并明列完整 64 位 SHA-256 缺口，绝不补造。**

---

## 1. 定位与审批承接

- **【所有者回执事实】执行元信息**：
  - **执行人**：`ROLE-OPS-OWNER`
  - **批准依据**：本轮清单 `SUP-04`（独立有效，对应 G `b0f678c4` 登记）
  - **实际起止**：`2026-12-29 16:03–16:06 UTC+8`
  - **取材与核验隔离代号**：`Net` / `Verify`（同机两独立目录，核验阶段未联网）
  - **工具版本**：`gpgv 2.4.8`（`libgcrypt 1.11.2`）、`pwsh 7.6.11` `Get-FileHash`、`Python 3.13.14` `lzma`、`curl 8.23.0`
- **上游引用**：G `b0f678c4`、08 二轮返修 `0a1bd5f53a4a124c24ac75d3f531c74e42309f7a`（详证 `5c780602...`）、G `0181cb38`、`dd5cd8a`、`ff3f225`。产品双端 `agent/antigravity/pc08a-linux1` `da07931eb19b463808db73df4b22c7f9dd7bad88` 与组合树 `84d778eaa1ff763931c8d2b900b7ac3910038014` 仅作只读引用。

---

## 2. `SUP-04` 离线取材与 `apt-secure(8)` 验签链核对表

| 校验环节 | 【所有者回执事实】（原样脱敏记录） | 缺口 / 边界标注 |
|---|---|---|
| 可信公钥环来源与指纹 | 本机 WSL Ubuntu-24.04 `ubuntu-keyring 2023.11.28.1` 公共文件 `/usr/share/keyrings/ubuntu-archive-keyring.gpg`；`dpkg --verify` 通过；长度 `3607 B`；SHA-256 `80a36b0a…5c31`；2018 归档密钥 `F6ECB3762474EDA9D21B7022871920D1991BC93C`（所有者已确认，与 ISO 2012 密钥 `8439 38DF...` 严格分开） | 完整 64 位 SHA-256 标 **`缺口`**（见第 4 节）；注：WSL 仅作公钥环来源，不代表 `SUP-02` 已验证 |
| `InRelease` 来源与摘要 | `https://archive.ubuntu.com/ubuntu/dists/noble-updates/InRelease`；长度 `126125 B`；SHA-256 `04c104b6…fa43a` | 完整 64 位 SHA-256 标 **`缺口`** |
| `gpgv` 验签结果 | 退出码 `0`；`VALIDSIG` 与主钥指纹均为 `F6ECB3762474EDA9D21B7022871920D1991BC93C`（`Ubuntu Archive Automatic Signing Key (2018)`） | 无数据异常 |
| 元数据与时间可信依据 | `Suite`: `noble-updates`；`Codename`: `noble`；`Components`: `main restricted universe multiverse`；`Architectures`: `amd64 arm64 armhf i386 ppc64el riscv64 s390x`；`Date`: `2026-12-29 07:27:18 UTC`（`15:27:18+08`）；`Valid-Until`: 未提供；**时间可信依据**：系统时钟 + HTTP `Date` 头互证，签名时间 `15:28:09+08`，摘要链一致 → 判定 **`有效`** | 无 |
| `Packages.xz` 校验 | 相对路径 `main/binary-amd64/Packages.xz`；签名预期 `1596716 B` / `04214f9f…b1bf7`；实算 `1596716 B` / `04214f9f…b1bf7`（完全匹配） | 完整 64 位 SHA-256 标 **`缺口`** |
| 单包 `.deb` 校验 | 包名/版本/架构：`bubblewrap` / `0.9.0-1ubuntu0.3` / `amd64`；`Filename`: `pool/main/b/bubblewrap/bubblewrap_0.9.0-1ubuntu0.3_amd64.deb`；索引预期 `50436 B` / `2461f1be…a3094`；实算 `50436 B` / `2461f1be…a3094`（完全匹配）；`Depends`: `libc6 (>= 2.38), libcap2 (>= 1:2.10), libselinux1 (>= 3.1~)`；`Recommends`: `procps` | 完整 64 位 SHA-256 标 **`缺口`**；未扩包单 |

---

## 3. 证据保管、非执行声明与异常留痕

- **【所有者回执事实】保管代号**：`evi`（三件原字节、`ubuntu-archive-keyring.gpg`、`Release.checked`、HTTP 响应头、摘要与验签日志均由所有者保存在 `evi`，不入共享仓）。
- **【未导入/未安装/未执行声明】**：是否导入虚机：`否`；是否安装：`否`；是否执行配置或测试：`否`。
- **【所有者回执事实】异常与停止位置**：无数据不一致、未触发数据停止；工具路径异常 `2` 次已归档且未采信，第 `3` 次成功；时间显示异常已换算并留痕（`07:27:18 UTC` → `15:27:18+08`）。

---

## 4. 明确缺口、后验项与历史保留边界

1. **【缺口】4 枚完整 64 位 SHA-256 待自 `evi` 脱敏补齐**：所有者本次回执所列 4 项 SHA-256 均为前 8 后 4–5 位省略值（`80a36b0a…5c31`、`04c104b6…fa43a`、`04214f9f…b1bf7`、`2461f1be…a3094`）。文书人不访问 `evi` 亦不补造；待所有者从 `evi` 核对日志补出完整 64 位十六进制摘要后即可完成 `SUP-04` 全文无缺口归档。
2. **【缺口】目标虚机依赖实际安装状态**：未访问 `PC08-VM01`，未核 `libc6`、`libcap2`、`libselinux1` 实际安装状态；`SUP-03` 所记 `glibc 2.39-0ubuntu8.8` 属历史基线值，不可代替配置前依赖差额核查，亦不据此扩包单。
3. **【后验项】**：保留至另批导入安装后核验 `/usr/bin/bwrap` 非 `setuid`（`0755`）、`getcap` 为空、安装后二进制 SHA-256 与 `dpkg-query` 实际包增删差额。
4. **【历史保留边界】**：`SUP-02` 关机预检新窗仍待定（不排期、不顺延、不访问现场）；沿用全部保留项（`2ee3c71` 10/10、`T1–T5`/`M1`/`M2`、旧 `SSH 255`/`kill.1.gz`/`8dec784`、`S1–S6`/`T6–T8`/整库停跑、`B1-4 P1` 保留、热转换关闭、`H` 未交还、`B2` 草案、`06` 冻结、`PC08-VM01` 候选与两处检查点/`SNAP-00` 未验证/`09:13` IPv6 缺口）。
