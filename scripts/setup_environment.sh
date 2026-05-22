#!/usr/bin/env bash
# setup_environment.sh — check & set up tools needed by video-to-reading skill.
#
# Run this on first use. It will:
#   1. Verify yt-dlp / ffmpeg / mlx-whisper are installed
#   2. Verify the whisper-large-v3-turbo model is in the global cache
#   3. NEVER auto-install anything — tells you the exact command and stops
#
# The "never auto-install" policy is intentional: the user wanted explicit
# control over what gets installed on their machine.
#
# Exit codes:
#   0 — everything ready
#   1 — something missing; user needs to act

set -euo pipefail

CACHE_DIR="${HOME}/.cache/video-to-reading"
MODEL_DIR="${CACHE_DIR}/models/whisper-large-v3-turbo"
MODEL_REPO="mlx-community/whisper-large-v3-turbo"

MISSING=()

# ---- Color helpers (only if stdout is a TTY) ----
if [ -t 1 ]; then
    BOLD=$(tput bold); RED=$(tput setaf 1); GREEN=$(tput setaf 2)
    YELLOW=$(tput setaf 3); BLUE=$(tput setaf 4); RESET=$(tput sgr0)
else
    BOLD=""; RED=""; GREEN=""; YELLOW=""; BLUE=""; RESET=""
fi

ok()    { echo "${GREEN}✓${RESET} $*"; }
warn()  { echo "${YELLOW}!${RESET} $*"; }
miss()  { echo "${RED}✗${RESET} $*"; }
hint()  { echo "  ${BLUE}→${RESET} $*"; }

echo "${BOLD}=== video-to-reading 环境检查 ===${RESET}"
echo

# ---- 1. yt-dlp ----
if command -v yt-dlp >/dev/null 2>&1; then
    YTDLP_VERSION=$(yt-dlp --version 2>/dev/null)
    ok "yt-dlp ${YTDLP_VERSION}"
else
    miss "yt-dlp 未安装"
    hint "运行：${BOLD}brew install yt-dlp${RESET}"
    MISSING+=("yt-dlp")
fi

# ---- 2. ffmpeg ----
if command -v ffmpeg >/dev/null 2>&1; then
    FFMPEG_VERSION=$(ffmpeg -version 2>/dev/null | head -1 | awk '{print $3}')
    ok "ffmpeg ${FFMPEG_VERSION}"
else
    miss "ffmpeg 未安装"
    hint "运行：${BOLD}brew install ffmpeg${RESET}"
    MISSING+=("ffmpeg")
fi

# ---- 3. mlx-whisper (Apple Silicon) ----
ARCH=$(uname -m)
OS=$(uname -s)
if [ "${OS}" = "Darwin" ] && [ "${ARCH}" = "arm64" ]; then
    if command -v mlx_whisper >/dev/null 2>&1; then
        ok "mlx-whisper (Apple Silicon 优化版)"
    else
        miss "mlx-whisper 未安装（你是 Apple Silicon，必装）"
        hint "运行：${BOLD}uv tool install mlx-whisper${RESET}"
        hint "（如果没装 uv：${BOLD}brew install uv${RESET}）"
        MISSING+=("mlx-whisper")
    fi
else
    warn "非 Apple Silicon（${OS}/${ARCH}），跳过 mlx-whisper 检查"
    warn "你需要 faster-whisper 替代，见 references/generic.md 末尾"
fi

# ---- 4. Model files ----
if [ -f "${MODEL_DIR}/config.json" ] && [ -f "${MODEL_DIR}/weights.safetensors" ]; then
    MODEL_SIZE=$(du -sh "${MODEL_DIR}" | awk '{print $1}')
    ok "模型已就位：${MODEL_DIR} (${MODEL_SIZE})"
else
    miss "模型未下载：${MODEL_DIR}"
    hint "运行下面这两条命令把模型下到本地（从 hf-mirror 镜像，约 1.5 GB）："
    hint "${BOLD}mkdir -p '${MODEL_DIR}'${RESET}"
    hint "${BOLD}curl -L https://hf-mirror.com/${MODEL_REPO}/resolve/main/config.json \\
       -o '${MODEL_DIR}/config.json'${RESET}"
    hint "${BOLD}curl -L https://hf-mirror.com/${MODEL_REPO}/resolve/main/weights.safetensors \\
       -o '${MODEL_DIR}/weights.safetensors'${RESET}"
    MISSING+=("model")
fi

# ---- Summary ----
echo
if [ "${#MISSING[@]}" -eq 0 ]; then
    ok "${BOLD}全部就绪。可以开始用 Skill 了。${RESET}"
    exit 0
else
    miss "${BOLD}缺失：${MISSING[*]}${RESET}"
    echo "按上面提示的命令装好后，重新运行此脚本验证。"
    exit 1
fi
