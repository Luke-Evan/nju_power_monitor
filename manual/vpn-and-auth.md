# 统一认证策略变更与校园 OpenVPN

2026 年 12 月 4 日起，Actions 上的采集连续失败。这里记录原因和现在的做法。

## 现象

`Run Auto Monitor` 步骤退出码 1，日志里三遍同样的错：

```
用户名填写完成
ERROR - 填写登录表单时出错: Message: element not interactable
```

## 原因

`epay.nju.edu.cn` 会重定向到 `authserver.nju.edu.cn`。学校改了登录页，按请求来源决定给哪些登录方式。

| 请求来源 | `is_userNameLogin` | 可选登录方式 |
|---|---|---|
| GitHub runner（境外） | `"false"` | 只有验证码登录（短信） |
| 国内 IP（含家庭宽带） | `"true"` | 账号登录 + 验证码登录 |

值为 `false` 时页面不渲染「账号登录」分栏，`#password` 只剩隐藏模板里那一份，`send_keys` 就报 `element not interactable`。

同一时期还修了两个问题：

- 页面上 `#username`、`#password`、`#login_submit` 各有多份（隐藏模板加渲染副本），代码改成只取可见的那个；
- 登录成功判定原来拿整个 URL 找 `epay` 和 `electric`，可登录页的 `?service=` 参数里就带着这两个词，登录失败也被当成成功。改成解析 host。

## 为什么以前能跑

12 月 3 日及之前，登录只需要账号密码加一次滑块验证，没有短信环节。策略是最近才收紧的。

## 当前做法

采集前连学校 OpenVPN，让 authserver 看到校园出口。

学校这套是标准 OpenVPN：`openvpn.nju.edu.cn:1194/udp`，tls-crypt，TLS 1.3 起。认证为证书加 LDAP 账号密码，通过 `auth-user-pass` 读两行凭据文件，**没有短信环节**，所以能绕开这个问题。

VPN 推送的路由包含 `219.219.112.0/20`，覆盖 authserver 和 epay 所在的 `219.219.115.211`。连上之后 `is_userNameLogin` 由 `false` 变为 `true`，可以正常用密码登录。

用的分流模式，配置文件保持原样，没有加重定向网关。这样 pip 安装和 `git push` 仍走 runner 自己的出口。

## 配置

第一步，浏览器打开 <https://ovpn.nju.edu.cn> 登录，新建客户端（建议命名 `gh-actions`），下载导出的 `.ovpn`。文件里已含证书和私钥，不需要另外申请。

第二步，转 base64 存进 secret：

```bash
base64 -w0 gh-actions.ovpn > ovpn_b64.txt
gh secret set OVPN_CONFIG_B64 < ovpn_b64.txt
```

PowerShell：

```powershell
[Convert]::ToBase64String([IO.File]::ReadAllBytes("gh-actions.ovpn")) |
  Set-Content -NoNewline ovpn_b64.txt
gh secret set OVPN_CONFIG_B64 < ovpn_b64.txt
```

第三步，VPN 的账号密码直接用 `NJU_USERNAME` 和 `NJU_PASSWORD`，和网页登录同一套。

workflow 里对应 `Connect campus OpenVPN` 和 `Disconnect campus OpenVPN` 两步。后者带 `if: always()`，监控一结束就断开，免得影响后面的 `git push`。

## 验证

连上后抓一次登录页，看这个值：

```bash
curl -sSL "https://epay.nju.edu.cn/epay/h5/nju/electric/index" | grep -oE 'is_userNameLogin = "[a-z]+"'
```

拿到 `"true"` 就能用密码登录。workflow 的 Connect 步骤里有同样的检查，取到 `false` 会直接失败退出，不会继续往下跑。

## 限制

- 每个账号最多 3 个客户端
- 每个 `.ovpn` 同时只能一台终端在线。别拿 CI 那份在自己电脑上用，会把当次采集的连接挤掉；自己另建一个
- 平台上生成的配置 30 分钟内不下载会过期

## 再出问题时

Connect 步骤报「仍然拿不到账号密码登录入口」，说明策略又变了。去 Actions 日志里找 `authserver: is_userNameLogin = ...` 那行，和上面的表对照。

填写登录表单失败时，程序会把页面 DOM 和关键状态写到 `logs/login_diag_*.json`，随 artifact 上传。可以直接看服务端渲染了什么，不用猜。
