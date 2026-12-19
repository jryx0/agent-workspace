---
project: pCryoxy
card: 08 · PC-08a-linux1
author: antigravity@zhn-tbxg2iah-win~zhn-x-w#pc08a-lock-review
model: Gemini 4 Neon (Medium)
---

# 08 · PC-08a-linux1 · B1 锁负责人独立复核详证

## 1. 授权依据与角色边界

- **前置裁定**：[G 复审 `673524b`](2026-12-18-G复审08补证与09接线退修-hzh-mac-b.md)（`bab892a` 对 `ac4e5aa` 的静态补证已收件通过，原实施 `#pc08a-linux1` 与原验证 `#pc08a-linux1-verify` 不重复核验；锁负责人须获明确授权后独立从已有原包取证，再与测试维护者会签）。
- **前置回执**：[B1 离线实物独立核验 `ac4e5aa`](../2026-12-18-pCryoxy-PC08a-linux1-B1离线实物独立核验-zhn-tbxg2iah-win.md)、[B1 核验补证 `bab892a`](../2026-12-18-pCryoxy-PC08a-linux1-B1核验补证-zhn-tbxg2iah-win.md)。
- **本次授权与角色**：所有者于 `2026-12-19 08:45 UTC+8` 指定本会话担任**锁负责人**，并明确回复「同意」授权在 `zhn-tbxg2iah-win` 上独立、离线、只读核验既有 `C:\Users\Zhn_X\.agent-tools\cache\pCryoxy\Xray-linux-64.zip` 与包内 `xray` 并提交锁负责人独立复核回执至 `~/.agent-shared`。
- **严格边界**：本会话仅作锁负责人复核，不兼任测试维护者；未下载、未解包写盘、未执行核心、未修改产品代码/`contracts/core-lock.json`/`tests.rs`、未设置 `PC07_XRAY_BIN`、未解除忽略。

## 2. 原始核验命令与实际退出码

以下完整记录本次独立复核执行的全部命令与实际退出码（无省略）。

### 2.1 Git 引用、`core-lock.json` blob 与缓存目录核对（`rc=0`）

```powershell
git rev-parse refs/heads/agent/antigravity/pc08a-linux1 refs/remotes/origin/agent/antigravity/pc08a-linux1 refs/remotes/github/agent/antigravity/pc08a-linux1 refs/remotes/origin/main; git hash-object c7e39d1:contracts/core-lock.json 2>$null; git rev-parse c7e39d1:contracts/core-lock.json origin/main:contracts/core-lock.json; Get-ChildItem -Force "$env:USERPROFILE\.agent-tools\cache\pCryoxy" | Format-Table Name, Length, LastWriteTimeUtc -AutoSize
```

实际输出摘要（`rc=0`）：
- `refs/heads/agent/antigravity/pc08a-linux1`: `c7e39d19a32e9289b4117cc8b6b4719ad8fa8f4d`
- `refs/remotes/origin/agent/antigravity/pc08a-linux1`: `c7e39d19a32e9289b4117cc8b6b4719ad8fa8f4d`
- `refs/remotes/github/agent/antigravity/pc08a-linux1`: `c7e39d19a32e9289b4117cc8b6b4719ad8fa8f4d`
- `refs/remotes/origin/main`: `d352ca21415422e0b6be6e140b9e6acd028a4e4c`
- `c7e39d1:contracts/core-lock.json` 与 `origin/main:contracts/core-lock.json` 同为 blob `f8349df3b145b5a480be72b6b3f3a782f7f2a49c`
- 缓存项 `Xray-linux-64.zip`: `Length=16754078`, `LastWriteTimeUtc=2026/12/14 8:50:44`；目录内无 `.dgst` / `.sha256` 伴随文件。

### 2.2 PowerShell 原包大小与 SHA-256 核对（`rc=0`）

