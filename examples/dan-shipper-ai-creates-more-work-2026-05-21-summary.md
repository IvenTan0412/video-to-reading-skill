---
title: "AI Automated Everything. Why Is There More Work?｜AI 把一切自动化了，为什么活反而更多了？"
type: source
source_type: talk-video
source_path: "https://www.youtube.com/watch?v=jBZQ5Ay20HU"
speaker: "Dan Shipper（Every 创始人）"
channel: "Every"
date_published: 2026-05-21
date_ingested: 2026-05-22
duration: "13:03"
language_source: en-US
tags: [ai-agents, automation, expertise, knowledge-work, codex, claude-code, slop, every]
---

# AI Automated Everything. Why Is There More Work?｜AI 把一切自动化了，为什么活反而更多了？

Dan Shipper 用 Every（25 人公司）的真实工作流，拆解一个反直觉判断：**AI 把昨日的专业能力下放给所有人之后，对专家的需求反而上升而不是下降**。原话："Yesterday's competence cheap"（"昨日的专业能力变便宜"）→ 反而催生更多专家工作。

---

## 关键要点

- **反直觉主论点 / The Paradox**：AI 让稀缺的专业能力变成"白菜价"后，理应替代专家——**但实证里它放大了对专家的需求**。原话："It actually increases the demand for experts"（"实际上是放大了对专家的需求"）。
- **跟主流恐慌的差距 / Public vs. practitioner gap**：Dario、Ken Griffin 都在公开表态高技能白领岗位会被 AI 抹掉，但 Every 内部使用经验完全相反。Dan 用"自己实际在用"的视角对冲外部讨论。
- **Agent 的两种工作形态 / Two shapes of agent work**：
  1. **Delegation**：在 Slack `@提及` Bot 让它去做（Every 用 Claudie、Andy、Victor 三个内部 Bot）。
  2. **Agent orchestration**：Codex / Claude Code 这类——每个对话窗口开一个 agent 在你电脑上跑，**变成"知识工作的操作系统"**。原话："Agent orchestration software... becoming the operating system for work"（"Agent 编排软件正在成为工作的操作系统"）。
- **没有 human-in-the-loop 就崩 / "Every agent needs a human"**：Claudie 撑起整条咨询业务，但靠工程师 Nitesh 不断校正它。"Set and forget" 是误解。原话："Every agent requires a human to be good"（"每个 agent 都需要人才能产出好东西"）。
- **生成"slop"的机制 / Mechanism of slop**：
  1. AI 把昨日的能力变便宜 →
  2. 所有人涌进来产出（ops 同事提 PR、市场同事做缩略图）→
  3. 默认产出全是套路感很强的同质化内容 →
  4. **市场对"差异化"的需求上升**——而差异化只有专家能给。
- **Slop 不是某一种具体毛病 / Slop ≠ specific tic**：不是 em-dash 用太多、不是 Claude 爱用紫色，而是"一闻就闻出来不对"——当所有人都能用同一个 default 工具，产出会被人脑识别出"味道一样"。
- **专家的两条新工作线 / Two expert responses**：
  1. 搭"系统和流程"吸纳这些低质量初稿，把它转成可用产出（如 `CLAUDE.md`、repo 规则、社交契约）。
  2. 把"昨日的专业能力"当地板，去做以前自己也做不了的事——Every 内部已经出现"一人撑一整条产品线"。
- **Zeno 悖论比喻 / Zeno's paradox of AI**：人类是乌龟，AI 是 Achilles。AI 每次追近一半，人类的工作就向上抬一个层级。Dan 的判断：AI 真正"追上"人类的那一刻是 AGI（永不关机的、能自定义目标的 agent），而即便那时也"消灭不了人类工作"。
- **给观众的行动建议 / Just ride the models**：别想太多，先用起来。"Just ride the models"（"骑上模型一直跑"）—— 模型变强你的能力就变强，是 super tool。

---

## 章节笔记

> 时间戳来自 YouTube 创作者标注的 9 个 chapter。

