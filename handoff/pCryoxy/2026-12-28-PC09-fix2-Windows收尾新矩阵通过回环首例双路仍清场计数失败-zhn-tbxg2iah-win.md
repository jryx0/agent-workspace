---
project: pCryoxy
card: 09 · PC-09-fix2
author: workbuddy@zhn-tbxg2iah-win~zhn-x-w#pc09-win-verify
model: DeepSeek V4.1 Flash
status: doing（收尾新矩阵 1/1 通过；双节点手动回环首例经所有者批准的输入更正后实跑仍失败于 teardown_counts，其余门均 ok，清场与核空完成；送 G 复审裁定）
---

# 09 · PC-09-fix2 · Windows 收尾新矩阵及回环首例独立补验回执

按 G 签署 [`e84594e`](2026-12-28-G复审08组清场P0停跑与09收尾静审通过-hzh-mac-b.md) 及所有者本批批准执行；未改认领、产品、锁、测试、`#[ignore]` 或依赖。详证见[notes 详证](notes/2026-12-28-PC09-fix2-Windows收尾新矩阵通过回环首例双路仍清场计数失败详证-zhn-tbxg2iah-win.md)。

- **对象/归档**：Gitee `agent/antigravity/pc09-fix2` `e00cb11c5ff164a3256ec8282cb3fc3b045fdedc`（唯一父 `f9fce2f8…`、树 `8bfda38a…`）与 Gitee `main` `d352ca21…` 组合树 `31c1dcd9…`（原样归档 338 文件，`service.rs` `c52faf36…`）。10 项输入与三资产摘要跑前后逐项一致；未下载/改推。
- **隔离与临时限出（已披露并恢复）**：按所有者裁定，由所有者在管理员会话执行本批脚本创建、批后撤销仅绑定隔离账户 SID 的出站 Block 规则（Outbound/Block/Any Profile，地址/程序/协议/端口 Any）；探针实测回环通、非回环自连与子进程均 `WSAEACCES(10013)`；撤销后独立复核规则 0、启用态出站 Block 0、三 Profile `NotConfigured`。隔离基线干净（专属根 0、TEMP 0、cmdkey 0、管道 0、代理无漂移，仅既有非本批 xray 未触及）。
- **资产与标签**：三件实物从锁定离线缓存原样复制到本批资产目录（非下载、无重解析）：`xray.exe` 34864640 / `1ca7a2cf…`、`geoip.dat` 2155495 / `0763120a…`、`geosite.dat` 7729108 / `808ec374760fafba52da740abd233cffa5c702ddda8cb3aa46058c16ecc21ebb`，与两份锁、`docs/BUILD.md` 32–51 行、上游校验一致；独立解析标签得 22 / `ae54ceb8…`、1573 / `9140ca82…`，与锁内 `verifiedTags` 一致；外层 runner 启动前持有 3 文件+1 目录至售后归零才释放。
- **构建与口径**：锁定离线构建一次（29.24 s，`rc=0`），库测试二进制 21636096 B / `25f96539…`；`--list` 18 项中三个相关目标各唯一命中；旧清场/IPC 矩阵同摘要 `2ab173b1…` 不重跑。构建在交互账户完成，测试由隔离账户经自编 `pc09runner`（Job Object 收取+环境净化+持有）直接运行同树预编译单例。
- **实测**：
  - 无核心新矩阵 `windows_relay_teardown_evidence_matrix_in_memory`：**通过**，`rc=0`，27 ms，`1 passed; 0 failed; 0 ignored; 17 filtered out`，未注入核心/Geo/清场 env；随后 inspect 核空。
  - 带核心首例 `windows_offline_loopback_two_node_manual_probe_first_case`：首次启动因本人转写把 Geo 批准摘要写成 65 位而在预验阶段退出 101（`service.rs:4910` `approved_geo_sha256_invalid_hex`，未建任何资源，现场核空，证据保留）；按「首败即停」停住并报所有者，所有者明确授权更正为锁内 64 位值后重跑一次。实跑 **失败（`rc=101`）**，3631 ms，`0 passed; 1 failed; 17 filtered out`，未超时，Job 总进程 10、活跃 0、强杀 0，持有至售后。测试自报 `setup=ok ownership=key_id_recorded business=ok(t_204=2,p1_rt=1,p2_rt=1,peak=1,replay_eq=true,final_eq=true) daemon_started=true daemon_join_ms=65 ipc_probe=ok writer_reacquire=ok final_pointer=ok reap=(ok,ok,ok,ok) clean_counts=err cleanup=Ok("cred_deleted_and_root_removed") geoip_sha256=0763120a… geosite_sha256=808ec374…`。
  - 唯一首败断言 `service.rs:5357:13`：`teardown_counts:bad(p1_clean=0,p1_err=1,p2_clean=0,p2_err=1,h_204=2,h_err=0, milestones=[first#3,replay#4,final#5,disc#6,stop#7,stop_res=ok@#20,reap_fwd#21,fwd_res=ok@#22,reap_other#23,other_res=ok@#24, p1/p2 双向读写量/终点/首错/半关闭/join/done 见详证])`。两路上下行读写量对称，上行均在 daemon 停机阶段 `read_err` 伴数值系统码 `10054`，下行 `eof` 无错，半关闭/join/停机/收取均 ok，靶点两次 204 零错；两路上行被判 err 故 clean=0/err=1，未过门槛，未定位唯一根因、未改门槛、未重试。旧首例 101 单列（同为双路 0/1、204 两次零错）。
- **跑后核验**：专属根 0（清场删凭据并删根）、TEMP pcryoxy 0、cmdkey 0、守护进程 0、管道 0、既有 xray 基线未变、代理标志无漂移；输入/资产/二进制摘要不变；规则已撤。
- **边界**：未扩 17/33 节点/其他矩阵/更新重放/统一门禁；Linux 写锁 P1 与 Windows 154 过 2 忽略沿用；H 未交还，B2 草案，06 冻结；未合入/结卡/部署。送 `#g-review` 裁定。
