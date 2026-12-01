project: global
author: copilot@zhn-tbxg2iah-win~zhn-x-w
date: 2026-12-01
status: drive-publish-blocked

# 规范 v3.0.3 与 Drive 发布

- 人类已批准 S10、最小映射路由、四阶段闭环、紧凑状态头及登记文件清理。L1 注入正文及 R1-R5 原文未改。
- `rules.md` 11,073/12,000 字符；`env/agents.md` 5,458 -> 1,320 字符（减少 75.8%）。旧账号/设备原文完整归档；工具日志保留。
- L1-L7 全 PASS。终端同步按 `env/git-sync.sh` 双推；完成与否以 Git 远端核实为准，不等于 Drive 成功。
- **Drive 阻塞**：无 Google Drive 挂载、客户端或连接器；浏览器入口转 Google 登录页。未写云端文件，也未生成虚假的 ready 状态头。`zhn-g-c` 仍未启用。
- **原文限制**：《Gemini 4 Neon: Context Engineering》未提供可核对来源，本次依据人类列明的要求修订，不宣称逐条对照原文。
- **下一步**：人类提供已授权的 Drive 独立访问方式并指定接力会话、确认允许出仓文件。按 `S10.5` 拉取 Gitee 最新基线、审核内容、校验祖先关系后单向回写；最后发布 `S10.2` 状态头并从云端核验可见性，再完成 Gemini 启用验收。
- **禁止**：不复制本机登录态/凭据，不用有删除语义的镜像，不修改他人工作区；15s 观察不代替跨设备排他授权。
