---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-linux1-verify
model: Gemini 4 Neon (High)
status: doing（B1 离线实物独立核验完成，待锁负责人复核与所有者另批落锁及真核测试）
---

# 08 · PC-08a-linux1 · B1 离线实物独立核验回执

按所有者 `2026-12-18 14:59 UTC+8` 明确授权（「采用上述范围」），`#pc08a-linux1-verify` 在已登记 Windows 终端（`zhn-tbxg2iah-win`）对既有 `C:\Users\Zhn_X\.agent-tools\cache\pCryoxy\Xray-linux-64.zip` 与包内 `xray` 完成独立、离线、只读静态核验与摘要复算。全程未下载、未执行核心、未解包写盘、未改产品或 `contracts/core-lock.json`（SHA-256 `ce03547362183343862440f6efe4cab8f8c6481ff5034ba86dbe5e79b5bd7588` 未变），未动 `#pc08a-linux1` 实施认领。详证见[B1 离线实物独立核验详证](notes/2026-12-18-pCryoxy-PC08a-linux1-B1离线实物独立核验详证-zhn-tbxg2iah-win.md)。

## 核验结论

- **原包核对（与 `contracts/core-lock.json` 一致）**：`Xray-linux-64.zip` 大小 `16,754,078` 字节（匹配），SHA-256 `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82`（匹配），`testzip()` 全部 CRC32 通过；本地缓存目录无 `.dgst`/`.sha256` 伴随文件，仅归档登记来源为 `XTLS/Xray-core` `v26.11.9`（`676eaf66f8f05d4d558ee7a74b4736623d3feeb9`）。
- **唯一可执行成员**：包内共 5 个成员（无重名、无路径穿越、无软链），`xray` 为唯一 ELF 与唯一具执行权限成员（`0o100755` / `-rwxr-xr-x`），实际大小 **`35,434,620` 字节**，双通道复算 SHA-256 **`e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d`**。
- **ELF 目标、链接与 ABI**：ELF64 little-endian `ET_EXEC`、`e_machine=0x3e`（`x86_64`）、`EI_OSABI=0`；**无 `PT_INTERP`、无 `PT_DYNAMIC`、无 `.note.ABI-tag`**；`.go.buildinfo` 确认 `go1.27.3`、`CGO_ENABLED=0`、`GOOS=linux`、`GOARCH=amd64`、`GOAMD64=v1`、`github.com/xtls/xray-core/main`。属纯 Go 静态链接，**不依赖 GNU libc ABI**（架构确实不能单推 GNU ABI）。
- **静态版本边界**：二进制内含 `Xray `、`github.com/xtls/xray-core` 等静态标识，但未检出 `26.11.9` 或 `676eaf66` 明文 ASCII；确切运行时 `xray version` 输出须待另批真核执行后实证。
