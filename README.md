# favio_skills

> 我和 Hermes Agent 一起做出来的 skills 集合

这是一个**只装我个人 skills** 的仓库——每一个 skill 都是我和 Hermes 在真实项目里
**反复用过、跑通过**之后固化的流程。不接收第三方移植、不接收通用模板。

## 设计原则

1. **每一个 skill 都有出处** —— 不是"我看过这个流程不错"，而是"我做过这个项目，
   这步是当时踩的坑，下一次别再踩"。
2. **零人工输入优先** —— 凡是能让用户少敲一行字、少点一次确认的地方，都优先
   自动化。
3. **可复现** —— 文档里的命令必须在你机器上能跑通；不能跑的，记在"已知限制"里。
4. **失败优先记录** —— 比成功更重要的是"为什么失败、怎么救回来"。
5. **博物馆级精致** —— 既然要做，就做值得保留的东西（见 `static-site-deploy`）。

## 仓库结构

按 Hermes Agent 的 in-repo skill 约定布局：

```
favio_skills/
├── README.md                 ← 本文件
├── CHANGELOG.md              ← 每个 skill 的迭代记录
├── CONTRIBUTING.md           ← 如何新增 / 改进 skill
├── LICENSE                   ← MIT
├── .gitignore
└── skills/
    └── <category>/
        └── <skill-name>/
            ├── SKILL.md      ← 必填（frontmatter + 流程 + 坑 + 校验）
            ├── scripts/      ← 可选（可执行脚本）
            ├── references/   ← 可选（深度补充文档）
            ├── templates/    ← 可选（模板）
            └── assets/       ← 可选（图标、示意图）
```

## 现有 skills

| Skill | 类别 | 摘要 | 出处 |
|-------|------|------|------|
| [`static-site-deploy`](./skills/productivity/static-site-deploy/) | productivity | 把静态站全自动部署到 `*.surge.sh` 公网 URL，零登录、零注册、零手工输入 | 2026-06 · "智能体的进化"网站部署 |

## 如何使用

### 给 Hermes Agent 用户

把这个仓库 clone 到 `~/.hermes/skills/` 之外的位置（**不要直接覆盖系统 skill 目录**），然后用 `skill_view(name=..., file_path=...)` 的绝对路径调用，或在 `~/.hermes/skills/` 下做软链接。

```bash
# 1. clone
git clone https://github.com/<your-name>/favio_skills.git

# 2. （可选）软链接到 Hermes skill 目录
ln -s "$(pwd)/favio_skills/skills/productivity/static-site-deploy" \
      ~/.hermes/skills/productivity/static-site-deploy
```

### 给其他 agent（Claude Code / Codex / OpenCode）

每个 `SKILL.md` 都遵循 [Agent Skills](https://agentskills.io) 规范，**不带任何 Hermes 特有语法**——可以直接读 frontmatter 的 `description` 触发。

## 如何新增 skill

详见 [`CONTRIBUTING.md`](./CONTRIBUTING.md)。

## 许可证

[MIT](./LICENSE) — 自由使用、修改、再发布，只需保留版权声明。