### 1. The paradox of AI and work｜AI 与工作的悖论（00:00–01:23）

Dan 用 30 秒抛出主论点：AI 把人类的高技能能力变得对所有人廉价可得，**理论上应该替代专家，实际上反而放大对专家的需求**。然后用两个外部对照印证"public 讨论 vs. 实际经验"的脱节：Anthropic 的 Dario 警告"AI 可能抹掉 50%+ 的初级白领岗位"；Citadel 的 Ken Griffin 说："These are extraordinarily high-skilled jobs being automated by agentic AI"（"被 agentic AI 自动化的是非常高技能的岗位"）。但 Dan 在 Every 内部看到的画面相反——所以这期视频要讲清楚两边的差距。

### 2. How Every uses agents｜Every 怎么用 agent（01:23–03:35）

Every 是 25 人公司，运营 6.5 年，2022 年前就开始覆盖 AI/agent 主题。Dan 三年前写过一篇 **"the allocation economy"**（配置经济）的预测：人未来跟 agent 的协作方式会像"人管理人"——核心技能是 delegation、知道什么时候 micromanage、把任务拆成离散单元分派出去。

约一年前 Dan 被 Claude code 彻底改观（"Claude-pilled"）：同事 Kieran Klaassen 用 Sonnet 3.7 时代的 Claude code 写代码"根本不看代码、整天在 CLI 里跑"。Dan 在 Lenny 播客上公开预测："Claude code is the most underrated tool for knowledge work"（"Claude code 是知识工作里最被低估的工具"）。Every 内部所有人都是早期 adopter，常给模型公司做测试反馈——所以这个公司是"未来工作长什么样"的实验室。

### 3. Two shapes of agent work｜Agent 工作的两种形态（03:35–05:50）

Agent 在 Every 落地两种形态：

**Form 1：Delegation via Slack** —— 在 Slack `@` 一个 Bot 让它干活，跟 @ 一个人没区别。Every 内部跑的 Bot 包括：
- **Claudie**（内部搭，撑起整条咨询业务）
- **Andy**（编辑助手）
- **Victor**（第三方，刚拿了大额融资）

它们在做的事范围大到离谱：从市场调研、给 YouTube 缩略图记录 A/B test、发咨询提案给客户、给客户做 deck 第一稿，"全是这些"。

**Form 2：Agent orchestration software** —— 这一种是讨论里基本被忽略但 Dan 认为**更重要**的形态。Codex / Claude Code 这类工具，每个 chat 窗口 spin off 一个跑在你本地电脑的 agent；agent 通过 GUI 接入你电脑全部资源 + **有浏览器**。Dan 自己几乎所有工作都在 Codex 或 Cowork 里跑：收邮件、写作、写代码、季度末分析 P&L。Dan 给它的定位是："Becoming the operating system for work"（"正在成为工作的操作系统"）。

两种形态都不是"机器单干"，都是 **"true AI-human collaboration"**——人在 loop 里跟 agent 来回。

### 4. Why every agent needs a human｜为什么每个 agent 都需要人（05:50–07:12）

回到 Claudie 那个例子：Claudie 撑起整条咨询业务，但有个叫 Nitesh 的 senior AI 工程师全职在补 Claudie 跑不对的地方。**Dan 强调 Nitesh 不是"傀儡师"在替它干活**——Claudie 真的给业务和 Nitesh 创造了杠杆——但 set up 完就忘是错觉。"The further away it's been from a human helping to correct it, the worse it gets"（"离人越远、纠正越少，它就越烂"）。

Agent orchestration 那一侧也同理：Dan 自己在 Codex 里干"真活"时，**人在 loop 里那一段才是让它真正有用的关键**。

至此 Dan 把悖论的两边都摆出来了——既然 agent 大量参与工作，又必须人不停干预，**为什么会"更多人活"而不是更少**？下面给完整论证。

### 5. Why automation creates more work｜为什么自动化反而催生更多活（07:12–08:33）

三步论证：

