# Bilibili 适配器

B 站视频提取的具体做法。SKILL.md 决定流程，这份文件给你"怎么调 API、怎么避坑"。

## URL 形态

- 标准：`https://www.bilibili.com/video/BV<id>/`
- 短链：`https://b23.tv/<short>` — 需要先 `curl -sIL <url> | grep -i location` 跟到 BV 形态
- 含时间戳：`?t=10` 或 `?p=2` 表示分 P，**目前 MVP 假设单 P**，多分 P 的视频后续再加

`bvid` 从 URL 抓 `BV[A-Za-z0-9]+` 即可。

## Step 1 — 拿元数据（永远先做）

```bash
curl -s "https://api.bilibili.com/x/web-interface/view?bvid=${BVID}" | jq '.data | {
  aid, cid, title, desc, duration, owner: .owner.name,
  pages: [.pages[] | {cid, duration, part}]
}'
```

关键字段：

- `aid` — 后面调 player API 要用
- `cid` — 视频流 ID，每个分 P 一个，单 P 视频取第一个
- `title`, `desc` — sanity check 和拼 `--initial-prompt` 用
- `duration` — 用来粗算 ASR 时间预期
- `pages` — 多分 P 视频的列表，MVP 只处理 `pages[0]`

## Step 2 — 拿章节（B 站叫 view_points）

```bash
curl -s "https://api.bilibili.com/x/player/v2?aid=${AID}&cid=${CID}&bvid=${BVID}" | jq '.data.view_points'
```

返回结构：

```json
[
  {"content": "学AI是当下最重要的", "from": 0, "to": 1039, "imgUrl": "..."},
  {"content": "聊聊具身智能", "from": 1039, "to": 2187, ...}
]
```

`from` / `to` 都是秒。这就是 ASR 后切分章节的骨架。

**校验**：`imgUrl` 里包含 cid（如 `38290523891_0.jpg`），与你查到的 cid 一致才算这个视频的合法章节。

## Step 3 — 尝试拿字幕（L1 / L2）

同一个 player/v2 接口返回 `data.subtitle.subtitles`：

```json
{
  "subtitles": [
    {
      "lan": "ai-zh",
      "lan_doc": "中文",
      "subtitle_url": "//aisubtitle.hdslb.com/bfs/ai_subtitle/...?auth_key=...",
      "ai_type": 0,
      "ai_status": 2
    }
  ]
}
```

- `lan` 为 `zh-CN` 之类是 UP 主上传的人工字幕（L1）
- `lan` 为 `ai-zh` 之类是平台 AI 字幕（L2）
- `ai_status: 2` 表示 AI 字幕已生成

**关键坑（必踩过的）**：

1. `subtitles` 数组**只在首次访问页面时偶尔填充**，后续同一接口可能返回空。如果第一次拿到了，立刻保存 URL；不要假定能再拿一次。
2. **同一 cid 偶尔会返回另一个视频的字幕 URL**（CDN 串号 bug）。**必须 sanity check**，见下。
3. `subtitle_url` 以 `//` 开头，需要加 `https:` 前缀才能用 curl。
4. `auth_key` 里有时间戳，几小时后失效，要立刻下不要拖。

字幕 JSON 拿下来后：

```bash
curl -sL "https:${SUBTITLE_URL}" | jq '.body[] | .content' | head -20
```

`body[]` 每条含 `from`、`to`、`sid`、`content`。拼接 `content` 得到正文。

## Step 4 — Sanity check（必须做）

```bash
SUBTITLE_SAMPLE=$(curl -sL "https:${SUBTITLE_URL}" | jq -r '.body[0:30] | map(.content) | join("")')
TITLE_DESC="${TITLE} ${DESC}"

python ~/.claude/skills/video-to-reading/scripts/sanity_check.py \
    --transcript-sample "${SUBTITLE_SAMPLE}" \
    --title "${TITLE}" \
    --description "${DESC}"
```

返回 `FAIL` → 立刻丢弃这份字幕，降级到 L4（本地 ASR）。

## Step 5 — 如果前面失败，降级到 ASR（L4）

```bash
# 拉音频（B 站需要 cookie）
yt-dlp \
    --cookies-from-browser chrome \
    -f 'bestaudio[ext=m4a]/bestaudio' \
    -x --audio-format m4a --audio-quality 5 \
    --no-playlist --no-progress --quiet \
    -o "${CACHE_DIR}/${BVID}.%(ext)s" \
    "https://www.bilibili.com/video/${BVID}/"
```

然后调 `scripts/run_whisper.sh` 跑转写。

## 已知坑总表

| 现象 | 原因 | 应对 |
|---|---|---|
| `subtitles: []` 突然变空 | CDN / 接口波动 | 第一次拿到就立刻下载，不要重试期望同样结果 |
| 字幕内容跟视频对不上 | CDN 串号 | sanity check + 降级 |
| `subtitle_url` 加 https 仍然 403 | auth_key 过期 | 重调 player/v2 拿新 url |
| `yt-dlp` 报 403 / "需要登录" | Chrome 未登录 B 站 | 提示用户去登录 |
| `yt-dlp` 报"不支持的格式" | yt-dlp 版本太老 | `brew upgrade yt-dlp`，需要 2026.03+ |
| 大会员专属视频 | 没买大会员 | 跟用户确认是否要继续 |

## 推荐 initial-prompt 构造

从元数据自动抽：

```python
# pseudocode
keywords = []
keywords += extract_proper_nouns(title)     # 标题里的人名 / 产品名
keywords += extract_proper_nouns(desc[:500]) # 简介前 500 字里的
keywords += [v["content"] for v in view_points]  # 章节标题
keywords += [author_name]  # UP 主名

initial_prompt = "本视频涉及：" + "、".join(set(keywords)[:30])
```

这一步显著提升专有名词识别率，特别是科技 / 产品类访谈。
