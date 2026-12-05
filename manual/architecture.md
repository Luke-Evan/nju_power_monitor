# 架构

```
触发：cron 每日 21:00（北京）  /  Actions 页 Run workflow
              ↓
      GitHub Actions (ubuntu-latest)
              ↓
    Connect campus OpenVPN  → 校园出口
              ↓
    Selenium 登录 epay → 读余额
              ↓
    data/electricity_data.csv（唯一入库数据）
              ↓
    src/stats.py → docs/data/stats.json + CSV 副本
              ↓
    Disconnect VPN → 提交 data/ 和 docs/ 回仓库
              ↓
    GitHub Pages 自动更新    /    src/web_panel.py 本地看
```

触发和采集都在 runner 上，用仓库 Secrets，本地不需要凭据。

## 目录

```
.github/workflows/auto_monitor_schedule.yml   调度、VPN、采集、提交
src/nju_electric_monitor_workflow.py          主流程：登录、滑块、提取、邮件
src/run_workflow_wrapper.py                   入口包装，写 logs/ 便于排查
src/stats.py                                  由 CSV 生成 stats.json
src/web_panel.py                              本地静态服务器
src/pil_compatibility_patch.py                PIL 兼容补丁
data/electricity_data.csv                     唯一入库数据
docs/                                         Pages 站点根，docs/data 为生成物
manual/                                       本文档
scripts/trigger_action.bat                    本地触发云端
scripts/test_analogies.mjs                    耗电类比回归测试
config_workflow.json                          阈值、超时、重试（不含凭据）
```

## 数据流

根目录 CSV 是唯一手写的输入，其余都是派生。`stats.py` 按「每日最后一条」取代表点，消耗量是相邻代表点之差，输出 `docs/data/stats.json` 和 CSV 副本给前端读。

`logs/` 只进 artifact 不入库，每次运行的日志互相独立。