**Step 1**：AI 把"昨日的人类能力"变便宜。语言模型训练在数据上——**"data is the visible residue of competence"**（"数据是能力的可见残影"）。所以模型能复刻的，都是已经存在数据的能力。比如以前提一个 PR 是稀有技能，现在任何人开 Claude Code / Codex 都能提。

**Step 2**：能力变便宜 → 采用率爆炸。Every 内部活生生的样本：ops 同事、客服同事在提 PR；市场同事自己做 YouTube 缩略图（让设计师"Whoa"了一下）。**所有人都在产出"以前做不了的事情"**。

**Step 3**：但默认产出"从完全 slop 到 'a decent start, we can work with this'"——光用 default prompt + 懒人路径产生不出有价值的东西，只能生产同质化产品。

### 6. What "slop" really means｜"Slop" 到底是什么（08:33–09:35）

Dan 给出一个挺有解释力的定义：**Slop 不是某种具体的毛病**——不是 em-dash 用太多、不是 sentence structure 套路、不是 Claude 落地页用太多紫色。Slop 是**人脑识别出"味道一样"的那种警觉**——"When everyone has access to this tool with cheap competence... we start to kind of smell a rat"（"当所有人都拿到同一把便宜工具，我们开始闻到不对劲"）。

这种"sameness 警觉"的反向产物是：**对差异的需求上升**（"You actually increase the demand for difference"，"实际上是放大了对差异的需求"）。能给出差异的人是谁？专家。

Dan 顺嘴吐槽很多专家因此抱怨："AI 让我额外多了清理 slop 的活"——但这其实就是新型专家工作的入口。

### 7. What experts do next｜专家在新世界里做什么（09:35–10:52）

专家的两条新工作线：

**Line A：搭"系统与流程"吸纳新工作。** 当 Every 内部任何人都能提 PR，专家做的不是去骂"你 PR 写得烂"，而是搭一套机制（`CLAUDE.md`、repo rules、社交契约）来约束什么时候、怎样提 PR。Dan 自己的实践是先做"vibe coded"的原型让团队看到形状，再让专业工程师整合进产品。**核心是 turning new throughput into something amazing**（"把新增产能转化成优秀产出"）。

**Line B：把昨日能力当地板，跳到自己以前做不了的事**。原话："Stand on that as the floor and use it to do things that they would never have been able to do"（"踩在这地板上，做以前根本做不了的事"）。Every 内部已经有几个人**一个人撑一整条软件产品**——这在没有 agent 之前根本不可能。

两条线合起来，结论是：**"Every agent requires a human to be good. Everyone having access to yesterday's competence increases the amount of stuff that gets produced. You need experts to come in to help you make the stuff... not slop."**（"每个 agent 都要人才能好；人人拿到昨日能力之后总产出会暴涨；你需要专家把产出变成非 slop"。）

### 8. Zeno's paradox of AI｜AI 的 Zeno 悖论（10:52–12:19）

Dan 用 Zeno 悖论做比喻：Achilles（AI）追乌龟（人类），乌龟先跑了 50 码——Achilles 每追一半，乌龟又往前挪了一点，永远追不上。**AI 是 Achilles，人类工作是乌龟**——每当 AI 把昨日能力消化掉，人类的工作就向上爬一层。

Dan 顺势给出 **他对 AGI 的定义**："Something you never turn off. It's always working. It's open-ended."（"一个你从不关机、一直运行、目标是开放式的东西"）。即便 AGI 出现，**也不会消灭人类工作**——因为价值的产生本身就需要人参与（Dan 强调这是 Every 实证观察，不同行业的具体形态会变）。

这章他也承认论证背后有更长的版本：感兴趣的人可以去 Every 网站读 companion 长文（视频 description 里有链接）。

### 9. What should you do?｜读者该做什么（12:19–13:03）

Dan 的建议简单到一句："Just ride the models"（"骑上模型一直跑"）。模型变强 → 你能用的"廉价人类能力包"变多 → 如果你是好奇 + 想做有趣事的人，**这是 super tool**。市场对"用模型做出非 slop 产出"的人需求会非常大。

