# 部署

从 Fork 到 Pages 出页面，大约十分钟。

## 1. Fork 并克隆

GitHub 右上角 Fork 到自己账号，然后：

```powershell
git clone https://github.com/your-username/nju_power_monitor.git
cd nju_power_monitor
```

不想带着我的历史数据，可以清空 `data/electricity_data.csv`（保留表头 `time,num,unit`）和 `docs/data/` 下的生成物，push 后从下次采集开始重新积累。

## 2. 建 GIT_UPDATE_TOKEN

workflow 要把数据推回仓库，需要写权限的 token。

头像 → Settings → Developer settings → Personal access tokens → Fine-grained tokens → Generate new token。

- 有效期建议不设过期
- Repository access 选 Only select repositories，挑自己的 fork
- 权限：Actions 读写、Contents 读写、Metadata 只读、Pages 只读、Workflows 读写

生成后立刻复制。可以存到仓库根目录的 `.token`（已 gitignore），供 `scripts/trigger_action.bat` 读取。

## 3. 配 Secrets

Settings → Secrets and variables → Actions：

| Secret | 用途 | 必需 |
|---|---|---|
| `NJU_USERNAME` | 统一认证学号 | 是 |
| `NJU_PASSWORD` | 统一认证密码 | 是 |
| `GIT_UPDATE_TOKEN` | 上一步的 token | 是 |
| `OVPN_CONFIG_B64` | 校园 VPN 配置 | 2026-12 起必需，见 [vpn-and-auth](vpn-and-auth.md) |

邮件相关的六项可选，见 [email-alert](email-alert.md)。

## 4. 启用 Pages

Settings → Pages → Deploy from a branch → `main` / `/docs` → Save。一分钟左右可以访问 `https://<用户名>.github.io/<仓库名>/`。

## 5. 跑一次验证

Actions 页选 Auto Monitor Schedule → Run workflow。成功后 `data/electricity_data.csv` 会多一行，Pages 页面同步更新。

失败看 [troubleshooting](troubleshooting.md)。
