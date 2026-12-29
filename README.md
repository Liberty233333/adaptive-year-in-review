# adaptive-year-in-review

年底各种 App 的年终总结全弹出来了，基本都在客客气气夸人，看多了实在没劲。

今年陪我熬夜最多的是 AI。我干脆写了个小工具去翻这一年的聊天记录：凌晨 01:56 还在催代码，172 条消息只回了俩字「继续」，连打 20 个问号才出现 1 个感叹号。它不写鸡汤，会根据聊天习惯挑一只像你的动物，排成一套 3:4 的年度海报。

统计脚本只在你自己电脑上跑，聊天记录不会传出去。每个人跑出来的动物、配色和页数都不一样，免费放出来给大家玩。

![示例预览](references/ai-2026/preview.jpg)

## 1. 电脑端（Claude Code / Codex / Cursor / Antigravity）

直接把仓库发给你的 Agent：

> 帮我安装 `https://github.com/Liberty233333/adaptive-year-in-review`，用我本地的对话记录做一套年度总结海报。

或命令行安装：

```bash
npx skills add Liberty233333/adaptive-year-in-review
```

## 2. 手机 / 网页端（ChatGPT / 豆包 / DeepSeek / Kimi）

不用装代码，直接复制这段话发给平时常聊的 AI：

```text
请翻一下你对我今年聊天的记忆，帮我画一张 3:4 竖版杂志感《2026 AI对话年报》封面海报：按我的真实性格挑一只最像我的动物当主角，画它正在和电脑或手机互动的一个具体日常瞬间，配一句短吐槽和 2 个我今年最真实的聊天习惯。只用你真正记得的内容，不写鸡汤，记不清的别编数字。
```

## License

代码和 Skill 文档按 [MIT License](LICENSE) 开源，随便用、随便改，保留署名就行。

`references/ai-2026/` 里的 6 张海报是我自己的聊天记录跑出来的样张，只留着看个版式参考，别直接当成自己的图发出去。

Copyright (c) 2026 [Liberty233333](https://github.com/Liberty233333)
