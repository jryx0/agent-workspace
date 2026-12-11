# PC-19a R2 真桥接线与上层处置送审（第 11 轮）

- 项目仓：`C:\Users\Zhn_X\source\pCryoxy.wt\workbuddy-pc19a`
- 分支：`agent/workbuddy/pc19a`
- 送审提交：`be6e0ac`（父 `c531184`）
- 环境：WSL Ubuntu-24.04 / rustc 1.100.0 / 全程 `--offline`
- 时间：2026-12-11

## 0. 先说结论：实测证据本轮交不出来

审核要求「下一次送审交真桥接线及实测证据，重点是 SOCKS5、HTTP CONNECT、三条真实失败路径，以及恢复不完整时的上层处置」。

**实测部分无法交付，原因是桥离线产物仍然缺失，不是没做**：

| 前置项 | 本轮实查结果 |
|---|---|
| `libpc04_abi.so` | 全盘（项目仓、`C:/Users/Public`、`dist`）**无**；`*.so` 在 `.gitignore:26` 内 |
| `xray-676eaf66.tar.gz` | **不存在** |
| WSL 内 Go 工具链 | `which go` → **NO_GO**；Windows 侧 `go1.27.4` 非目标平台 |
| `pc04b-gomodcache` | 不存在 |

没有 `.so` 就没有 `LinuxAbiRuntime::start` 的对象，`load_verified_bridge` 必然失败，SOCKS5/HTTP CONNECT 一个字节都跑不出来。**我不会用替身或构造数据冒充实测**。

因此本轮交付的是**接线代码 + 上层处置 + 可离线验证的单测**，并把未验证部分逐条标注。真实转发验收仍等桥产物（C-6）。

## 1. 范围

本轮改三文件，+178/−2：

```
 crates/daemon-server/src/linux_runtime.rs | 110 +++++++++++++++++++++
 crates/runtime-host/src/lib.rs            |   4 +-
 crates/runtime-host/src/relay.rs          |  66 ++++++++++++++
```

`git diff --check` 通过。`main.rs` / `service.rs` / `recovery.rs`、公开 DTO、IPC、`ErrorCode`、`Cargo.toml|lock`、`native/**`、`services/linux/**` 均未改。

## 2. 真桥接线

### 2.1 `LinuxBridgeGate` 实现 `BridgeGate`

放在 `crates/daemon-server/src/linux_runtime.rs`（该文件本就只归 `linux + x86_64` 编译）。`daemon-server` 已依赖 `runtime-host`，**没有新增跨 crate 依赖**。

这让生产编排与替身走**同一条** `arm_gated`（启桥 → 探测 → 绑定）路径，正是 P1-2 当初要求的形态。

```rust
impl BridgeGate for LinuxBridgeGate {
    async fn start(&mut self, prepared: &PreparedInnerBindings) -> Result<(), ErrorCode> {
        self.close();                                  // 旧运行时不得占住同一批 inner 端口
        let config = (self.config_builder)(prepared)?;  // 配置必须用 prepared 的 inner 端口
        let runtime = LinuxAbiRuntime::start(*self.symbols, &self.data_root, &config, &self.geo, self.allowed_uid)?;
        self.runtime = Some(runtime);
        Ok(())
    }

    async fn probe(&mut self, prepared: &PreparedInnerBindings) -> Result<(), ErrorCode> {
        let Some(runtime) = self.runtime.as_ref() else { return Err(ErrorCode::CoreUnavailable) };
        runtime.status()?;                              // 先把「桥启动即死」变成精确失败
        for address in prepared.inner_addresses() {
            if !connect_with_timeout(&address, self.probe_timeout) {
                return Err(ErrorCode::CoreUnavailable);  // 任一失败 → 外层不会绑定
            }
        }
        Ok(())
    }
}
```

设计取舍：

- **`start` 先 `close()`**：上一轮 gate 的运行时若还活着，会把同一批 inner 端口继续占住，新一次 arm 的准备结果就绑不上。这是复用 gate 实例时的必然要求。
- **`probe` 先查 `status()` 再连端口**：桥启动即崩溃时端口不会监听，只连端口会退化成「等超时」。先查状态能给出确定性的失败原因。
- **探测是纯 TCP connect**：桥在那个端口上说什么协议由桥决定，宿主只断言「有人监听且在 accept」。探测定时 2s，有界。
- **`config_builder` 是 `Box<dyn Fn>`**：配置必须按 `prepared` 的 inner 端口逐次构建，不能一次算好复用；同时避免让 `LinuxBridgeGate` 变成泛型（`BridgeGate` 不应为它引入类型参数）。

### 2.2 明确未验证的部分

以下**全部未在真桥下运行过**，仅通过了编译与类型检查：

