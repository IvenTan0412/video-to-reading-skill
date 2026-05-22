# YouTube 适配器

YouTube 跟 B 站的关键差别：**官方字幕（人工 + 自动）质量都不错，能拿到就别跑 ASR**。

## URL 形态

- 标准：`https://www.youtube.com/watch?v=<11-char-id>`
- 短链：`https://youtu.be/<id>`
- 移动：`https://m.youtube.com/watch?v=<id>`
- 嵌入：`https://www.youtube.com/embed/<id>`
- Shorts：`https://www.youtube.com/shorts/<id>` — **MVP 不处理**（一般 < 60 秒，没有价值阅读化）

`video_id` 抓 `v=` 后或者短链里的 11 字符 ID。

## Step 1 — 拿元数据 + 章节（一条命令搞定）

`yt-dlp` 自带元数据抓取，**比直接调 YouTube API 简单**（不需要 API key）：

```bash
yt-dlp --dump-json --no-download "https://www.youtube.com/watch?v=${VIDEO_ID}" | jq '{
  id, title, description, duration, channel, upload_date,
  chapters: .chapters,
  language: .language,
  subtitles_available: (.subtitles | keys),
  auto_subtitles_available: (.automatic_captions | keys)
}'
```

关键字段：

- `chapters` — 数组，含 `start_time` / `end_time` / `title`（YouTube 创作者手工加的章节标记）
- `subtitles` — 人工字幕的语言列表（L1 来源）
- `automatic_captions` — 自动字幕的语言列表（L2 来源），通常包含原语言 + 一堆机翻语言
- `language` — 视频主语言，决定 ASR fallback 时的 `--language` 参数

**没有 chapters 的视频**：很多创作者不加章节标记，这时 `chapters` 是 `null`。**降级用 video description 里的时间戳**——很多创作者把章节写在 description 里类似：

```
0:00 Intro
3:42 Topic 1
12:30 Q&A
```

如果 chapters 是 null，用正则从 description 里抽 `^\d+:\d+(:\d+)?\s+.+$`。还抽不到就当成没有章节，用 ASR segments 自然切（每 5 分钟一段，标题用 LLM 生成）。

## Step 2 — 拉字幕（L1 + L2 一次跑完）

```bash
yt-dlp \
    --skip-download \
    --write-subs \
    --write-auto-subs \
    --sub-langs 'en,en-US,zh-CN,zh-Hans,zh-Hant,en.*,zh.*' \
    --sub-format 'vtt/best' \
    -o "${CACHE_DIR}/${VIDEO_ID}.%(ext)s" \
    "https://www.youtube.com/watch?v=${VIDEO_ID}"
```

- `--write-subs` 拿人工字幕（L1）
- `--write-auto-subs` 拿自动字幕（L2）
- `--sub-langs` 用通配符抓所有英文 / 中文变体
- 输出格式 `vtt`，比 srt 多保留 cue 信息

下完后看 `${CACHE_DIR}/` 下有哪些 `.vtt` 文件：

- `*.en.vtt` 是人工英文字幕（L1，优先用）
- `*.en-orig.vtt` 或 `*.a.en.vtt` 是英文自动字幕（L2）
- 中文同理

**优先级**：人工原语言 > 自动原语言 > 人工翻译 > 自动翻译。翻译字幕（如英文视频的 `zh-Hans` 自动字幕）质量差，**不要用**——宁可拿英文字幕自己翻。

## Step 3 — Sanity check

YouTube 字幕的"串号"问题比 B 站少很多（基本没遇到过），但仍然做一次：

```bash
SAMPLE=$(head -100 ${VTT_FILE} | grep -v '^WEBVTT' | grep -v '^[0-9:]*-->' | grep -v '^$' | head -20 | tr '\n' ' ')

python ~/.claude/skills/video-to-reading/scripts/sanity_check.py \
    --transcript-sample "${SAMPLE}" \
    --title "${TITLE}" \
    --description "${DESCRIPTION:0:500}"
```

## Step 4 — 如果前面失败，降级到 ASR

YouTube 不需要 cookie（除非视频是会员专属 / 年龄限制）：

```bash
yt-dlp \
    -f 'bestaudio[ext=m4a]/bestaudio' \
    -x --audio-format m4a --audio-quality 5 \
    --no-playlist --no-progress --quiet \
    -o "${CACHE_DIR}/${VIDEO_ID}.%(ext)s" \
    "https://www.youtube.com/watch?v=${VIDEO_ID}"
```

如果遇到年龄 / 地区限制：加 `--cookies-from-browser chrome`。

ASR 命令的 `--language` 参数取决于源语言：

- 英文视频 → `--language en`
- 中文视频 → `--language zh`
- 不确定 → 用 metadata 的 `language` 字段

## 英文输出 → 中文笔记的额外处理

英文源视频，转写出来是英文，但**产出始终以中文为主体；每个内容章节都同时保留英文原句作为锚定**。这一节只列流程，具体形态见 `references/output-formats.md` 的"英文源视频的特殊处理"（含完整示例）。

流程：

1. ASR 出英文 transcript（保留原文，进 `~/.cache/video-to-reading/{slug}/` 暂存）
2. 按章节切分 transcript（英文 transcript + 英文章节标题）
3. 生成中文笔记时，**所有内容章节都双语**：
   - **标题 / 章节标题**：`English Original｜中文翻译` 形式
   - **关键要点**：每条中文 paraphrase 后挂 < 15 字英文原句直引 + 中文括号翻译
   - **章节正文**：中文 paraphrase 是主轴，**每章嵌入 1–3 条英文原话**作为锚（金句、反直觉判断、传播性强的修辞）
   - **Q&A 摘录**：中文 paraphrase 主问 + 主答，每条至少 keep 一句英文原话作为引用
   - **数字事实表**：数字中性，描述里专有名词保留英文（如 RLHF、Constitutional AI）
   - **关联 / 待跟进**：纯中文（wiki 元数据，slug 用 ASCII）
4. 专有名词不翻译：Anthropic、Claude、Transformer、WebGPU、GPT、RLHF、MoE 等保持英文

## 已知坑

| 现象 | 原因 | 应对 |
|---|---|---|
| `automatic_captions` 是空 | 视频太新，YT 还没生成 | 等 10 分钟重试，或直接走 ASR |
| 自动字幕拿到的是机翻 | `--sub-langs` 没指定原语言 | 看 metadata.language，明确指定原语言 |
| 字幕 vtt 全是 `[Music]` | 视频主体是音乐 | 这类视频转文字意义不大，问用户是否还要继续 |
| 视频是直播录像 | YouTube 自动字幕对直播录像质量差 | 优先走 ASR |
| 字幕乱码 | 编码问题 | `iconv -f UTF-8 -t UTF-8 -c` 清掉非法字符 |
| 短视频 Shorts | < 60 秒，章节没意义 | MVP 不处理，告诉用户 |
| 私密 / 仅链接 | yt-dlp 报 "Private video" | 提示用户在 YouTube 登录态后用 `--cookies-from-browser chrome` 重试 |

## 推荐 initial-prompt 构造（英文版）

```python
keywords = []
keywords += extract_proper_nouns(title)
keywords += extract_proper_nouns(description[:500])
keywords += [c["title"] for c in (chapters or [])]
keywords += [channel_name]

# 英文 prompt 更精炼
initial_prompt = "This video features: " + ", ".join(set(keywords)[:30])
```
