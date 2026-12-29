# adaptive-year-in-review

基于 AI 对话记录生成 3:4 个人年度总结海报的开源 Skill。本地统计真实聊天数据，按每个人的记录独立设计封面角色、配色与内页结构。

![示例预览](references/ai-2026/preview.jpg)

## 用法一：在 Agent 中使用（Claude Code / Codex / Antigravity / Cursor）

直接发给你的 Agent：

> 帮我安装 `https://github.com/Liberty233333/adaptive-year-in-review` 里的 `adaptive-year-in-review` Skill，扫描我的本地对话记录，生成一套年度总结海报。

或通过命令行安装：

```bash
npx skills add Liberty233333/adaptive-year-in-review
```

手动克隆安装：

```bash
git clone https://github.com/Liberty233333/adaptive-year-in-review.git
cd adaptive-year-in-review
mkdir -p ~/.agents/skills ~/.codex/skills
ln -s "$(pwd)" ~/.agents/skills/adaptive-year-in-review
ln -s "$(pwd)" ~/.codex/skills/adaptive-year-in-review
```

安装后会自动在本地统计 `~/.claude`、`~/.codex`、`~/.gemini/antigravity/brain` 及 `~/Downloads` 中的对话导出包（`.zip` / `conversations.json`），再按统计结果生成 4–6 张海报。

## 用法二：手机或网页端直接使用（ChatGPT / 豆包 / DeepSeek / Kimi）

无需安装代码，直接复制以下提示词发给平时常用的 AI：

```text
请翻一下你对我今年聊天的记忆，帮我画一张 3:4 竖版杂志感《2026 AI对话年报》封面海报：按我的真实性格挑一只最像我的动物当主角，画它正在和电脑或手机互动的一个具体日常瞬间，配一句短吐槽和 2 个我今年最真实的聊天习惯。只用你真正记得的内容，不写鸡汤，记不清的别编数字。
```

## 单独运行本地统计脚本（可选）

只导出本地统计 JSON（仅使用 Python 标准库离线运行，不上传任何数据）：

```bash
python3 scripts/mine_ai_2026.py > my_year_data.json

# 指定导出包或年份
python3 scripts/mine_ai_2026.py ~/Downloads/chatgpt-export.zip --year 2026 > my_year_data.json
```

## 目录结构

```text
adaptive-year-in-review/
├── SKILL.md                  # 策划、分页与视觉规范
├── agents/openai.yaml        # Skill 元数据
├── scripts/mine_ai_2026.py   # 本地对话清洗与统计脚本
├── references/
│   ├── scale.md              # 字号与版面尺度参考
│   ├── case.md               # 示例拆解说明
│   └── ai-2026/              # 6 张示例成图与预览
└── LICENSE                   # MIT
```

## License

[MIT](LICENSE)
