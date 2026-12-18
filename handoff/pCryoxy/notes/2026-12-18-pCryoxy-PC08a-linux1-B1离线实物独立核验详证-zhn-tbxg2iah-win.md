---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify
model: Gemini 4 Neon (High)
---

# 08 · PC-08a-linux1 · B1 离线实物独立核验详证

依据 [G 签署与 08 核验边界](../2026-12-18-G签署09调度器与08核验边界-hzh-mac-b.md)（及 [详证](2026-12-18-G签署09调度器与08核验边界-hzh-mac-b.md) §08）与所有者 `2026-12-18 14:59 UTC+8` 明确转发授权（「采用上述范围」），在已登记 Windows 验证终端 `zhn-tbxg2iah-win` 完成对既有 `Xray-linux-64.zip` 与包内 `xray` 的独立、离线、只读核验。

## 1. 授权范围、基线与只读边界

- **所有者授权原文**：
  > 本次仅授权 `#pc08a-linux1-verify` 在已登记的 Windows 验证终端独立、离线、只读核对已有的 `Xray-linux-64.zip` 和包内 `xray`，允许读取归档成员与静态元数据、复算摘要、按规范提交核验回执。不得下载、执行核心、修改产品或锁文件。B1 落锁和真核测试另批。
- **仓库与锁文件只读核对**：
  - `~/source/pCryoxy` 与 `~/source/pCryoxy.wt/antigravity-pc08a-linux1` `git status --porcelain` 均为空。
  - `c7e39d19a32e9289b4117cc8b6b4719ad8fa8f4d` 下 `contracts/core-lock.json` SHA-256 为 `ce03547362183343862440f6efe4cab8f8c6481ff5034ba86dbe5e79b5bd7588`（与主工作区一致，未改动）。
  - `crates/plugin-xray/src/supervisor.rs` 第 78–109 行：`pin_from_lock` 读取 `assets[platform=="linux" && architecture=="x86_64"].executable` 的 `size` 与 `sha256`，`linux_executable_pin_present()` 仅据此判定 B1 钉值是否就绪。
- **执行禁令遵守**：全程零网络下载、零解包落盘、零二进制执行、未设 `PC07_XRAY_BIN`、未改产品或锁文件、未改原实施认领 `#pc08a-linux1`。

## 2. `Xray-linux-64.zip` 来源、大小、摘要与完整性

