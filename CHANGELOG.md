# Changelog

所有 skill 的迭代记录都在这里。**新增一个 skill** 时往 `Unreleased` 段加；
**改进已有 skill** 时在它的版本号上递增一档并写下变更。

格式遵循 [Keep a Changelog](https://keepachangelog.com/) 1.1。

---

## [Unreleased]

### 即将到来
- （待加）

---

## 2026-06-08

### Added · `skills/productivity/static-site-deploy/` · v1.0.0

**首个进入本仓库的 skill**。从「智能体的进化」网站部署实战中提取。

**问题**：用户想给一个 HTML/CSS/JS 静态站拿到公网 HTTPS URL，但
- 不想注册任何账号
- 校园网防火墙把 SSH 隧道全 RST 掉
- 没装 `gh` CLI、没 git 认证
- 没 Cloudflare / Netlify / Vercel token

**方案**（已在 https://skill-verification-test.surge.sh 实测通过）：
1. mail.tm 公开 API 注册临时邮箱
2. Surge.sh `/token` 端点（HTTP Basic Auth，**不是** JSON body）注册账户
3. 写 `~/.netrc`（**不是** `_netrc`，Windows 上 surge 用的是带点的）
4. `surge . <domain>` 一键发布

**关键坑**（详见 skill 文档）：
- 写错 netrc 文件名 → `surge whoami` 永远说 "Not Authenticated"
- 错用 JSON body 调 `/token` → 永远 HTTP 500
- 用 `example.com` 邮箱 → Surge 拒收
- `1secmail.com` / `guerrillamail.com` 在受限网络下 403 / TLS 断

**被 curator 升级后**：Hermes Agent 的 skill 维护后台自动把 4 个备选 backend
（Surge / Netlify Drop / GitHub Pages / SSH 隧道）整理进 skill 文档，并配上
环境决策树。
