---
name: video-to-reading
description: Use whenever the user shares a video or podcast URL (Bilibili, YouTube, Apple Podcasts, 小宇宙, Spotify, or any yt-dlp-supported site) and wants to consume the content as readable text instead of watching it. Triggers on phrases like "把这个视频转成文字"、"提取这期访谈"、"transcribe this video"、"extract Q&A"、"我想读这个视频的内容"、"这期播客讲了什么"、"video to reading"、"video to text"、"podcast transcript", as well as any time a media URL appears alongside reading intent (要点 / 摘要 / 笔记 / 阅读). Especially for interview / talk / lecture / podcast formats where the user wants structured Chinese notes (要点 + 章节 + Q&A 摘录) rather than verbatim transcript. **Output is always Chinese regardless of the source language** — English videos get Chinese paraphrase with bilingual key quotes. Prefer this skill over generic transcription tools or manual instructions whenever a media URL is shared with reading intent.
---

# Video to Reading

把网上的视频 / 播客 URL 转成结构化中文阅读笔记。

## 配置与运行模式

读懂这一节再开始，所有下游决策都依赖它。

### 输出始终中文为主

无论源语言是什么：

- **中文源** → 直接中文笔记，原话直引 < 15 字加引号即可
- **英文（或其他外语）源** → **整份笔记中文为主体 + 所有内容章节都保留英文原句作为锚定**。不仅是 Q&A 一节，**关键要点、章节标题、章节笔记里也都要双语**。具体形态见 `references/output-formats.md` 的"英文源视频的特殊处理"。
- 原话直引都 < 15 字、加引号；超过 15 字的英文长句要么 paraphrase 成中文，要么拆短引

### 两种运行模式

根据环境变量自动选模式，**用户不需要每次选**：

| 环境变量 | 默认值 | 作用 |
|---|---|---|
| `VIDEO_TO_READING_WIKI_PATH` | `${HOME}/my-wiki` | 知识库根目录。如设置且路径存在 + 含 `AGENTS.md`，启用 wiki 模式 |
| `VIDEO_TO_READING_OUTPUT_DIR` | `${HOME}/video-to-reading-output` | 兜底输出目录（wiki 模式不可用时落到这里） |

**Wiki 模式**（推荐，适合长期维护知识库的用户）：

- 启用条件：`$VIDEO_TO_READING_WIKI_PATH` 存在 + 含 `AGENTS.md`
- 行为：写 `wiki/sources/{slug}-{YYYY-MM-DD}-summary.md`，更新 `index.md`，追加 `log.md`
- 启动时先 Read `$VIDEO_TO_READING_WIKI_PATH/AGENTS.md` 拿目录约定、命名规则、写作规则
- 期望的 wiki 结构（参考 Karpathy 的 LLM Wiki 模式）：
  ```
  $WIKI_PATH/
  ├── AGENTS.md          # LLM 协议
  ├── index.md           # 全局索引（含资料摘要段 + 统计段）
  ├── log.md             # 操作日志
  └── wiki/sources/      # 资料摘要落处
  ```

**Standalone 模式**（轻量，适合不维护 wiki 的用户）：

- 启用条件：wiki 模式不可用时自动 fallback
- 行为：只写 `$VIDEO_TO_READING_OUTPUT_DIR/{slug}-{YYYY-MM-DD}-summary.md`，**不动 index / log**
- 用户可以把这些文件粘进 Notion / Logseq / Obsidian / 自己的 git 仓库

### 缓存目录

`~/.cache/video-to-reading/`（不可配置，模型 / 音频 / 转写中间产物都放这里）。模型只下一次，跨项目复用。

## 顶层工作流

**核心原则**：不要直接跳到本地 ASR，先尽量复用平台已有的字幕和章节信息，本地转写只是最后兜底。

```
URL
 │
 ├─ 0. 探测运行模式（wiki vs standalone）
 │     检查 $VIDEO_TO_READING_WIKI_PATH 是否存在 + 含 AGENTS.md
 │
 ├─ 1. 识别平台（scripts/detect_platform.py）
 │     bilibili / youtube / generic
 │
 ├─ 2. 拉权威骨架
 │     标题、简介、duration、原生章节（view_points / chapters）、作者
 │     这一步永远做，因为章节是 ASR 自分段拍不上的人工标注
 │
 ├─ 3. 按 4 层降级拿正文（每层做 sanity check）
 │     L1 平台官方人工字幕
 │     L2 平台 AI 字幕
 │     L3 第三方字幕源（可选）
 │     L4 本地 ASR (mlx-whisper)
 │
 ├─ 4. 判断模式
 │     标题含「对谈 / 访谈 / interview / × / podcast / 十字路口 /
 │     conversation with / 对话 / talk with」→ 访谈模式（出 Q&A）
 │     否则普通模式
 │
 ├─ 5. 切分 transcript 到章节（scripts/split_by_chapters.py）
 │
 ├─ 6. 结构化产出（按 references/output-formats.md 的模板）
 │
 ├─ 7. 落库（wiki 模式 / standalone 模式 二选一）
 │
 └─ 8. 询问清理（删音频 + 中间产物，保留模型）
```