视频以 "subscribe / comment / disagree welcome" 收尾。

---

## 数字与事实速查

| 类目 | 关键数字 / 事实 |
|---|---|
| Every 公司规模 | **25 人** |
| Every 运营时长 | **6.5 年**（从 2019 左右） |
| 覆盖 AI/agent 主题起点 | **2022 年起**（ChatGPT 发布前） |
| Claudie 的角色 | 撑起 Every 整条 **consulting business** |
| Dan 称 Claude code | "**The most underrated tool for knowledge work**"（最被低估的知识工作工具） |
| 转折点 | **Sonnet 3.7 时代**（"got super Claude-pilled"） |
| Dan 三年前的预测概念 | **"The allocation economy"**（配置经济） |
| 数据与能力的关系 | "**Data is the visible residue of competence**" |
| Slop 的本质 | 不是某种 tic，是**人脑识别出来的 sameness** |
| AGI 的工作定义（Dan 版） | "Something you never turn off"（永不关机的 agent） |
| Dan 的口号 | "**Just ride the models**" |

---

## 关联

候选实体：
- [[wiki/entities/dan-shipper]] — Every 创始人、AI/Agent 长期书写者
- [[wiki/entities/every]] — 内容公司 + AI/Agent 实验室
- [[wiki/entities/nitesh]] — Every 资深 AI 工程师，Claudie 校正者（如重要再建）
- [[wiki/entities/claudie]] — Every 内部跑咨询业务的 Bot
- [[wiki/entities/dario-amodei]] — Anthropic CEO，本视频里被引为"AI 替代白领"代表观点
- [[wiki/entities/ken-griffin]] — Citadel CEO，本视频里被引为"高技能岗也被 agentic AI 自动化"
- [[wiki/entities/claude-code]] — 已多次出现，本视频再次背书

候选概念：
- [[wiki/concepts/allocation-economy]] — Dan 2023 提出，人类与 agent 协作模型化为"管理者技能"
- [[wiki/concepts/two-shapes-of-agent-work]] — Delegation via Slack vs. Agent orchestration（Codex/Claude Code 模式）
- [[wiki/concepts/cheap-competence-paradox]] — "昨日能力变便宜→产出爆炸→对差异需求上升→对专家需求上升"
- [[wiki/concepts/ai-slop]] — Slop 的非具体定义：人脑识别的 sameness
- [[wiki/concepts/zenos-paradox-of-ai]] — 人类工作永远跑在 AI 前一步的隐喻
- [[wiki/concepts/agent-orchestration-os]] — Codex / Claude Code 作为"工作的操作系统"
- [[wiki/concepts/human-in-the-loop]] — Dan 反复强调的关键约束

候选主题：
- [[wiki/topics/future-of-knowledge-work]] — 这条视频 + Karpathy 的 LLM Wiki + 罗永浩李想访谈三份资料都属于这个主题

---

## 待跟进

- Dan 提到 **companion explainer 长文** —— 在 Every 官网。值得拉过来摘要做对照笔记（视频是 13 分钟版本，长文应该展开更多论证细节）。
- 三年前那篇 **"the allocation economy"** 文章可作为独立 source 入库；它跟"two shapes of agent work"是同一个理论分支的前传。
- **Claude code / Codex / Cowork 在"agent orchestration"层面的横向对比**——这条视频提出了"orchestration OS"概念但没展开具体差异，是个独立题。
- Ken Griffin 和 Dario 那两个公开判断 vs. Dan 的"内部观察相反" —— 这是一个值得跟踪的事实校验线索（公司规模、岗位类型、时间窗口都会影响哪种判断更准）。
- **"Slop = humans noticing sameness"** 这个定义跟 Wang Mengke 的"杂志感"是不是反向呼应？（一个讲"为什么 AI 默认产出会被察觉"，一个讲"为什么内容要有杂志感才不被察觉"）——可以做对比页。
- Every 公司内部跑的 Bot（Claudie / Andy / Victor）的具体技术栈和触发方式没展开，可看 Every 自己的另几条视频补全。
