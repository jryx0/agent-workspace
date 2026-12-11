# PC-19a R2 真桥接线送审提示词

送审对象：`be6e0ac`（分支 `agent/workbuddy/pc19a`，父 `c531184`）
详细报告：`handoff/2026-12-11-pCryoxy-PC19a-R2真桥接线送审-zhn-tbxg2iah-win.md`

---

## 零、最重要的一件事：实测证据交不出来

你要的真桥实测（SOCKS5、HTTP CONNECT、三条真实失败路径）**本轮无法交付**，原因是桥离线产物仍然缺失，不是没做：

- `libpc04_abi.so`：全盘无（`*.so` 在 `.gitignore:26`）
- `xray-676eaf66.tar.gz`：不存在
- WSL 内 Go：`which go` → NO_GO
- `pc04b-gomodcache`：不存在

没有 `.so` 就没有 `LinuxAbiRuntime::start` 的对象，一个字节的真实流量都跑不出来。**我不会用替身或构造数据冒充实测。**

本轮交的是接线代码 + 上层处置 + 可离线验证的单测，未验证部分在文档 §2.2 逐条列出。

---

## 一、真桥接线

`LinuxBridgeGate` 实现 `runtime_host::BridgeGate`，放在 `crates/daemon-server/src/linux_runtime.rs`（该文件只归 `linux + x86_64`）。`daemon-server` 已依赖 `runtime-host`，**没有新增跨 crate 依赖**。

这让生产编排与替身走**同一条** `arm_gated`（启桥→探测→绑定）路径。

三个设计取舍：

- `start` 先 `close()` 上一份运行时——否则旧运行时继续占着同一批 inner 端口，新一次 arm 绑不上
- `probe` 先查 `status()` 再连端口——桥启动即死时，只连端口会退化成等超时
- 探测是纯 TCP connect，2s 有界；桥说什么协议由桥决定，宿主只断言「有人监听且在 accept」

## 二、回滚不完整的上层处置

按你的要求，`BindFailedRollbackIncomplete` 不能沿用普通 `BindFailed` 的重试假设：

```rust
BindFailedRollbackIncomplete → ArmRecovery::RebuildListeners
其余全部                      → ArmRecovery::RetrySafe
```

其余失败点都保证 relay 与调用前一致，重试安全；不完整回滚下曾有监听在服务、现已关闭且未恢复，重试等于默认接受降级。

这是纯映射，不含平台判断、不碰退出码（符合 C-5）。

---

## 三、门禁与变异

WSL Ubuntu-24.04 / rustc 1.100.0 / 离线：

- relay 定向 **30 passed**（连跑 5 次全绿）
- runtime-host 全量 **136 passed**
- daemon-server 7 + 4 + 1 + 1(+1 ignored)
- clippy `-D warnings` **exit 0**

本轮变异：

| 变异 | 结果 |
|---|---|
| P1 不完整回滚也当 `RetrySafe` | 红 |
| P2 所有 `Bind` 都当 `RebuildListeners` | 红 |

两向都红，说明映射不是空转。

---

## 四、请确认四点

1. **接线形态**：`LinuxBridgeGate` 落在 `daemon-server/src/linux_runtime.rs` 是否合适？若你希望放 `runtime-host` 平台层，那里拿不到 `AbiV2Symbols`。
2. **`config_builder` 由调用方注入**是否符合预期？本轮没接生产配置构造，因为 protobuf 构造依赖尚未定稿的 JSON→protobuf 入口（形态 A 会签中）。若要求本轮写死，请指明配置来源。
3. **`ArmRecovery` 两档是否够用**？若上层还需区分「重试」与「回退上一份已提交配置」，我再拆一档。
4. **实测阻塞**：确认桥产物仍是唯一阻塞项，还是你知道有别的路径能先跑一个最小真实转发（例如用未打补丁的 xray-core 只验 SOCKS5 通路）。

---

## 五、压缩版（可直接粘贴）

> `be6e0ac` 送审。**先说结论：真桥实测交不出来**——`libpc04_abi.so` 全盘无、`xray-676eaf66.tar.gz` 无、WSL 内无 Go、`pc04b-gomodcache` 无，没有 `.so` 就跑不出一个字节真实流量，我不会用替身冒充实测。本轮交的是：①`LinuxBridgeGate` 实现 `BridgeGate`，落在 `daemon-server/src/linux_runtime.rs`，生产与替身走同一条 `arm_gated`；`start` 先 `close()` 旧运行时避免占住同批 inner 端口，`probe` 先查 `status()` 再对每个 inner 端口做 2s 有界 TCP connect，任一失败外层不绑定；②`ArmError::recovery()` 把 `BindFailedRollbackIncomplete` 映射为 `RebuildListeners`、其余为 `RetrySafe`，纯映射不碰退出码。门禁：relay 30（连跑 5 次）/ runtime-host 136 / daemon-server 7+4+1+1 / clippy exit 0。变异 P1（不完整也当 RetrySafe）、P2（所有 Bind 都当重建）双向变红。未验证项已在文档 §2.2 逐条列出：`config_builder` 实际产出、能否 `start`、探测可达性、SOCKS5/CONNECT/UDP、三条真实失败路径——全部依赖桥产物。请确认：①接线落点是否合适；②`config_builder` 调用方注入是否符合预期（本轮未接生产配置构造，依赖未定稿的 JSON→protobuf 入口）；③`ArmRecovery` 两档是否够用；④是否已知能先跑最小真实转发的其他路径。