```powershell
Get-FileHash -Algorithm SHA256 "$env:USERPROFILE\.agent-tools\cache\pCryoxy\Xray-linux-64.zip" | Format-List Algorithm, Hash, Path; (Get-Item "$env:USERPROFILE\.agent-tools\cache\pCryoxy\Xray-linux-64.zip").Length
```

实际输出（`rc=0`）：
- `Hash`: `B651F7E1D9966EE2C1B1EE1BF8B52C72771824D3065DCE96BBC8BCC19ED95F82`
- `Length`: `16754078`

### 2.3 Git Bash `core-lock.json` SHA-256 与 Python 路径核对（`rc=0`）

```powershell
& "C:\Program Files\Git\bin\bash.exe" -c 'git -C ~/source/pCryoxy show c7e39d1:contracts/core-lock.json | sha256sum; git -C ~/source/pCryoxy show origin/main:contracts/core-lock.json | sha256sum; command -v python python3'
```

实际输出（`rc=0`）：
- `ce03547362183343862440f6efe4cab8f8c6481ff5034ba86dbe5e79b5bd7588 *-`（`c7e39d1` 与 `origin/main` 一致）
- `/c/Users/Zhn_X/AppData/Local/Programs/Python/Python314/python`（与 `python3`）

### 2.4 Git Bash `unzip -p` 通道独立核对包内 `xray` 大小与 SHA-256（`rc=0`）

```powershell
& "C:\Program Files\Git\bin\bash.exe" -c 'unzip -p ~/.agent-tools/cache/pCryoxy/Xray-linux-64.zip xray | tee >(wc -c >&2) | sha256sum'
```

实际输出（`rc=0`）：
- 字节数：`35434620`
- SHA-256：`e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d *-`

### 2.5 Python 内存级 ZIP / ELF64 / `.go.buildinfo` 解析

1. 首次尝试在 `bash -c '...'` 内嵌单引号 heredoc 因引号转义产生语法错误，退出码 **`rc=1`**（未执行任何读取或修改）。
2. 改用 PowerShell here-string 管道传入 `python -` 执行成功，退出码 **`rc=0`**。完整脚本如下：

