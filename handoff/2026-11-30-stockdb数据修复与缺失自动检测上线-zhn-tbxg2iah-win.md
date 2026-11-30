# stockdb 数据修复入口 + 缺失自动检测上线

- **日期**：2026-11-30 14:40–15:10（UTC+8）
- **责任**：workbuddy@zhn-tbxg2iah-win
- **档位**：T2（改共享仓 + 部署到 NAS）
- **规范**：rules v3.0.1
- **人类指令**：① stockdb 新增自动修复接口（仅单股单日，禁批量）；② 看板加「数据修复」入口，手工录参补数据，数据落 NAS；③ 具备自动发现缺失并自动修复的能力，不碰官方红线，一次不成功即停；④ 记录本次更新。
- **人类追加**：自动检测放在 16:30 那次同步之后，且必须确认同步已完成。

## 一、先决调研

1. 官网 11-27 公告：新增「自动数据修正（手动/AI 提交）」，入口 `https://a.123128.xyz/auto_repair`，页内实际调用 `POST /auto_update`、`GET /pending`、`POST /pending/resolve`。
2. 官方提示词里的 `http://127.0.0.1:8000/auto_update` 是**本地客户端**端口模板；NAS 为 0.3.5，无该本地服务（宿主 8000 无监听，系统层转发返回 502/10061）。**线上接口可直接调用**，NAS 实测 `GET /pending` = 200。
3. NAS 现状：7899 引擎在线、8080 看板在线；最新交易日 20261127；`日k:code:date` 单日查询可用且轻量（0.4s 全量）。
4. 结论：不升级官方程序，NAS 侧新增受控代理对接线上接口，零改动官方二进制。

## 二、改动清单

| 文件/位置 | 改动 |
|---|---|
| `scripts/repair-server.py`（新，755） | 监听 `172.18.0.1:7911`，token 校验；仅 `POST /auto_update`；强校验 k/code/date/reason；本地 `data/repair-state.json` 当日防重复（409）；转发官方 HTTPS 并 SSE 原样回传；`status=已更新/需更新` 时 `docker exec -d stockdb sync.sh` 落 NAS |
| `scripts/repair-detect.py`（新，755） | 16:45/17:15 检测；先确认 16:30 同步完成（无 sync.sh 进程 + 当天日志最后 `=== 同步结束` 时间 ≥16:30 且 `result=OK`）；基准日取 600519 日k 最后日期；对关注清单逐只查 `日k:code:基准日`；只提交 1 单，失败即停不重试 |
| `web/sync.html` | 页头加「数据修复 →」，新增弹窗表单（k/code/date/reason）+ SSE 进度日志 + 409/429 拒绝提示；成功后 4s 刷新看板 |
| `webconf/default.conf` | 新增 `/repair/` → `172.18.0.1:7911`，注入 token，`proxy_buffering off`（SSE 必需） |
| `conf/repair_watchlist.txt`（新） | 关注清单：600519 / 000001 / 300750 |
| `/etc/cron.d/stockdb-repair`（新） | 每分钟探活 7911，nohup 拉起（仿 stockdb-ctl） |
| `/etc/cron.d/stockdb-repair-detect`（新） | 工作日 16:45 / 17:15 跑检测 |

备份：`web/sync.html.bak.20261130-repair`、`webconf/default.conf.bak.20261130-repair`。

**MD5（NAS 实文件）**：repair-server.py `3d140bde46a530da368aeac732f3b344`；repair-detect.py `c92b05f6783fc72eba5ba5b5ed0395ea`；sync.html `fe0e34f4e1ce302ce9336c37f3cc4e17`（32202B）；default.conf `70e013ac89a217c06954955bf4c9a424`；cron `2fb914930307782d71e4af151593dea2` / `8504a9373b412db45b04b75683f0bb62`。

## 三、自检结果

1. 本地：`py_compile` 两份 Python 通过；`node --check` 抽取的看板脚本通过；nginx `-t` 通过。
2. 反代：`http://10.113.124.232:8080/repair/health` = 200 `{"ok":true}`。
3. 页面：`/sync.html` 200 / 32202B，数据修复相关特征命中 11 处。
4. 参数校验：非法 code → 本地 400（未触达官方）；非交易日 20261128 → 官方 400「不是交易日」，链路完整。
5. SSE：`日k 300750 20261127` → `progress 参数校验/通过` → `progress 本地校验/无需更新` → `done 完成`；`repair.log` 记 `result=done`，**未触发同步**（sync 日志 mtime 不变）。
6. 防重复：同 (k,code,date) 二次提交 → 本地 409。
7. 时间门禁：`repair-detect.py --dry-run` 在 14:54 运行，正确识别「最近一轮 14:54:34 早于 16:30」并跳过。
8. 服务：`ss` 见 `172.18.0.1:7911`，cron 每分钟探活记录正常。

## 四、异常与处置

1. **自检期间误触发一次同步**：初版用 `"需更新" in text` 判断，`"无需更新"` 含该子串 → 600519/20261127 的只读测试触发了 `sync.sh`（14:54:02–14:54:34）。已改为解析 SSE `data` JSON 的 `status` 字段精确匹配 `已更新/需更新`，复测 `result=done` 不再触发。
2. **该轮 sync 日志 `result=FAIL`**：更新器源 0 报 `error: bad manifest JSON`，源 1 正常（3 文件、100%、failed=0），引擎第 1 次拉起成功。FAIL 来自 sync.sh 既有判定命中 `bad manifest JSON`，与本次改动无关；数据实际已同步。看板可能出现一轮失败记录，属既有缺陷（源 0 manifest），建议后续单独修 sync.sh 判定或停用源 0。
3. **cron 转义坑**：首次用远程 printf 写 cron，`2>&1` 被 shell 转义成 `2>\&1`；改为本地生成文件上传安装。
4. **setsid 启动不存活**：首版保活 cron 用 `setsid`，进程被回收；改为与 `stockdb-ctl` 一致的 `nohup` 模式后稳定。

## 五、边界

- 未改官方二进制、镜像、数据目录、sync.sh、engine-ctl-server.py、token、容器编排。
- 自动检测仅日k、仅关注清单 3 只、每轮最多 1 单、失败即停；分钟k/资金流只能页面手工提交。
- 口令仅用于本次 plink 与 sudo stdin，未落盘/未回显/未入 Git。
- 看板 `sync.html` 与 `default.conf` 已在 agent-docs 归档并更新主提示词（★v8，24 文件）。

## 六、回滚

```bash
sudo cp -p /volume1/docker/stockdb/web/sync.html.bak.20261130-repair /volume1/docker/stockdb/web/sync.html
sudo cp -p /volume1/docker/stockdb/webconf/default.conf.bak.20261130-repair /volume1/docker/stockdb/webconf/default.conf
sudo docker exec stockdb-web nginx -s reload
sudo pkill -f repair-server.py
sudo rm -f /etc/cron.d/stockdb-repair /etc/cron.d/stockdb-repair-detect
```

## 七、后续建议

1. 16:45 首次真实检测需观察 `logs/repair-detect.log`；若当天 16:30 同步 `result=FAIL`，检测会静默跳过（设计如此）。
2. 关注清单扩项需人工评估，避免变成变相批量。
3. `sync.sh` 对 `bad manifest JSON` 判 FAIL 的问题建议单独派工（源 0 长期异常）。
4. 官方 `/pending` 待人工队列可考虑在看板只读展示（本次未做）。