- **既有文件路径**：`C:\Users\Zhn_X\.agent-tools\cache\pCryoxy\Xray-linux-64.zip`（本机文件修改时间 `2026-12-14 16:50:44 UTC+8`）。
- **伴随文件核查**：`C:\Users\Zhn_X\.agent-tools\cache\pCryoxy\` 内无 `.dgst` / `.sha256` 等上游校验伴随文件；上游来源按 `contracts/core-lock.json` 声明为 `https://github.com/XTLS/Xray-core/releases/download/v26.11.9/Xray-linux-64.zip`（`upstream.tag = v26.11.9`，`upstream.commit = 676eaf66f8f05d4d558ee7a74b4736623d3feeb9`），另同目录存在 `2026-12-14 16:50:50 UTC+8` 的已解包目录 `xray-v26.11.9-linux-64/`（本次未触碰、未执行）。
- **独立复算结果（对比 `contracts/core-lock.json` `assets[0]`）**：
  - **大小**：`16,754,078` 字节（锁声明 `16754078`，**一致**）。
  - **SHA-256**：`b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82`（锁声明 `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82`，**一致**）。
  - **ZIP 完整性**：Python `zipfile.ZipFile.testzip()` 返回 `None`（全部 5 个成员 CRC32 校验通过）；无重名成员、无 `..`/绝对路径/`\` 路径穿越、无目录项、无软链接。

## 3. 归档全部成员逐项核验（内存只读）

| 成员路径 | 压缩大小 (B) | 实际字节数 (B) | CRC32 | 压缩方式 / 系统 | Unix 权限 (`external_attr`) | 时间戳 | ELF / 可执行 | 独立复算 SHA-256 |
|---|---:|---:|---|---|---|---|---|---|
| `geosite.dat` | 2,405,794 | 7,760,982 | `0x58a518e4` | 8 (`DEFLATE`) / `3` | `0o100644` (`-rw-r--r--`, `0x81a40000`) | `2026-01-01 00:00:00` | 否 / 否 | `daaae9760ab5e687845817967257a6e9883d42ac9c09f4b774a32bd5cb39b4d7` |
| `README.md` | 4,293 | 12,750 | `0x97268014` | 8 (`DEFLATE`) / `3` | `0o100644` (`-rw-r--r--`, `0x81a40000`) | `2026-01-01 00:00:00` | 否 / 否 | `067de2af6dc3cfdd17e64ce8e9d47fd0dd4371570f0aa69938a9d51acd0143b3` |
| `LICENSE` | 5,293 | 16,725 | `0x03306991` | 8 (`DEFLATE`) / `3` | `0o100644` (`-rw-r--r--`, `0x81a40000`) | `2026-01-01 00:00:00` | 否 / 否 | `1f256ecad192880510e84ad60474eab7589218784b9a50bc7ceee34c2b91f1d5` |
| **`xray`** | **13,679,059** | **35,434,620** | **`0x39f5609d`** | **8 (`DEFLATE`) / `3`** | **`0o100755` (`-rwxr-xr-x`, `0x81ed0000`)** | **`2026-01-01 00:00:00`** | **是 (`7f454c46`) / 是** | **`e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d`** |
| `geoip.dat` | 658,897 | 2,950,563 | `0xe6031095` | 8 (`DEFLATE`) / `3` | `0o100644` (`-rw-r--r--`, `0x81a40000`) | `2026-01-01 00:00:00` | 否 / 否 | `283119b5c7679d3cc9a750e1b6da693ecfd42e5d5036b57f0c2d0505f76e36f4` |

- `xray` 经 `zf.read("xray")` 与独立流式 `zf.open("xray")` 双通道复算，大小均精确为 **`35,434,620` 字节**，SHA-256 均精确为 **`e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d`**，且为压缩包内**唯一**可执行与 ELF 成员。

## 4. 包内 `xray` 静态 ELF / Go 元数据与 ABI 分析（零执行）

- **ELF64 头**：
  - `e_ident`：`\x7fELF`、`EI_CLASS=2`（ELF64）、`EI_DATA=1`（LSB 小端）、`EI_VERSION=1`、`EI_OSABI=0`（SYSV/None）、`EI_ABIVERSION=0`
  - `e_type=2`（`ET_EXEC`）、`e_machine=0x3e`（`x86_64`）、`e_entry=0x4b1da0`、`phnum=5`、`shnum=14`
- **Program Headers（5 项）**：
  - `PT_PHDR`、`PT_LOAD` × 3、`PT_GNU_STACK`
  - **`PT_INTERP` 不存在**（`None`）；**`PT_DYNAMIC` 不存在**；无 `PT_NOTE`（亦无 `.note.ABI-tag`、`.note.gnu.build-id`、`.dynsym`）。
- **Section Headers（14 项）**：
  - `''`、`.text`、`.rodata`、`.gopclntab`、`.go.type`、`.go.func`、`.go.buildinfo`、`.go.fipsinfo`、`.go.module`、`.noptrdata`、`.data`、`.bss`、`.noptrbss`、`.shstrtab`。
- **Go `.go.buildinfo`（`ptrSize=8`, `flags=2`）**：
  - Go 编译器版本：**`go1.27.3`**
  - 主模块：`path github.com/xtls/xray-core/main`、`mod github.com/xtls/xray-core (devel)`（另含 44 条依赖）
  - 构建参数：`-buildmode=exe`、`-compiler=gc`、`-gcflags=all=-l=4`、`-trimpath=true`、**`CGO_ENABLED=0`**、**`GOOS=linux`**、**`GOARCH=amd64`**、**`GOAMD64=v1`**
- **ABI 与版本边界说明**：
  - 由 `PT_INTERP` 缺失、`PT_DYNAMIC` 缺失及 `CGO_ENABLED=0` 共同证实：该 `xray` 为**纯 Go 静态链接 ELF64 `x86_64` 可执行文件**，不依赖动态链接器与 GNU libc（`glibc`）ABI（回应 G 复审「架构不能单独证明 GNU ABI」——此处实证为静态纯 Go、非 GNU 动态链接）。
  - 静态字符串可检索到 `Xray `（12 处，含 `Xray linuxamd64`、`Xray Inc`、`Run Xray with config`）等标识，但二进制原始字节中未检出 `26.11.9` 或 `676eaf66` 明文 ASCII（`mod` 字段显示 `(devel)`）。因此，静态核验**不能替代**运行时 `xray version` 输出与真核 `linux_core` 行为实证，后者须待另批授权后执行。

## 5. 供锁负责人与所有者 B1 裁定参考的数据（未落锁）

以下信息仅作为本次只读核验实测结果上报，**本次未修改 `contracts/core-lock.json`**：

```json
"executable": {
  "path": "xray",
  "size": 35434620,
  "sha256": "e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d"
}
```

- **保留边界**：B1 落锁、原生同树复跑、`PC07_XRAY_BIN` 与 `5+1` 真核测试、生产更新与重放、组合树门禁及整卡终审均待另批；原实施认领 `#pc08a-linux1` 不变，未合入、未结卡、未部署。
