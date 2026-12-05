# ⚡ nju_power_monitor · 南大宿舍电费监控

监控南京大学宿舍电费余额的自动化工具：每天定时采集一次，静态网站可视化，余额不足自动提醒。
单房间、零服务器、全托管在 GitHub。

> 📱💻 **部署完成后，手机或电脑浏览器打开 Pages 网址即可立刻查看**——余额、趋势、预警一目了然，
> 不用装任何软件、不用开电脑跑服务，收藏链接随时看。

## 功能

**触发（执行都在云端 Actions）**

- ⏰ **定时触发**：cron 每日 21:00（北京）自动运行，无需干预
- 🔌 **手动触发**：`scripts\trigger_action.bat` 或 Actions 页 Run workflow，充值后想立刻看就用它

**采集**

- 🤖 **自动采集**：Selenium 登录 epay 查询余额（ddddocr 验证码 + AI 滑块识别）
- 💾 **数据回传**：`electricity_data.csv` + `stats.json`（指标/日级序列）随每次运行提交回仓库

**查看**

- 🌐 **GitHub Pages**：`docs/` 为站点根，每次采集后自动更新，手机随时看，不用开电脑
- 🖥️ **本地面板**：`src/web_panel.py` 纯标准库静态服务器，零依赖启动

**面板功能**

- 📊 **数据可视化**：余额徽章、统计四卡（日均/本周/预计可用/最低）、7/30/全部趋势图、充值建议
- ⚠️ **电量预警**：页面徽章/预警卡按阈值变色脉冲
- ⚙️ **阈值说明**：网页「设置房间」里改的阈值只影响当前浏览器前端展示、覆盖默认值
  - `config_workflow.json` 的三档阈值会经 stats.py 同步将 **warn** 作为网页的默认预警阈值
  - 邮件告警始终用 config 的三档，不受网页设置影响
  （邮件配置见 [EMAIL_ALERT.md](manual/email-alert.md)）
- 💡 **耗电类比**：把"度"换算成烧水/手机充电/空调等直观描述，按日轮换不重样
- 🏠 **房间名仅用于展示**：「设置房间」里填的房间号/校区/楼栋只存在当前浏览器（localStorage），
  仅用于页面显示，**不参与数据查询**
   - 数据始终来自 Secrets 凭据对应 epay 账号所绑定的宿舍（即你在 epay 里自己设置的那间）
   - 换浏览器、或换URL（ `127.0.0.1` 与 `localhost` 算两个URL），都需各设置一次

## 快速开始

Fork 本仓库，配好 Secrets（`NJU_USERNAME`、`NJU_PASSWORD`、`GIT_UPDATE_TOKEN`、`OVPN_CONFIG_B64`），启用 Pages，手动跑一次 Actions 验证即可。

完整步骤见 [manual/quickstart.md](manual/quickstart.md)。

## 文档

| 文档 | 内容 |
|---|---|
| [quickstart](manual/quickstart.md) | 从 Fork 到 Pages 上线 |
| [vpn-and-auth](manual/vpn-and-auth.md) | 校园 OpenVPN 配置、认证策略变更记录 |
| [daily-use](manual/daily-use.md) | 手动触发、补数据、改阈值、本地面板 |
| [email-alert](manual/email-alert.md) | SMTP 配置与阈值联动 |
| [troubleshooting](manual/troubleshooting.md) | 登录失败、滑块不过、VPN 起不来 |
| [architecture](manual/architecture.md) | 数据流、目录说明 |

## 隐私与安全

- 仓库**不含任何凭据**：学号密码只存在于 Secrets；`config_workflow.json` 凭据字段空白；
- 入库数据仅电量余额，不含个人信息；`logs/`、调试图 均被 .gitignore 挡在库外。

## 许可与致谢

本项目采用 [MIT 许可证](LICENSE) 开源。

在开发过程中，本项目借鉴与使用了以下优秀的开源项目：

* **界面设计**：借鉴自 [nju-power-watch](https://github.com/Chen-Rong-Zi/nju-power-watch)（遵循 MIT 协议）。
* **数据采集**：继承自 [nju_electric_monitor](https://github.com/Nanxzi/nju_electric_monitor)（遵循 MIT 协议）。

感谢原作者们的无私分享与贡献！

## 免责声明

非官方项目，仅供个人学习研究；请遵守南京大学相关规定，凭据仅用于查询本人宿舍，勿高频请求。
