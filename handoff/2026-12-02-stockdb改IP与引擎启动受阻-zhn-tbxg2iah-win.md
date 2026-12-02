# stockdb：NAS 改 IP 至 10.113.125.239 + 引擎无法启动 诊断交接

- 时间：2026-12-02 15:35–15:55（UTC+8）
- 执行：`workbuddy@zhn-tbxg2iah-win`（T2）
- 环境：绿联 DXP4800 / UGOS，宿主名 `ZJSJ`
- 变更性质：运维 + 配置同步（未改官方程序、未改数据）

## 一、结论（一句话）

**引擎"起不来"不是引擎坏了，是这台机器在新 IP 下没有公网出口。** 官方引擎二进制在启动阶段就要做在线校验（内置 DoH `1.12.12.12:443` / `120.53.53.53:443`，以及 `https://a.123128.xyz/version`），连不上就停在 `connect()` 无限重试，**既不 bind 7899 也不报错**，于是 `/db/` 502、容器 unhealthy。

## 二、证据链

| 观测 | 结果 |
|---|---|
| `10.113.125.239:8080` | 200（nginx 正常） |
| `10.113.125.239:7899` | 502（引擎未监听） |
| 旧 IP `10.113.124.232` | 完全超时（已释放） |
| `ss -lntp \| grep 7899` | 只有 `docker-proxy`，容器内无监听 |
| 容器内 `curl 127.0.0.1:7899` | `000` |
| 引擎进程内核栈 `/proc/<pid>/stack` | `__inet_stream_connect` → `connect()` 阻塞 |
| 该进程 SYN_SENT 目标 | `1.12.12.12:443`、`120.53.53.53:443` |
| 引擎二进制字符串 | `1.12.12.12` / `120.53.53.53` / `doh.pub` / `https://a.123128.xyz/version` |
| 宿主 DNS（dnsmasq 127.0.0.1） | 解析全部超时；上游 `10.255.252.131`、`202.103.24.68` 均不可达 |
| 公网 TCP 443（223.5.5.5） | 不通 |
| 网关 `10.113.125.254` | ARP `REACHABLE`（2c:97:b1:e7:48:09），但 ping / 22 / 80 / 443 **全部不通** |
| 网关 `10.113.125.1` | ARP `INCOMPLETE`（不存在） |
| 今日同步日志 | 09:00、13:00 均 `源站不可用(/version 探测 code=000)`，跳过 |

结论：链路层通（ARP 有回应）、三层被拦——最可能是**新 IP 未在交换机/准入系统登记（IP-MAC 绑定 / 802.1x / ACL）**，或该 VLAN 无三层上行。这一步只能网管处理。

## 三、本次已做（可复现）

1. **配置换 IP**（旧 `10.113.124.232` → 新 `10.113.125.239`）
   - `web/index.html` 2 处（页面显示 `#ep`、JS `location.hostname` 兜底），备份 `.bak.ip<TS>`，MD5 后 `bd76062ee6b87498447a1a799e6920a4`
   - `stockdb-运维与接入手册.md` 16 处，同样备份
   - 检查后确认：`sync.html` 全用相对路径、`webconf/default.conf` 用 docker 网桥 `172.18.0.1`、cron 无硬编码宿主 IP，均**无需改**
2. **新增引擎自愈守卫**（避免网络恢复后数小时无人拉起）
   - `scripts/engine-guard.sh`（755）+ `/etc/cron.d/stockdb-engine-guard`（`*/5 * * * *`）
   - 逻辑：7899 通 → 退出；否则探官方 `/version`，**只有可达才** `docker exec -d stockdb engine-ctl.sh start`；600s 冷却（`data/engine-guard.last`）；日志 `logs/engine-guard.log`
   - 现场试运行：引擎 down + 源站不可达 → 8s 内静默退出、零日志噪音
3. **诊断残留已清理**：临时加的 `iptables -I DOCKER-USER ... REJECT`（1.12.12.12 / 120.53.53.53）与 `ip route ... unreachable 1.12.12.12/32` 已全部删除并复核（`iptables -S DOCKER-USER` 恢复原三条、`ip route` 无残留）
4. 归档 `~/.agent-docs/绿联NAS/261111｜重建｜stockdb docker 引擎与看板重建/`：新增 `脚本/engine-guard.sh`、`脚本/stockdb-engine-guard`；`脚本/index.html`、`脚本/stockdb-运维与接入手册.md` 换 IP；主提示词补「已知坑 9/10」、cron/目录/落位/修改点/速查/MD5，文件数 24→26

## 四、需要人类处理（阻塞项）

1. **让网管放行新 IP**：把 `10.113.125.239` 与 MAC `6c:1f:f7:0c:da:f5`（bond0，eth0 在用、eth1 无载波）在交换机/准入系统做绑定或放行；并确认该口 VLAN 的三层网关确为 `10.113.125.254` 且有上行。
2. 顺手确认 DNS：`/etc/resolv.conf` 上游 `10.255.252.131`、`202.103.24.68` 也需随网络一起可达（UGOS 管理界面里配，别手改文件）。
3. 网络通了之后**不需要人工启动引擎**：守卫 5 分钟内会拉起；也可在看板点「启动引擎」，或 `docker exec stockdb /stockdb/scripts/engine-ctl.sh start`。

## 五、验收标准（网络恢复后）

```bash
curl -s -o /dev/null -w '%{http_code}\n' http://10.113.125.239:7899/?cmd=get&t=股票代码   # 200
curl -s http://10.113.125.239:8080/db/?cmd=get&t=日k:600519:*\&json=1 | tail -c 200      # 有最新交易日
docker ps --format '{{.Names}} {{.Status}}'                                              # stockdb 变 healthy
tail -5 /volume1/docker/stockdb/logs/engine-guard.log                                    # 见"拉起成功"
```

## 六、未做 / 边界

- 未改官方二进制、镜像、数据、`sync.sh`、`engine-ctl-server.py`、`default.conf`、token
- 未动 UGOS 网络配置（网关/DNS 需在 UGOS 界面改，避免系统自愈覆盖）
- 未重启容器（重启也起不来，只会多一次失败记录）
- 口令仅当次使用，未落盘/未回显/未入 Git
