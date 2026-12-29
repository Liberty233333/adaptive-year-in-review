# adaptive-year-in-review · AI 对话年报 & 个人年度叙事海报 Skill

> **不写一句客套鸡汤，直接翻完你一整年的 AI 聊天记录，扒出连你自己都没留神的真实小毛病，生成专属动物主角的 3:4 杂志感年度报告海报。**  
> `100% 本地统计` · `零后端零隐私上传` · `锁工艺底线不锁死模板（每人动物与配色不同）` · `MIT 开源`

![2026 我和 AI 的这一年 · 6 张定稿示例](references/ai-2026/preview.jpg)

---

## ✨ 这是什么？

各大 App 的年终总结都在客客气气夸你多努力，而真正陪你熬夜最多、见过你最多抓狂瞬间的其实是 AI。  
**`adaptive-year-in-review`** 是一套将「**步骤一：纯本地清洗挖掘全量对话数据**」与「**步骤二：独立策划杂志级 3:4 年度叙事海报**」无缝结合的开源 Agent Skill：

- **扒真数据、滤假噪音**：自带零依赖 Python 本地挖掘脚本 `scripts/mine_ai_2026.py`，自动剔除定时任务与大段粘贴代码墙，只统计你亲手敲下的真实对话——凌晨最晚交稿时刻、全年只甩俩字「继续」的次数、问号与感叹号悬殊比例、「嘴上喊躺平 vs 背地里狂卷」词频反差、最常对 AI 说的「请 vs 不要」、AI 给你打的六份兼职排行。
- **千人千面，不套死模板**：只锁定杂志级排版尺度和手机小图可读性底线，**绝不把所有人都锁成同一只水豚或同一种红白配色**。Agent 会根据你的真实聊天性格为你匹配专属动物主角与纸张色系（例如：睡着了爪子还搭手机上的红白杂志风**水豚**、戴黄贝雷帽挑剔审视细节的森绿陶土风**园丁鸟**、深夜还在对齐像素的暖纸风**小熊猫**）。
- **手机党 & 电脑极客双端通吃**：既支持在 **Claude Code / Codex / Antigravity / Cursor** 中一键挂载跑全量真实记录出整套 4–6 张高清图，也支持在手机端 **ChatGPT / 豆包 / DeepSeek / Kimi** 直接复制一段提示词 30 秒出专属封面。

---

## 📱 玩法一｜手机 / 网页端 30 秒极速体验（零代码，复制即玩）

如果你在手机上玩，直接复制下面这段话，发给你今年聊天最多的 AI（**ChatGPT / 豆包 / DeepSeek / Kimi** 通用）：

```text
请翻一下你对我今年聊天的全部记忆，帮我画一张 3:4 竖版杂志感《2026 AI对话年报》封面海报：
1. 按我的真实聊天性格挑一只最像我的动物当主角（不要固定水豚），画它正在和电脑/手机/工作台互动的一个具体日常瞬间；
2. 画面上方配醒目的杂志报头标题，下方配一句点破我全年反差的手写感短吐槽，以及 2 个我今年最真实的聊天小毛病或高频习惯；
3. 视觉保持高级纸质杂志印刷感与留白，手机小图一眼能看清，只用你真正记得的细节，一句鸡汤都别写，记不清的别编假数字。
```

---

## 💻 玩法二｜电脑端一键跑全量真实数据 + 整套 4–6 张杂志年报

支持自动扫描本机 **Claude Code** (`~/.claude`)、**Codex** (`~/.codex`)、**Antigravity** (`~/.gemini/antigravity/brain`)，以及你下载到 `~/Downloads` 里的 **ChatGPT / Claude 官方数据导出包**（`.zip` 或 `conversations.json`）。

### 方式 1：一句话丢给你的 Agent（最省事）
直接把下面这句话发给你的 **Claude Code / Codex / Antigravity / Cursor**：

> **“帮我安装 `https://github.com/Liberty233333/adaptive-year-in-review` 里的 `adaptive-year-in-review` Skill，然后直接扫描我的本地对话记录，帮我做一套 2026 年度叙事海报。”**

### 方式 2：命令行一行安装 Skill
```bash
npx skills add Liberty233333/adaptive-year-in-review
```

或者手动克隆并软链到本地技能目录：
```bash
git clone https://github.com/Liberty233333/adaptive-year-in-review.git
cd adaptive-year-in-review

mkdir -p ~/.agents/skills ~/.codex/skills
ln -s "$(pwd)" ~/.agents/skills/adaptive-year-in-review
ln -s "$(pwd)" ~/.codex/skills/adaptive-year-in-review
```

