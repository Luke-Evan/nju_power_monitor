# 邮件预警

余额低于阈值时发提醒邮件，正文内嵌近 20 次电量曲线图。

## 工作方式

每次采集后，云端读 `config_workflow.json` 的三档阈值和当前余额比较，触发后经 SMTP 发信，图片是 `recent_20_changes.png`。

页面上改的阈值不影响邮件。

## 配置

仓库 Settings → Secrets and variables → Actions，加六项：

| Secret | 说明 | 示例 |
|---|---|---|
| `EMAIL_SMTP_HOST` | SMTP 服务器 | `smtp.qq.com` |
| `EMAIL_SMTP_PORT` | 端口 | `465` |
| `EMAIL_SMTP_USER` | 发件邮箱 | `xxx@qq.com` |
| `EMAIL_SMTP_PASSWORD` | SMTP 授权码，不是邮箱登录密码 | 16 位字符串 |
| `EMAIL_FROM` | 发件人地址，通常同 USER | `xxx@qq.com` |
| `EMAIL_TO` | 收件人，多个用英文逗号分隔 | `a@qq.com,b@163.com` |

发给自己最省事，三个地址填同一个。QQ 和 163 要求 FROM 与 USER 一致。

授权码位置：

- QQ 邮箱：设置 → 账户 → IMAP/SMTP 服务 → 开启 → 短信验证
- 163 邮箱：设置 → POP3/SMTP → 开启并设置客户端授权密码
- Gmail：开两步验证后生成应用专用密码

## 开关

`config_workflow.json` 里设 `"enable_email_alert": false` 就不发。

## 收不到

- 只有文字没图：首日还没生成 `recent_20_changes.png`，次日恢复
- SMTP 连不上：465 走 SSL，确认用的是授权码
- 完全没收到：确认开关为 true、余额确实低于阈值、翻一下垃圾箱