```python
import hashlib, os, stat, struct, zipfile

zip_path = os.path.join(os.environ["USERPROFILE"], ".agent-tools", "cache", "pCryoxy", "Xray-linux-64.zip")
with open(zip_path, "rb") as f:
    raw_zip = f.read()
print(f"ZIP_SIZE={len(raw_zip)}")
print(f"ZIP_SHA256={hashlib.sha256(raw_zip).hexdigest()}")

with zipfile.ZipFile(zip_path, "r") as zf:
    bad = zf.testzip()
    print(f"TESTZIP={bad}")
    infos = zf.infolist()
    names = [i.filename for i in infos]
    print(f"MEMBER_COUNT={len(infos)}")
    print(f"DUP_NAMES={len(names) != len(set(names))}")
    for i in infos:
        mode = i.external_attr >> 16
        is_symlink = stat.S_ISLNK(mode)
        traversal = i.filename.startswith("/") or ".." in i.filename.split("/")
        hdr = zf.read(i.filename)[:4]
        is_elf = (hdr == b"\x7fELF")
        print(f"MEMBER name={i.filename!r} size={i.file_size} csize={i.compress_size} mode={oct(mode)} symlink={is_symlink} traversal={traversal} elf={is_elf}")
    xray = zf.read("xray")

print(f"XRAY_SIZE={len(xray)}")
print(f"XRAY_SHA256={hashlib.sha256(xray).hexdigest()}")

magic = xray[:4]
ei_class, ei_data, ei_ver, ei_osabi, ei_abiver = struct.unpack("<5B", xray[4:9])
e_type, e_machine, e_version, e_entry, e_phoff, e_shoff, e_flags, e_ehsize, e_phentsize, e_phnum, e_shentsize, e_shnum, e_shstrndx = struct.unpack("<HHIQQQIHHHHHH", xray[16:64])
print(f"ELF magic={magic!r} class={ei_class} data={ei_data} osabi={ei_osabi} type={e_type} machine={hex(e_machine)} phnum={e_phnum} shnum={e_shnum}")

pt_types = [struct.unpack("<I", xray[e_phoff + idx * e_phentsize : e_phoff + idx * e_phentsize + 4])[0] for idx in range(e_phnum)]
print(f"HAS_PT_INTERP={3 in pt_types} HAS_PT_DYNAMIC={2 in pt_types}")

shstr_off_hdr = e_shoff + e_shstrndx * e_shentsize
_, _, _, _, shstr_off, shstr_size = struct.unpack("<IIQQQQ", xray[shstr_off_hdr : shstr_off_hdr + 40])
shstr = xray[shstr_off : shstr_off + shstr_size]

sections = {}
for idx in range(e_shnum):
    off = e_shoff + idx * e_shentsize
    sh_name, sh_type, sh_flags, sh_addr, sh_offset, sh_size = struct.unpack("<IIQQQQ", xray[off : off + 40])
    end = shstr.find(b"\x00", sh_name)
    name = shstr[sh_name:end].decode("utf-8", "replace")
    sections[name] = (sh_type, sh_offset, sh_size)

note_abi = ".note.ABI-tag" in sections
go_bi = ".go.buildinfo" in sections
print(f"HAS_NOTE_ABI_TAG={note_abi} HAS_GO_BUILDINFO={go_bi}")

if go_bi:
    _, bi_off, bi_size = sections[".go.buildinfo"]
    bi = xray[bi_off : bi_off + bi_size]
    print(f"GO_BI_MAGIC={bi[:14]!r} ptr_size={bi[14]} flags={bi[15]}")
    def read_varint(buf, pos):
        val, shift = 0, 0
        while True:
            b = buf[pos]; pos += 1
            val |= (b & 0x7f) << shift
            if not (b & 0x80):
                return val, pos
            shift += 7
    pos = 32
    vlen, pos = read_varint(bi, pos)
    go_ver = bi[pos : pos + vlen].decode("utf-8", "replace"); pos += vlen
    mlen, pos = read_varint(bi, pos)
    mod_info = bi[pos : pos + mlen].decode("utf-8", "replace")
    print(f"GO_VERSION={go_ver}")
    for line in mod_info.splitlines():
        if line.startswith(("path\t", "mod\t", "build\t")):
            print(f"GO_BI_LINE={line}")

print(f"ASCII_26_11_9={b'26.11.9' in xray}")
print(f"ASCII_676EAF66={b'676eaf66' in xray}")
print(f"ASCII_XRAY_CORE={b'github.com/xtls/xray-core' in xray}")
```

完整输出（`rc=0`）：

```text
ZIP_SIZE=16754078
ZIP_SHA256=b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82
TESTZIP=None
MEMBER_COUNT=5
DUP_NAMES=False
MEMBER name='geosite.dat' size=7760982 csize=2405794 mode=0o100644 symlink=False traversal=False elf=False
MEMBER name='README.md' size=12750 csize=4293 mode=0o100644 symlink=False traversal=False elf=False
MEMBER name='LICENSE' size=16725 csize=5293 mode=0o100644 symlink=False traversal=False elf=False
MEMBER name='xray' size=35434620 csize=13679059 mode=0o100755 symlink=False traversal=False elf=True
MEMBER name='geoip.dat' size=2950563 csize=658897 mode=0o100644 symlink=False traversal=False elf=False
XRAY_SIZE=35434620
XRAY_SHA256=e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d
ELF magic=b'\x7fELF' class=2 data=1 osabi=0 type=2 machine=0x3e phnum=5 shnum=14
HAS_PT_INTERP=False HAS_PT_DYNAMIC=False
HAS_NOTE_ABI_TAG=False HAS_GO_BUILDINFO=True
GO_BI_MAGIC=b'\xff Go buildinf:' ptr_size=8 flags=2
GO_VERSION=go1.27.3
GO_BI_LINE=mod	github.com/xtls/xray-core	(devel)	
GO_BI_LINE=build	-buildmode=exe
GO_BI_LINE=build	-compiler=gc
GO_BI_LINE=build	-gcflags=all=-l=4
GO_BI_LINE=build	-trimpath=true
GO_BI_LINE=build	CGO_ENABLED=0
GO_BI_LINE=build	GOARCH=amd64
GO_BI_LINE=build	GOOS=linux
GO_BI_LINE=build	GOAMD64=v1
ASCII_26_11_9=False
ASCII_676EAF66=False
ASCII_XRAY_CORE=True
```