装好后直接对 Agent 说：
> **“用 `adaptive-year-in-review` 帮我生成今年的 AI 对话年报海报。”**  
> *(Agent 会自动先在本地跑完步骤一的数据统计，核对无误后自动衔接步骤二策划并渲染整套高清海报。)*

---

## 🔍 进阶｜单独运行本地数据挖掘脚本（兼容网页端导包）

如果你想先看看自己一整年的纯数据 JSON 证据包，或者想把统计出的精准数字喂给网页端生图工具：

```bash
git clone https://github.com/Liberty233333/adaptive-year-in-review.git
cd adaptive-year-in-review

# 零参数一键扫描本机 AI 记录 + ~/Downloads 中的导出包
python3 scripts/mine_ai_2026.py > my_year_data.json

# 也可以手动指定某个 ChatGPT/Claude 官方导出包或指定年份：
python3 scripts/mine_ai_2026.py ~/Downloads/chatgpt-export.zip --year 2026 > my_year_data.json
```

拿到 `my_year_data.json` 后，如果你在网页端 AI 生图，可以把 JSON 摘要连同以下提示词一起发给它：

```text
请严格基于以上我真实的年度对话统计 JSON，帮我创作一套「我和 AI 的这一年」3:4 竖版杂志感年度叙事海报（共 4–6 张，先出 01 封面，一次一张）：
1. 全套覆盖至少三个不同月份或不同工作/生活切面，所有数字与原话严格取自上述 JSON，绝不编造；
2. 封面按我的真实聊天性格发明一只专属动物主角与匹配配色，画它与手机/电脑同框的具体反差瞬间，配一句短吐槽和 2 组全年核心数字；
3. 内页保持 40%+ 克制留白，让大数字、标点和原话站在视觉中心，手机缩略图清晰可读，中文零错字。
```

---

## 🎨 设计方法论：锁工艺底线 · 不锁死模板

| 必须锁死的工艺底线（防止做丑） | 每次重新发明的创意变量（防止千篇一律） |
| :--- | :--- |
| **高完成度媒介**：自然光写实摄影或高级编辑出版物插画，拒绝廉价塑料感与扁平剪贴画 | **专属动物主角**：随真实聊天性格重新匹配（水豚 / 园丁鸟 / 小熊猫 / 边牧 / 猫头鹰等） |
| **三层字体秩序**：高冲击杂志报头 + 清晰宋/黑正文 + 点睛手写批注 | **专属纸张与强调色**：拒绝全员照抄红白！按气质定制森林绿+陶土橘、暖米纸+朱砂红、深海军蓝+芥末黄等 |
| **克制留白、数据即视觉**：内页 40%+ 留白，拒绝繁琐大色块卡片堆砌 | **自适应页数（4–7 页）**：随真实有效发现数量决定拆页或合并，绝不注水硬凑 |
| **手机 360px 缩略图验收**：对照 [`references/scale.md`](references/scale.md) 严控字号与断行 | **专属内页视觉符号**：按数据关系独立设计时钟刻度、标点矩阵、等长横条或原话大字报 |

---

## 📂 仓库结构

```text
adaptive-year-in-review/
├── SKILL.md                  # 核心策划、分镜、艺术方向与验收规范（锁方法、不锁模板）
├── agents/
│   └── openai.yaml           # Agent 技能入口元数据
├── scripts/
│   └── mine_ai_2026.py       # 纯本地零依赖对话清洗与统计脚本（自动过滤定时任务与代码噪音）
├── references/
│   ├── scale.md              # 手机阅读距离与 3:4 画布字号尺度表
│   ├── case.md               # 6 张定稿案例的叙事与拆页设计解析
│   └── ai-2026/              # 2026 真实案例全套 6 张成图与总览拼图
└── LICENSE                   # MIT 开源协议
```

---

## 🔒 隐私说明

- `scripts/mine_ai_2026.py` 仅使用 Python 标准库在**你的本机离线运行**，无任何网络请求、无遥测、不连接任何外部服务器。
- 导出的统计摘要仅输出到你本地终端或指定文件中，由你自行决定是否交给本地/云端模型绘制海报。

## 📄 License

[MIT License](LICENSE) © 2026 [Liberty233333](https://github.com/Liberty233333)
