# video-to-reading

> 一个 [Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview) skill：把网上的视频 / 播客 URL（B 站、YouTube、播客平台等）转成**结构化中文阅读笔记**。专为"读字效率高于看视频"的内容消费者设计——你扔个 URL，它出一份带要点 + 章节 + Q&A 摘录的可读笔记。

不是字幕转写工具，是**阅读化产出**工具。

---

## 它能做什么

- **平台覆盖**：B 站（带 cookie）、YouTube、以及所有 [yt-dlp 支持的 1800+ 站点](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md)（小宇宙、Apple Podcasts、Spotify、X、TikTok、Vimeo…）
- **4 层 fallback 拿正文**：官方人工字幕 → 平台 AI 字幕 → 第三方字幕源 → 本地 ASR（mlx-whisper / Apple Silicon 优化）
- **每层都做内容 sanity check**：防止平台返回串号字幕导致整份笔记错位（[真实踩过的坑](#为什么写这个-skill)）
- **平台原生章节为骨架**：B 站 view_points / YouTube chapters 是 UP 主人工标注的，比 ASR 自分段权威
- **输出始终中文**：英文视频自动做"中文 paraphrase + 英文原句锚定"双语形态
- **两种产出格式**：访谈模式（含 Q&A 摘录）/ 普通模式（独白讲解类）
- **两种运行模式**：wiki 模式（写入 Obsidian-style 知识库 + 更新索引）/ standalone 模式（只输出 .md）

## Demo

看 `examples/` 目录里的真实产出：

- [`examples/dan-shipper-ai-creates-more-work-2026-05-21-summary.md`](examples/dan-shipper-ai-creates-more-work-2026-05-21-summary.md) —— YouTube 英文源（[Dan Shipper / Every, 13 分钟独白](https://www.youtube.com/watch?v=jBZQ5Ay20HU)），双语形态

---

## 安装

### 1. 准备工具链

- macOS（Apple Silicon 强推荐；Intel/Linux 也能跑但 ASR 走 faster-whisper 慢一些）
- [Homebrew](https://brew.sh/)
- [Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview)

### 2. 安装 skill

```bash
git clone https://github.com/<your-username>/video-to-reading-skill.git ~/.claude/skills/video-to-reading
```

或者：

```bash
git clone https://github.com/<your-username>/video-to-reading-skill.git
ln -s "$PWD/video-to-reading-skill" ~/.claude/skills/video-to-reading
```

### 3. 装依赖

```bash
bash ~/.claude/skills/video-to-reading/scripts/setup_environment.sh
```

这个脚本**只查不装**——会告诉你缺什么以及具体安装命令，让你自己跑。它会查：

- `yt-dlp` （`brew install yt-dlp`）
- `ffmpeg` （`brew install ffmpeg`）
- `mlx-whisper`（Apple Silicon 必装，`uv tool install mlx-whisper`）
- 模型 `mlx-community/whisper-large-v3-turbo`（1.5 GB，落 `~/.cache/video-to-reading/models/`）

> **关于模型下载**：HuggingFace Hub 在国内访问不稳。脚本会给你 `hf-mirror.com` 的直链 curl 命令，下 1.5 GB 大概 2–5 分钟。

---

## 配置（可选）

不配置也能用——下面两个环境变量都有合理默认值。

| 环境变量 | 默认值 | 作用 |
|---|---|---|
| `VIDEO_TO_READING_WIKI_PATH` | `${HOME}/my-wiki` | 知识库根目录。如设置且路径存在 + 含 `AGENTS.md`，启用 **wiki 模式** |
| `VIDEO_TO_READING_OUTPUT_DIR` | `${HOME}/video-to-reading-output` | 兜底输出目录（wiki 模式不可用时） |

如果你要长期用 wiki 模式，把它们加到 `~/.zshrc`：

```bash
export VIDEO_TO_READING_WIKI_PATH="$HOME/my-wiki"
```

### Wiki 模式 vs Standalone 模式

**Wiki 模式**（推荐，适合长期维护知识库的用户）：

- 启用条件：`$VIDEO_TO_READING_WIKI_PATH` 存在且含 `AGENTS.md`
- 行为：写 `wiki/sources/{slug}-{YYYY-MM-DD}-summary.md` + 更新 `index.md` + 追加 `log.md`
- 期望的 wiki 目录结构：

  ```
  $WIKI_PATH/
  ├── AGENTS.md          # LLM 协议（参考 Karpathy LLM Wiki 模式）
  ├── index.md           # 全局索引（含资料摘要段 + 统计段）
  ├── log.md             # 操作日志
  └── wiki/sources/      # 资料摘要落处
  ```

**Standalone 模式**（轻量，适合不维护 wiki 的用户）：

- 启用条件：wiki 模式不可用时自动 fallback
- 行为：只写 `.md` 到 `$VIDEO_TO_READING_OUTPUT_DIR/`，不动 index / log
- 你可以把产出粘进 Notion / Logseq / Obsidian / 任何笔记系统

---

## 使用

在 Claude Code 里直接发 URL + 阅读意图：

```
把这个视频转成文字 https://www.bilibili.com/video/BVxxx/
```

或：

```
我想读这期 Lex Fridman 播客的内容 https://www.youtube.com/watch?v=xxx
```

或：

```
extract Q&A from this interview https://youtu.be/xxx
```

Claude 看到 URL + 阅读意图就会触发 `video-to-reading` skill，自动跑完整 pipeline，最后问你要不要清理缓存。**不需要 `/video-to-reading` 这种 slash command** —— 触发条件是自然语言。

---

## 工作原理

### Pipeline

```
URL
 ├─ 1. detect_platform.py  → bilibili / youtube / generic
 ├─ 2. 拉权威骨架（元数据 + 章节）
 ├─ 3. 4 层 fallback 拿 transcript（每层做 sanity_check）
 ├─ 4. 判断模式：访谈 / 普通
 ├─ 5. split_by_chapters.py → per-chapter 文本
 ├─ 6. 结构化产出（按 references/output-formats.md 模板）
 ├─ 7. 落库（wiki / standalone）
 └─ 8. 问用户是否清理
```

### 关键设计原则

1. **永远先做内容 sanity check**——拿到任何字幕都校验它是不是真的属于这个视频
2. **平台原生章节当骨架**——别相信 ASR 自分段
3. **总是 inject `--initial-prompt`**——把专有名词预先告诉模型
4. **Apple Silicon 必须 mlx-whisper**——比 openai-whisper CPU 快 13×
5. **HF 模型走镜像直链**——别用 `huggingface_hub.snapshot_download`
6. **Wiki 模式下，落库前先读 AGENTS.md**——约定可能演化

详见 [`SKILL.md`](SKILL.md) 里的"六条必须遵守"。

---

## 为什么写这个 skill

最开始是一次性需求：要把 B 站一期 2.5 小时访谈转成文字阅读。手工跑了一遍后，发现几个会重复遇到的坑：

- **B 站 ai_subtitle 接口偶尔串号**——返回的字幕 URL 指向另一个视频，第一次发现时差点把错的字幕落到知识库里
- **openai-whisper 在 macOS 上不走 MPS**——同样 large-v3-turbo 模型，比 mlx-whisper 慢 13×
- **HuggingFace Hub 在国内 `snapshot_download` 卡 25% 不动**，但 `hf-mirror.com` 直链 curl 秒下
- **YouTube 自动字幕 VTT 有 rolling captions 重复**，需要 word-overlap dedup
- **平台原生章节（B 站 view_points / YouTube chapters）是人工标注的，比 ASR 自分段权威 10 倍**

把这些坑沉淀成可重复执行的工作流就是这个 skill。

---

## 不在 MVP 里的功能

明确划出来，避免预期偏差：

- **说话人分离（diarization）**：访谈一般 2 人，靠语境就能区分
- **实时流式转写**：本 skill 是事后阅读导向
- **字幕嵌回视频**：要的是阅读笔记不是 .srt 文件
- **多语言并行输出**：永远只出中文
- **自动 git commit**：让用户主导版本控制
- **多分 P 视频**（B 站 `?p=2`）：只处理 `pages[0]`

需要其中任何一个？提个 issue 或 PR。

---

## 仓库结构

```
video-to-reading-skill/
├── SKILL.md                          # 主入口：触发条件 + 工作流 + 六条原则
├── README.md                         # 本文件
├── LICENSE                           # MIT
├── references/                       # Claude 按需加载的"教程"
│   ├── bilibili.md                   # B站 API、ai_subtitle、cookies
│   ├── youtube.md                    # yt-dlp captions、章节、英文双语规则
│   ├── generic.md                    # 小宇宙/Apple Pod/Spotify/X/TikTok... + faster-whisper fallback
│   └── output-formats.md             # 访谈 / 普通模式骨架，9 大写作原则
├── scripts/                          # 可复用的脚本
│   ├── setup_environment.sh          # 环境自检（不自动装东西）
│   ├── detect_platform.py            # URL → 平台
│   ├── sanity_check.py               # 字幕 ↔ 元信息匹配校验
│   ├── split_by_chapters.py          # 按时间戳切 transcript JSON
│   ├── download_audio.sh             # yt-dlp 音频下载
│   └── run_whisper.sh                # mlx-whisper 转写
└── examples/                         # 真实产出示例
    └── dan-shipper-ai-creates-more-work-2026-05-21-summary.md
```

---

## License

[MIT](LICENSE)

## Credits

- [Karpathy 的 LLM Wiki 模式](https://gist.github.com/karpathy/eba8e8b6e1c1fcb20bb1cc14b6a9c9b1) —— 启发了 wiki 模式的落库结构
- [yt-dlp](https://github.com/yt-dlp/yt-dlp) —— 一切音视频提取的基础
- [OpenAI Whisper](https://github.com/openai/whisper) + [mlx-community/whisper-large-v3-turbo](https://huggingface.co/mlx-community/whisper-large-v3-turbo) —— ASR 引擎
- [Anthropic Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview) —— skill 运行平台