## 平台分支（按 URL 路由）

识别平台后，**打开对应的 reference 文件拿平台细节**：

| URL 模式 | 平台 | 参考文件 |
|---|---|---|
| `bilibili.com/video/BV*` | bilibili | `references/bilibili.md` |
| `youtube.com/watch?v=*` 或 `youtu.be/*` | youtube | `references/youtube.md` |
| 其他（小宇宙、Apple Podcasts、Spotify、X、TikTok 等 1800+ 站点）| generic | `references/generic.md` |

每个 reference 文件涵盖：API 端点 / 字幕拿法 / cookie 要求 / 已知坑 / 推荐命令。

## 六条"必须遵守"的原则

这六条是从真实踩坑里沉淀的，**每次跑都必须照做**，不是建议。

### 1. 永远先做内容 sanity check

拿到任何字幕 / 转写文本后，第一件事是看前 100 字是否跟视频标题 / 简介 / 作者对得上。

**为什么**：B 站的 `ai_subtitle` 接口偶尔会"串号"，返回的 URL 指向另一个视频的字幕。曾经一份字幕讲的是诺贝尔奖科普，但接口返回时绑在了一期车企访谈上。如果没校验就 downstream，整份笔记落库都是错的。

调用：

```bash
python scripts/sanity_check.py \
    --transcript-file <transcript-file> \
    --title "<video title>" \
    --description "<video description>"
```

返回 `PASS` 继续，`FAIL` 立即降级到下一层。

### 2. 用平台原生章节当骨架，不要靠 ASR 自分段

平台的 view_points (B 站) / chapters (YouTube) 是 UP 主人工标注的，**比 Whisper 自切段权威得多**。Whisper 在 2 小时长音频上有累积漂移，自分段在长视频里会跑偏。

正确做法：

1. 先拿章节边界（开始秒数 + 标题）
2. 按 transcript segment 的 `start` 时间归并到章节区间
3. 再生成每章笔记

脚本：`scripts/split_by_chapters.py`。

### 3. 总是 inject `--initial-prompt`

Whisper / mlx-whisper 的 `--initial-prompt` 是免费的准确率提升 —— 把视频标题、简介、章节标题里的专有名词（人名、产品名、专业术语、英文缩写）抽出来塞进去，模型对这些词的识别率会显著上升。

例如 "L9 Livis"、"马赫M100"、"具身智能"、"Anthropic"、"WebGPU" 这种纯靠通用语料学不会的词，加进 prompt 之后识别率从 ~30% 跳到 ~95%。

实现：从元数据自动拼 prompt（详见 `scripts/run_whisper.sh`）。

### 4. Apple Silicon 必须用 mlx-whisper，不要用 openai-whisper

实测对比（同样 large-v3-turbo 模型，2 小时音频）：

| Runtime | 后端 | 实时倍数 | 实际耗时 |
|---|---|---|---|
| openai-whisper | macOS CPU（不走 MPS）| 1.8× | 80 分钟 |
| mlx-whisper | Apple MLX | **23.2×** | **6 分钟** |

13 倍速差。**Apple Silicon 必须用 mlx-whisper**。如果在 Linux/Intel Mac，退回到 `faster-whisper`（参考 `references/generic.md` 末尾）。

### 5. HF 模型走镜像直链下载

`huggingface_hub.snapshot_download` 对 `HF_ENDPOINT` 的 HEAD 调用行为不稳，国内会卡。

**直接 curl 镜像直链**是最可靠的方式（见 `scripts/setup_environment.sh`）：

```bash
curl -L https://hf-mirror.com/mlx-community/whisper-large-v3-turbo/resolve/main/weights.safetensors \
    -o ~/.cache/video-to-reading/models/whisper-large-v3-turbo/weights.safetensors
```

### 6. Wiki 模式下，落库前先 Read `AGENTS.md`

约定可能演化。每次写库前 Read 一次 `$VIDEO_TO_READING_WIKI_PATH/AGENTS.md`，确认当前的：
- 目录约定
- 文件命名规则（ASCII slug）
- 写作规则（事实 vs 判断 vs 未决问题）
- 日志纪律

Standalone 模式下跳过这一步。

## 产出格式

详见 `references/output-formats.md`。两个模式简述：

