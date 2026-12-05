# 日常使用

## 手动触发采集

充值后想立刻看最新余额：

```powershell
scripts\trigger_action.bat
```

token 从仓库根目录 `.token` 读，或者设环境变量 `NJU_POWER_TOKEN`。也可以直接去 Actions 页点 Run workflow。

## 本地面板

零依赖，只用标准库：

```powershell
uv run --no-project python src\web_panel.py          # http://127.0.0.1:8000
uv run --no-project python src\web_panel.py 9000     # 换端口
```

## 补历史数据

往根目录的 `data/electricity_data.csv` 追加一行 `时间,数值,度`：

```
2026-08-28T21:00:00,1512.1,度
```

然后重跑生成：

```powershell
uv run --no-project python src\stats.py
```

push 之后线上同步。

`docs/data/` 下的 CSV 和 `stats.json` 是 `stats.py` 的生成物，下次运行会覆盖。手改那份没用。

## 阈值

`config_workflow.json` 里三档，单位是度：

```json
"alert_threshold_warn": 15,
"alert_threshold_high": 10,
"alert_threshold_critical": 5
```

邮件按这三档判断。网页「设置房间」里改的阈值只存浏览器，覆盖页面的默认值，不影响邮件。`alert_threshold_warn` 会经 `stats.py` 同步成页面默认阈值。

## 房间名

网页里填的校区、楼栋、房间号只存在当前浏览器的 localStorage，只用于显示。数据始终来自 Secrets 凭据对应的那个 epay 账号绑定的宿舍。

换浏览器或换 URL（`127.0.0.1` 和 `localhost` 算两个）都要重设一次。
