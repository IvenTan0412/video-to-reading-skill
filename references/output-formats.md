# 产出格式规范

Skill 的最终产出是一份 markdown 笔记，落到 `/Users/xinsi/my-wiki/wiki/sources/`。这份文件规定两种模式（访谈 / 普通）的结构，以及怎么从 transcript + 章节生成对应内容。

**金标本**：`/Users/xinsi/my-wiki/wiki/sources/luo-yonghao-li-xiang-2026-05-13-summary.md`。第一次跑时打开这份找一下"好的产出长什么样"的感觉。

## 通用 frontmatter

```yaml
---
title: "{显示用标题，中文，包含关键人物/节目名}"
type: source
source_type: interview-video | podcast | talk | lecture | general-video
source_path: "{原始 URL}"
host: "{主持人名（如果有）}"
guest: "{嘉宾名（如果访谈类）}"
program: "{节目名 / 频道名}"
date_published: YYYY-MM-DD       # 视频发布日
date_ingested: YYYY-MM-DD        # 今天
duration: "H:MM:SS"
tags: [ai, embodied-intelligence, ev, ...]  # 3–8 个，跟 wiki 已有 tags 对齐
---
```

文件名约定：`{ascii-slug}-{YYYY-MM-DD}-summary.md`

slug 规则（参考 wiki AGENTS.md）：

- 中文人名用拼音：`luo-yonghao`、`li-xiang`
- 英文人名 / 节目名直接用：`andrej-karpathy`、`lex-fridman`
- 多人访谈用 `×` 连接的拼音：`luo-yonghao-li-xiang`
- 节目期数可省略（除非系列性强需要区分）

## 访谈模式（出 Q&A）

满足以下条件之一就走访谈模式：

- 标题或 description 含关键词：对谈、访谈、interview、×、podcast、十字路口、conversation with、对话、talk with、聊聊
- 视频有明确的"主持人 + 嘉宾"结构
- 视频时长 > 30 分钟且为多人对话格式

骨架（按顺序）：

```markdown
# {显示标题}

{一句话定位：这是关于什么的、谁聊的、最重要的一个判断}

---

## 关键要点

{5–15 条带强调词的要点，每条 1–3 句，把整期最重要的洞察提炼出来。}

- **{要点标题}**：{解释}。{支撑细节或反例}
- ...

---

## 章节大纲与逐章笔记

> 时间戳来源：平台原生章节（B 站 view_points / YouTube chapters）。

### {N}. {章节标题}（HH:MM:SS–HH:MM:SS）

{200–400 字的中文 paraphrase。重点摘出本章的论点、关键数字、反方观点、有意思的类比。
不是流水账复述，是"如果你只读这段，你能知道这章核心讲了什么"。}

{重要直引（可选，每章 0–2 条，每条 < 15 字）："xxx"。}

---

## 有价值的 Q&A 摘录

> 全部为问答转述（不是原话），引用部分均为 < 15 字短句直引。

1. **{主问者}**：{paraphrased 提问，1–2 句把问题问到点上}
   **{主答者}**：{paraphrased 回答，2–5 句。可在结尾附 < 15 字短引文加重点。}

2. **罗永浩**：...
   **李想**：...

{10–20 条。优先收"反直觉的判断 / 有具体数据支撑的预测 / 有方法论的回答"，砍掉"客套式提问"和"无信息答复"。}

---

## 数字与事实速查

| 类目 | 关键数字 |
|---|---|
| {如：自研芯片算力} | {2560 TOPS（双 1280）} |
| ... | ... |

{只放真实有引用价值的数字，不要凑数。}

---

## 关联

候选实体页：
- [[wiki/entities/{slug}]] — {一句说明，标记这是要新建的还是已存在的}
- ...

候选概念页：
- [[wiki/concepts/{slug}]] — ...

候选主题页：
- [[wiki/topics/{slug}]] — ...

---

## 待跟进

- {后续要做的事 / 要验证的判断 / 要补的资料}
- ...
```

## 普通模式（不出 Q&A）

适用于个人独白演讲、产品发布会、教程、解说类视频。结构跟访谈模式类似但**去掉 Q&A 一节**，章节笔记略详细（300–600 字）。

```markdown
# {标题}

{一句话定位}

---

## 关键要点

{5–10 条}

---

## 章节笔记

### {N}. {章节标题}（HH:MM:SS–HH:MM:SS）

{300–600 字中文 paraphrase}

---

## 数字与事实速查

{可选}

---

## 关联

---

## 待跟进
```

## 英文源视频的特殊处理

源是英文（或其他外语，如日韩法德——本节以英文为例，其他语言同理）的视频：YouTube 英文播客、Lex Fridman、a16z、Acquired、TED talks 等。**整体产出中文为主，但所有内容章节都保留英文原句作为锚定**。

这一节的原则是"对外语源视频，每一处实质性内容都要双语"——读者既能用中文快速消化，也能在需要时回看原话避免 paraphrase 引入的偏差。

### 1. 标题（frontmatter + 大标题）

```yaml
title: "Andrej Karpathy on Software 3.0｜Andrej Karpathy 谈软件 3.0"
```

```markdown
# Andrej Karpathy on Software 3.0｜Andrej Karpathy 谈软件 3.0
```

用 `｜` 分隔英中。

### 2. 一句话定位

```markdown
{中文一句话总结}。原话："{<15 字关键英文短句}"。
```

### 3. 关键要点（每一条都双语化）