### 访谈模式（出 Q&A）
1. frontmatter（title, type=source, source_type=interview-video, source_path=URL, host, guest, program, date_published, date_ingested, duration, tags）
2. 一句话定位
3. 关键要点（5–15 条）
4. 章节大纲与逐章笔记（按平台章节切，每章 200–400 字）
5. **有价值的 Q&A 摘录**（10–20 条，paraphrased Q + paraphrased A + 必要时 < 15 字短引文）
6. 数字 / 事实速查表
7. 关联（候选实体 / 概念 / 主题 wikilinks）
8. 待跟进

### 普通模式（不出 Q&A）
- 同上但去掉 Q&A 一节，章节笔记略详细

参考已有的优质摘要（仓库内 `examples/` 目录）：

> `examples/dan-shipper-ai-creates-more-work-2026-05-21-summary.md`（YouTube 英文源，13 分钟独白，双语形态）
>
> 第一次跑时建议读一遍找感觉。

## 环境准备

第一次跑这个 Skill 前，运行：

```bash
bash scripts/setup_environment.sh
```

它会检查 `yt-dlp` / `ffmpeg` / `mlx-whisper` / 模型是否就位。**缺什么会先告诉用户、给出具体安装命令、等用户 yes 才装** —— 不自动装东西。

## 落库后置步骤（次序很重要）

### Wiki 模式

1. **写文件**到 `$VIDEO_TO_READING_WIKI_PATH/wiki/sources/{ascii-slug}-{YYYY-MM-DD}-summary.md`
   - slug 用 ASCII，中文用拼音 / 英文译名（参考已有文件命名）
2. **更新 `$VIDEO_TO_READING_WIKI_PATH/index.md`**：
   - 在"资料摘要 (Sources)"段加新条目，格式：`- [[wiki/sources/{slug}-summary]] — {YYYY-MM-DD}｜{一句概括}`
   - 在末尾"统计"段：总页面数 +1、资料摘要 +1、最近更新日期改为今天、最近更新简述
3. **追加 `$VIDEO_TO_READING_WIKI_PATH/log.md`** 一条 ingest 记录，格式与已有 entries 对齐（参考 `## [YYYY-MM-DD] ingest | xxx` 段）
4. **不要**自动 git commit / git push —— 用户主导
5. **询问用户**是否删除 `~/.cache/video-to-reading/{slug}/` 下的音频和中间产物（**模型永久保留**）

### Standalone 模式

1. **写文件**到 `$VIDEO_TO_READING_OUTPUT_DIR/{ascii-slug}-{YYYY-MM-DD}-summary.md`（目录不存在就创建）
2. 跳过 index / log 更新
3. **询问用户**是否清理缓存目录

## 失败兜底

- 平台需要登录但 Chrome cookies 拿不到 → 提示用户去 Chrome 登录后再试，不要重试无意义
- 4 层 fallback 全失败 → 不要硬撑，告诉用户原因（403 / 私密视频 / 地区限制 / 已删除等），列出可行方案让用户决定
- Whisper 跑到一半 OOM → 降级到更小模型（medium）继续，并在产出里标注
- Sanity check 反复失败 → 怀疑 URL 错了，请用户确认

## 复用脚本一览

所有脚本在 skill 的 `scripts/` 目录（Claude 加载 skill 时会拿到 base directory，相对路径解析）：

- `setup_environment.sh` — 检查工具 + 下载模型（首次跑用）
- `detect_platform.py` — URL → 平台
- `sanity_check.py` — 校验字幕内容是否匹配视频元信息
- `split_by_chapters.py` — 按时间戳切 transcript JSON 成 per-chapter 文本
- `download_audio.sh` — yt-dlp 拉音频（自动选 cookie 来源）
- `run_whisper.sh` — mlx-whisper 跑转写（含 `--initial-prompt` 自动生成）

每个脚本入参和返回值在脚本头部注释里，开调用前 Read 一下。

## 不在 MVP 里的东西（明确划出来）

- 说话人分离（diarization）—— v1 不做，访谈节目通常 2 个人，文字稿里靠语境就能区分
- 实时流式转写 —— 这个 Skill 是"事后阅读"导向，不是实时听写
- 字幕嵌回视频 —— 用户要的是阅读笔记不是字幕文件
- 多语言并行输出 —— 永远只出中文
- 自动 git commit —— 让用户主导版本控制
- 非 Apple Silicon 的 ASR 优化 —— 现在用 faster-whisper 兜底（见 references/generic.md 末尾），MVP 优先 Apple Silicon
- 多分 P 视频（B 站 `?p=2`）—— 只处理 `pages[0]`

如果用户提到这些，告诉他"v1 没做，要做的话单独跟我说一下需求"。