## 3. 逐项比对表

| 核对项 | `contracts/core-lock.json` | `#pc08a-linux1-verify` (`ac4e5aa` / `bab892a`) | `#pc08a-lock-review` 独立复核 | 一致性 |
|---|---|---|---|---|
| `Xray-linux-64.zip` 大小 | `16754078` | `16754078` | `16754078`（双通道） | 一致 |
| `Xray-linux-64.zip` SHA-256 | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` | `b651f7e1...95f82` | `b651f7e1d9966ee2c1b1ee1bf8b52c72771824d3065dce96bbc8bcc19ed95f82` | 一致 |
| 归档成员数与安全性 | — | 5 成员、无重名/软链/穿越 | 5 成员、`testzip()==None`、无重名/软链/穿越 | 一致 |
| 唯一可执行 ELF 成员 | 缺失 `executable` | `xray` (`0o100755`) | `xray` (`0o100755`) | 一致 |
| `xray` 大小 | 待补 | `35434620` | `35434620`（`unzip -p` + Python） | 一致 |
| `xray` SHA-256 | 待补 | `e87bce58...6a66d` | `e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d` | 一致 |
| ELF 与 Go buildinfo | `abi: "unknown"` | ELF64 LE `ET_EXEC` `x86_64`、`go1.27.3` `CGO_ENABLED=0` `linux/amd64` | ELF64 LE `ET_EXEC` `x86_64`、`go1.27.3` `CGO_ENABLED=0` `GOOS=linux` `GOARCH=amd64` `GOAMD64=v1` | 一致 |

## 4. 缺失项与边界声明

- 本地缓存目录 `~/.agent-tools/cache/pCryoxy/` 无 `.dgst`/`.sha256` 伴随校验文件与 HTTP 下载日志。
- 二进制 `xray` 内未检出 `26.11.9` 或 `676eaf66` 明文 ASCII；确切运行时版本号须待所有者另批真核联验后实证。
- 无 `PT_INTERP`、无 `PT_DYNAMIC`、无 `.note.ABI-tag`；`contracts/core-lock.json` 的 `linux/x86_64` 仍保留 `abi: "unknown"`，不追认历史 WSL 执行。

## 5. 锁负责人拟落锁提案与测试维护者会签要点

1. **锁负责人拟变更（待测试维护者会签且所有者另批写权后实施）**：仅在 `contracts/core-lock.json` 的 `linux/x86_64` 对象下增加以下 `executable` 字段，其余字段（含 `"abi": "unknown"`）保持不变：

```json
      "executable": {
        "path": "xray",
        "size": 35434620,
        "sha256": "e87bce586acdb9136aa5b1f1d9c8db9f1ea1d145b6d86368c7f6f662f9f6a66d"
      }
```

2. **移交测试维护者会签点**：`c7e39d1:crates/core-updater/src/core_version/tests.rs` 第 589–601 行当前直接以 `core-lock.json` 中的 `linux/x86_64` 断言 `RejectionReason::MissingExecutablePin`。落锁后该断言将失效，需由测试维护者独立会签最小测试调整方案（保留无钉负例与 `abi=unknown` 拒绝，生产校验不变），会签完成后一并报所有者审批写权。
