#!/usr/bin/env bash
# download_audio.sh — pull audio-only from a video URL using yt-dlp.
#
# Usage:
#   download_audio.sh <url> <output_path_template> [platform]
#
# Examples:
#   download_audio.sh "https://www.bilibili.com/video/BV1xxx/" \
#       ~/.cache/video-to-reading/BV1xxx/audio.%(ext)s bilibili
#
#   download_audio.sh "https://youtu.be/abc123" \
#       ~/.cache/video-to-reading/abc123/audio.%(ext)s youtube
#
# Notes:
#   - For bilibili, --cookies-from-browser chrome is required (登录态需要)
#   - For youtube, no cookie by default; if 403 retries with cookies
#   - Output goes to <output_path_template> as yt-dlp template; final file
#     is whatever yt-dlp settles on (typically .m4a)
#
# Exit codes:
#   0 — success, prints final audio file path to stdout
#   1 — failure

set -euo pipefail

URL="${1:?usage: download_audio.sh <url> <output_template> [platform]}"
OUTPUT_TEMPLATE="${2:?missing output template}"
PLATFORM="${3:-generic}"

OUTPUT_DIR=$(dirname "${OUTPUT_TEMPLATE}")
mkdir -p "${OUTPUT_DIR}"

BASE_CMD=(
    yt-dlp
    -f 'bestaudio[ext=m4a]/bestaudio'
    -x --audio-format m4a --audio-quality 5
    --no-playlist
    --no-progress
    --quiet
    -o "${OUTPUT_TEMPLATE}"
)

# Add cookies-from-browser for platforms that need auth
case "${PLATFORM}" in
    bilibili)
        BASE_CMD+=(--cookies-from-browser chrome)
        ;;
    youtube|generic)
        # Try without cookies first; retry with cookies if needed
        ;;
esac

# First attempt
if "${BASE_CMD[@]}" "${URL}" 2>/tmp/yt-dlp-err.log; then
    :
else
    EXIT_CODE=$?
    # Retry with chrome cookies for youtube/generic if first attempt failed
    if [ "${PLATFORM}" != "bilibili" ]; then
        echo "首次下载失败 (exit ${EXIT_CODE})，重试加 --cookies-from-browser chrome ..." >&2
        BASE_CMD+=(--cookies-from-browser chrome)
        if ! "${BASE_CMD[@]}" "${URL}" 2>>/tmp/yt-dlp-err.log; then
            echo "下载失败。错误日志：" >&2
            tail -20 /tmp/yt-dlp-err.log >&2
            exit 1
        fi
    else
        echo "下载失败。错误日志：" >&2
        tail -20 /tmp/yt-dlp-err.log >&2
        exit 1
    fi
fi

# Find the produced audio file (yt-dlp resolved the template)
# Template ends with .%(ext)s — strip that, find files starting with the resolved prefix
PREFIX=$(echo "${OUTPUT_TEMPLATE}" | sed 's/\.%(ext)s$//')
PRODUCED=$(ls "${PREFIX}".* 2>/dev/null | grep -E '\.(m4a|mp3|opus|wav|webm)$' | head -1 || true)

if [ -z "${PRODUCED}" ]; then
    echo "yt-dlp 跑完了但找不到音频文件（${PREFIX}.*）" >&2
    exit 1
fi

# Report
SIZE=$(du -h "${PRODUCED}" | awk '{print $1}')
echo "${PRODUCED}"
echo "ok: 音频 ${SIZE}" >&2
