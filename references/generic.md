# 通用 fallback 适配器（yt-dlp + ASR）

当 URL 不是 B 站也不是 YouTube 时，走这个适配器。覆盖小宇宙、Apple Podcasts、Spotify Podcasts、X(Twitter) 视频、TikTok、Vimeo、Twitch VOD 等 yt-dlp 支持的 1800+ 站点。

## 核心策略

跟平台特定适配器不同：**这里不再尝试拿平台字幕**（每个平台 API 都不一样，覆盖成本太高），直接：

1. 用 `yt-dlp --dump-json` 抓元数据
2. 拿 `chapters` 或从 `description` 抽时间戳
3. 直接拉音频 + ASR

字幕这条路在 generic fallback 里不走。

## Step 1 — 元数据 + 章节

```bash
yt-dlp --dump-json --no-download "${URL}" | jq '{
  id, title, description, duration, uploader, upload_date,
  extractor_key,
  chapters: .chapters,
  language: .language,
  url_resolved: .webpage_url
}'
```

- `extractor_key` 告诉你这是哪个平台（如 `Spotify`、`Twitter`、`AppleMusic`、`xiaoyuzhou` 等），用来 log 和 debug
- 其他字段同 YouTube

## Step 2 — 抽章节

跟 YouTube 一样：先看 `chapters` 字段，没有就从 description 里抽时间戳行（正则 `^\d+:\d+(:\d+)?\s+.+$`）。

如果两个都没有：

- 时长 < 30 分钟：当作单段处理，不切章节
- 时长 ≥ 30 分钟：用 ASR segments 按"每 5–8 分钟 + 自然停顿"切，标题让 LLM 后生成（看每段前 200 字总结一个标题）

## Step 3 — 拉音频

```bash
# 通用命令，不带 cookie；如果 403 再加 cookie 重试
yt-dlp \
    -f 'bestaudio[ext=m4a]/bestaudio' \
    -x --audio-format m4a --audio-quality 5 \
    --no-playlist --no-progress --quiet \
    -o "${CACHE_DIR}/${SLUG}.%(ext)s" \
    "${URL}"
```

如果失败，重试加 `--cookies-from-browser chrome`。

## Step 4 — Sanity check + ASR

跟前面一样。语言根据 metadata 推断：

- 中文播客（小宇宙）→ `--language zh`
- 英文播客（Apple Podcasts / Spotify 英文节目）→ `--language en`
- 其他主要语言（日韩法德）→ 对应 ISO 639-1 code

## 各平台已知特点

### 小宇宙（Xiaoyuzhou）

- URL 形如 `https://www.xiaoyuzhoufm.com/episode/<id>`
- yt-dlp 支持（extractor `xiaoyuzhou`）
- 章节信息一般在 description 里
- 中文播客为主，prompt 加 podcast 名和 host 名
- 不需要登录

### Apple Podcasts

- URL 形如 `https://podcasts.apple.com/.../id<podcast_id>?i=<episode_id>`
- yt-dlp 走 `ApplePodcasts` extractor
- 部分付费 podcast 拉不到，跟用户确认是否要订阅
- 章节信息看 podcast 提供方

### Spotify Podcasts

- URL 形如 `https://open.spotify.com/episode/<id>`
- 需要登录态（cookies）才能拉
- 部分独占内容 yt-dlp 拉不下来，告诉用户

### X (Twitter) 视频

- URL 形如 `https://twitter.com/<user>/status/<id>` 或 `https://x.com/...`
- yt-dlp 支持，但短视频很多，跟 YouTube Shorts 一样要先看 duration
- 通常没有 description，prompt 直接用推文文本

### TikTok / Douyin

- yt-dlp 支持
- 通常 < 5 分钟，跟 Shorts 类似，问用户是否真的要做
- 中文 / 英文都有，按 metadata 判断

### Twitch VOD

- 直播录像，超长（4–8 小时）
- ASR 时间会很长，提前告诉用户
- 章节很少，多半要自动切

## 非 Apple Silicon 的 ASR fallback

如果用户在 Linux / Intel Mac，mlx-whisper 跑不了。降级到 [faster-whisper](https://github.com/SYSTRAN/faster-whisper)：

```bash
pip install faster-whisper

# 用法
python -c "
from faster_whisper import WhisperModel
model = WhisperModel('large-v3-turbo', device='cuda' if cuda_available else 'cpu', compute_type='int8')
segments, info = model.transcribe('audio.m4a', language='zh', initial_prompt='...')
for s in segments:
    print(f'[{s.start:.2f} - {s.end:.2f}] {s.text}')
"
```

性能：

- NVIDIA GPU：~5–10× 实时
- CPU int8：~2–3× 实时（比 openai-whisper CPU 快）

模型路径不一样，要单独下：

```bash
huggingface-cli download Systran/faster-whisper-large-v3 --local-dir ~/.cache/video-to-reading/models/faster-whisper-large-v3
```

## 已知坑

| 现象 | 原因 | 应对 |
|---|---|---|
| extractor 不支持 | URL 形态太新 / yt-dlp 没适配 | `pip install -U yt-dlp` 升级到最新版 |
| 拿到的是直播流而非录像 | 直播没结束 | 让用户等直播结束后再来 |
| DRM 保护内容 | 平台版权 | yt-dlp 不破 DRM，告诉用户没办法 |
| 拉下来是 .m3u8 而不是单文件 | HLS 流，需要合并 | yt-dlp 默认会用 ffmpeg 合并，确认 ffmpeg 装了 |
