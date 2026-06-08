# 贡献指南

> 如何往 `favio_skills` 里**新增**或**改进**一个 skill。

## 准入门槛（重要）

不是所有"看起来不错"的流程都适合进这个仓库。**满足全部以下条件**才考虑：

1. ✅ **在真实项目里用过** —— 至少有 1 个 deploy / 实验 / 实战场景作为来源
2. ✅ **跑通过至少一次** —— 文档里的命令可以无修改在你机器上跑
3. ✅ **有可验证的产物** —— 一个部署好的 URL、一段输出截图、或一个 commit hash
4. ✅ **坑被记录下来** —— 至少 1 个具体踩坑经历 + 修复方案

> ❌ 拒绝：纯理论、搬运自第三方仓库、未经实测的流程、通用模板。

## 新增一个 skill

### 步骤 1：和 Hermes 一起协作

直接在新会话里说：

> "我们一起做 X 流程，我想把它做成 skill"

Hermes 会按 [Agent Skills](https://agentskills.io) 规范，**实地执行**这个流程
至少一次，踩过的坑都记下来。

### 步骤 2：固化文档

新增目录：

```
skills/<category>/<skill-name>/
├── SKILL.md              ← 必填
├── scripts/              ← 可选：可重用的脚本
├── references/           ← 可选：深度补充
└── assets/               ← 可选：图片
```

`SKILL.md` 必填字段（frontmatter）：

```yaml
---
name: <lowercase-hyphenated>          # ≤ 64 字符
description: Use when <触发场景>...    # ≤ 1024 字符，必须 "Use when ..." 开头
version: 1.0.0
author: <你的名字>
license: MIT
metadata:
  hermes:
    tags: [<关键词>]
    related: [<相关 skill>]
---
```

正文建议结构（参考 `static-site-deploy`）：

1. **Overview** — 这个 skill 解决什么问题、为什么存在
2. **When to Use** — 触发条件
3. **Do NOT Use** — 反向触发条件
4. **Preconditions** — 跑这个 skill 之前需要什么
5. **The Recipe** — 完整可执行步骤（**命令必须能直接复制粘贴**）
6. **Common Pitfalls** — 至少 3 个具体坑 + 修复
7. **Verification Checklist** — 跑完后怎么确认成功
8. **One-Shot Recipes** — 常见变体
9. **Provenance** — 这个 skill 从哪个项目来、什么时候跑通过的

### 步骤 3：在本仓库登记

1. **复制 skill 目录**到 `skills/<category>/<skill-name>/`
2. **更新 `README.md` 表格** —— 加一行
3. **更新 `CHANGELOG.md`** —— 在 `Unreleased` 段加 `Added · ... · v1.0.0`
4. **本机 git 提交**（详见 `git` 章节）

### 步骤 4：push 到 GitHub

在 `favio_skills/` 根目录：

```bash
git add skills/<category>/<skill-name>/
git add README.md CHANGELOG.md
git commit -m "Add skills/<category>/<skill-name>"

git push origin main
```

## 改进一个已有 skill

- **小幅修正**（typo、新坑、说明更清楚）→ `patch` 现有 SKILL.md，CHANGELOG 加 `Fixed`
- **小幅扩展**（新增 backend、新增 one-shot 变体）→ `patch`，CHANGELOG 加 `Changed`，version `1.0.0` → `1.1.0`
- **重大重写**（结构、定位、API 都变了）→ `write_file` 覆盖，CHANGELOG 加 `Changed`，version `1.x.y` → `2.0.0`

## 命名约定

- **目录名** = **skill name** = frontmatter 里的 `name` 字段，三者必须完全一致
- 全小写、连字符分隔（`static-site-deploy`，不是 `StaticSiteDeploy`）
- 不超过 64 字符
- 不带版本号（版本在 frontmatter 里）

## 提交前自检清单

- [ ] `SKILL.md` 顶部 frontmatter 完整（`name` / `description` / `version` / `author` / `license` / `metadata`）
- [ ] `description` 以 `Use when ...` 开头、≤ 1024 字符
- [ ] 命令能直接 `复制粘贴` 跑（不是"先做 X 再做 Y"这种伪代码）
- [ ] 至少 3 个 `Common Pitfalls`
- [ ] 有 `Verification Checklist` 段
- [ ] `README.md` 表格更新
- [ ] `CHANGELOG.md` 加了一行

---

**这个仓库永远只反映我真正做过的事情。少即是真。**
