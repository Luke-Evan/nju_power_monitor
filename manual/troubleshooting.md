# 故障排查

## 登录页没有「账号登录」

日志里是 `element not interactable`，或者三遍「填写登录表单失败」。来源被判成非校园网，服务端只给验证码登录。处理见 [vpn-and-auth](vpn-and-auth.md)。

## Connect campus OpenVPN 失败

先看日志里 `sudo tail -40 /tmp/nju-ovpn.log` 的输出。

- `AUTH_FAILED`：账号密码不对。凭据文件必须是两行纯文本，行尾不能有空格或 CRLF，也不能写成 `username=xxx`
- 一直没出现 `tun0`：多半是 UDP 1194 被拦，或者配置过期（平台生成后 30 分钟内要用）
- 报「仍然拿不到账号密码登录入口」：VPN 连上了但出口不在校园网，检查账号的路由权限

## 滑块验证不过

日志里找 `滑块缺口 box=[...] confidence=...`。太低说明截图被缩放或页面没加载完。程序会重试三轮，都失败就退出，下次定时任务再来。

## Actions 成功但没有新数据

- 看 `Show latest wrapper log` 那步的日志
- `提取剩余电量失败` 通常是没进到电费页，多半还是登录问题
- 确认 `data/electricity_data.csv` 真的多了一行

## 补了数据页面没变

改的是 `docs/data/` 下的文件。那是生成物，下次 `stats.py` 运行会覆盖。要改根目录的 `data/electricity_data.csv`，然后重跑 `stats.py`。

## 定时任务没按点跑

GitHub 的 schedule 本身会延迟，几分钟到几小时都见过。12 月 4 日那次就比计划晚了 8 小时。

只要 workflow 在默认分支上、仓库 60 天内有过活动，就会继续调度。

## 改了统一认证密码

两边都要更新，否则 VPN 和网页登录会一起失效：

```bash
gh secret set NJU_PASSWORD
```