1. `config_builder` 的实际产出（protobuf 内容）——由调用方提供，本轮没接任何生产配置构造。
2. `LinuxBridgeGate` 能否成功 `start`——无 `.so`。
3. `probe` 对真实 inner 端口的可达性判断——无桥即无监听者。
4. SOCKS5 握手、HTTP CONNECT 隧道、UDP 关联——全部依赖真桥。
5. 三条真实失败路径（inner 端口被占 / 桥启动失败 / 探测失败）在**真桥**下的表现——替身用例已证明编排，真实路径未验。

## 3. 回滚不完整时的上层处置

审核明确要求：「后续接线须把 `BindFailedRollbackIncomplete` 当作旧监听状态未完全恢复处理，不能沿用普通 `BindFailed` 的重试假设。」

新增纯映射入口：

```rust
impl ArmError {
    pub fn recovery(self) -> ArmRecovery {
        match self {
            Self::Bind(BindError::BindFailedRollbackIncomplete) => ArmRecovery::RebuildListeners,
            Self::Prepare(_) | Self::BridgeStart | Self::Probe | Self::Bind(_) => ArmRecovery::RetrySafe,
        }
    }
}

pub enum ArmRecovery {
    RetrySafe,          // relay 与调用前一致，可重试或回退到上一份已提交配置
    RebuildListeners,   // 曾有监听在服务、现已关闭且未能恢复；必须重建而非重试
}
```

理由：其余失败点（准备被拒、桥起不来、探测失败、票据失效、完整回滚的绑定失败）都保证 relay 服务的与调用前一致，重试安全。**不完整回滚**下至少一个原在服务的监听已关闭，重试同一 arm 会默认接受「服务的比配置要求的少」——这是静默降级，必须区分出来。

这是**纯映射**，不含平台判断、不碰退出码，符合 C-5「退出码确需提前取证时，只做可迁移的纯映射和单测」。真实退出码映射仍等 PC-10。

测试 `arm_recovery_distinguishes_an_incomplete_rollback` 覆盖六种 `RetrySafe` 与一种 `RebuildListeners`，并做了双向变异（见 §5）。

## 4. 门禁

WSL Ubuntu-24.04，rustc 1.100.0，离线：

| 段 | 命令 | 结果 |
|---|---|---|
| 1 | `cargo test -p runtime-host --lib relay::` | **30 passed** |
| 2 | `cargo test -p runtime-host` | **136 passed** |
| 3 | `cargo test -p pcryoxy-daemon` | 7 + 4 + 1 + 1(+1 ignored) 全 passed |
| 4 | `cargo clippy ... -- -D warnings` | **exit 0** |

relay 定向连跑 **5 次**，均 30 passed。

`linux_abi_smoke` 仍是 1 passed / 1 ignored —— ignored 那项就是等桥产物的真桥用例，与之前一致。

## 5. 变异验证

| # | 变异 | 结果 |
|---|---|---|
| P1 | 不完整回滚也映射成 `RetrySafe` | `arm_recovery_distinguishes_an_incomplete_rollback` **红** |
| P2 | 所有 `Bind` 变体都映射成 `RebuildListeners` | 同上 **红** |

两向都变红说明该映射不是空转断言：既不能放宽，也不能过度保守。

上一轮 N4（`convert_all` 失败分支不可达）与 M1（revision 比对作纵深）结论不变，按你的裁定继续如实标注未通过故障注入覆盖。

## 6. 未做的事（阻塞项）

| 项 | 状态 | 归属 |
|---|---|---|
| `libpc04_abi.so` | 缺失 | 桥所有者 |
| 打补丁的 Xray 源码 / `xray-676eaf66.tar.gz` | 缺失 | 桥所有者 |
| 离线 Go 构建产物与 modfile | 缺失 | 桥所有者 |
| 真实 SOCKS5 / HTTP CONNECT / UDP 验收 | **阻塞** | 待上三项 |
| `main.rs` 退出码映射 | 未做 | 等 PC-10 会签 |
| `recovery.rs` 门控收敛 | 未做 | 等桥调用链明确 |
| E1 / E2 / E4 / E5 | 暂停 | 待人类放行 |

PC-19a 仍 `doing`，未合 main、未结卡。

## 7. 需要复审确认

1. **接线形态**：`LinuxBridgeGate` 放在 `daemon-server/src/linux_runtime.rs` 是否合适，还是你希望它落在别处（例如 `runtime-host` 的平台层，但那里拿不到 `AbiV2Symbols`）。
2. **`config_builder` 由调用方注入**是否符合你的预期：本轮没有接生产配置构造，因为 protobuf 构造依赖尚未定稿的桥侧 JSON→protobuf 入口（形态 A 会签中）。若你希望本轮就把构造写死，请指明配置来源。
3. **`ArmRecovery` 是否够用**：目前两档（`RetrySafe` / `RebuildListeners`）。若上层还需要区分「重试」与「回退上一份已提交配置」，我再拆一档。
4. **实测证据**：确认桥产物仍是唯一阻塞项，还是你已知有其他路径可以先跑通一个最小真实转发（例如用未打补丁的 xray-core 只验 SOCKS5 通路，不验业务逻辑）。