```markdown
- **Software 3.0**：编程范式从写代码转向"用自然语言指挥模型"。原话："The hot new programming language is English"（"最火的新编程语言是英语"）。
- **Foundation models = OS**：基础模型扮演操作系统角色，传统 SaaS 成为它的应用层。原话："LLMs are the new electricity"（"LLM 是新一代电力"）。
- ...
```

规则：
- 中文 paraphrase 是主体，**永远先写中文**
- 每条要点配一个 <15 字英文原句直引 + 中文括号翻译（如果存在标志性的原话）
- 如果某条要点提炼自多句、没有单一"金句"，可以省略英文直引，但**仍然要 keep 一个英文关键词锚**，例如：`...（涉及 "agentic workflows" 概念）`

### 4. 章节标题双语呈现

```markdown
### 3. AI as the New Electricity｜AI 是新的电力（00:15:30–00:28:45）
```

### 5. 章节正文（中文 paraphrase + 关键英文原句嵌入）

每章笔记的结构：

```markdown
{中文 paraphrase 段落，200–400 字。承担解释、铺陈、组织信息的工作。}

> 原话："The bitter lesson is that scale beats cleverness"（"惨痛的教训是规模胜过聪明"）

{下一段中文 paraphrase，承上启下。}

> 原话："Compute is the new oil"

{……}
```

每章建议 1–3 条英文原句作为锚定，**只挑那些**：
- 嘉宾的标志性论断 / 反直觉判断 / 反复强调的话
- 翻译后味道会丢失的修辞（比喻、双关、口头禅）
- 后续会被引用 / 传播的金句

**不要**把所有英文句子都塞进来——那不叫双语，叫双倍水分。

### 6. Q&A 摘录

```markdown
1. **Lex**：{中文 paraphrase 问题}。
   原问："{<15 字英文原问题关键句}"（"{中文翻译}"）

   **嘉宾**：{中文 paraphrase 答案，2–5 句}。
   原话："{<15 字英文金句}"（"{中文翻译}"）
```

如果 Lex 的问题平淡（"What's next?"），可以省略 `原问` 这一行；嘉宾回答里的 `原话` 永远 keep（这是访谈类内容最核心的产出）。

### 7. 数字与事实速查表

数字本身是中性的，描述列保留英文专有名词：

```markdown
| 类目 | 关键数字 |
|---|---|
| GPT-3 参数量 | 175B（"175 billion parameters"）|
| Anthropic 估值（2025）| $61.5B |
| RLHF 主导时间 | 2022–2024，逐步被 RLAIF 替代 |
```

### 8. 专有名词不翻译

公司名、产品名、技术术语保留英文：**Anthropic、Claude、Transformer、WebGPU、GPT、RLHF、Constitutional AI、MoE、Diffusion、RAG**。

不要硬翻成"人择"、"克劳德"、"变换器"这种——失真且没人这么用。

### 9. 关联 / 待跟进 一节

这一节是 wiki 元数据，**纯中文即可**——`[[wiki/entities/...]]` 是给 Obsidian 反链用的，slug 本身用 ASCII（参考 wiki AGENTS.md 命名规则）。

### 综合示例（一段假数据展示完整形态）

```markdown
### 2. The Bitter Lesson｜规模即一切（00:18:42–00:34:10）

Karpathy 用过去 20 年深度学习史论证一个反直觉结论：**精心设计的算法长期跑不过堆算力**。每一代研究者都先尝试构造巧妙的归纳偏置（feature engineering、attention 变体、各种 prior），但十年后回看，赢家几乎都是"scaling laws + 通用架构 + 大算力"那一支。

> 原话："The bitter lesson is that scale beats cleverness"（"惨痛的教训是规模胜过聪明"）

他进一步讨论这对当下 AI 创业者的含义：与其在 fine-tuning trick 上卷，不如押注**会随算力增长继续受益**的方向。原话："Bet on compute, not on clever architectures"（"押注算力，别押注聪明架构"）。

这条规则也有反例——Karpathy 提到 sparse MoE 这一支算是"巧妙设计活下来了"，但很罕见。
```

注意上面：
- 标题双语
- 中文 paraphrase 是主轴
- 2 条英文原话作为锚（金句 + 第二个关键论断）
- 反例也用中文写，不堆英文
- 专有名词（fine-tuning、MoE）保留英文

## 关键写作原则

这些是从已有金标本里提炼的，**写笔记时反复对照**：

### 1. 不是字幕的复述，是"读完比看视频快 10 倍但抓到了 90% 内容"

如果用户读完笔记后，对这期视频的判断/方法/数据/反方观点都掌握了，就够了。任何"对话的客套部分""主持人插科打诨""赞助广告"都不进笔记。

### 2. 明线 + 暗线

- 明线：视频在讲什么主题、什么观点、什么数据
- 暗线：嘉宾的判断框架、决策方式、思考路径

好笔记两条线都抓。

### 3. 引用要狠，paraphrase 要广

- 直引只用在"原话比 paraphrase 强 10 倍"的地方（金句、口头禅、反直觉判断）
- 引文必须 < 15 字
- 其他 90% 内容都 paraphrase

### 4. 数字必抓

任何具体数字（金额、比例、时间表、算力、参数量、市场规模）都进"数字与事实速查"表。这是访谈类内容里**最有信息密度**的部分，往往是嘉宾用来支撑判断的"证据"。

### 5. 实体 wikilink 占位

候选实体 / 概念 / 主题用 `[[wiki/entities/{slug}]]` 写出来，即使页还不存在 —— 这符合 wiki 习惯，把"未来该建的页"标记出来。

### 6. 待跟进要诚实

"我对这点不确定 / 这个判断需要后续验证 / 这条信息来源可疑" —— 都写到"待跟进"里。不编不掩盖。
