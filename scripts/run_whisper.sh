#!/usr/bin/env bash
# run_whisper.sh — run mlx-whisper on an audio file with auto initial-prompt.
#
# Usage:
#   run_whisper.sh <audio_file> <output_dir> <language> "<initial_prompt>"
#
# Example:
#   run_whisper.sh ~/.cache/video-to-reading/BV1xxx/audio.m4a \
#                  ~/.cache/video-to-reading/BV1xxx/ \
#                  zh \
#                  "罗永浩, 李想, 理想汽车, L9 Livis, 马赫M100, 具身智能"
#
# Output files in <output_dir>:
#   <basename>.txt    — plain text
#   <basename>.srt    — timestamped subtitle
#   <basename>.json   — structured (segments with start/end/text)
#   <basename>.vtt    — webvtt
#   <basename>.tsv    — tab-separated
#
# Notes:
#   - Uses the model at ~/.cache/video-to-reading/models/whisper-large-v3-turbo/
#   - --condition-on-previous-text False to prevent hallucination cascades
#   - language must be ISO 639-1 code (zh, en, ja, ko, fr, de, ...) or
#     full name (Chinese, English, ...)
#   - On Apple Silicon, expects ~20× realtime; 2-hour audio ~6 minutes
#
# Exit codes:
#   0 — success
#   1 — input/setup error
#   2 — whisper error

set -euo pipefail

AUDIO="${1:?usage: run_whisper.sh <audio> <output_dir> <language> <initial_prompt>}"
OUTPUT_DIR="${2:?missing output_dir}"
LANGUAGE="${3:?missing language}"
INITIAL_PROMPT="${4:-}"

MODEL_DIR="${HOME}/.cache/video-to-reading/models/whisper-large-v3-turbo"

# Sanity checks
if [ ! -f "${AUDIO}" ]; then
    echo "error: audio file not found: ${AUDIO}" >&2
    exit 1
fi

if [ ! -f "${MODEL_DIR}/weights.safetensors" ]; then
    echo "error: model not at ${MODEL_DIR}" >&2
    echo "run setup_environment.sh first" >&2
    exit 1
fi

if ! command -v mlx_whisper >/dev/null 2>&1; then
    echo "error: mlx_whisper not installed (uv tool install mlx-whisper)" >&2
    exit 1
fi

mkdir -p "${OUTPUT_DIR}"

# Build command
CMD=(
    mlx_whisper "${AUDIO}"
    --model "${MODEL_DIR}"
    --language "${LANGUAGE}"
    --output-format all
    --output-dir "${OUTPUT_DIR}"
    --verbose False
    --condition-on-previous-text False
)

if [ -n "${INITIAL_PROMPT}" ]; then
    CMD+=(--initial-prompt "${INITIAL_PROMPT}")
fi

# Run with timing
echo "running mlx-whisper..." >&2
echo "  audio: ${AUDIO}" >&2
echo "  language: ${LANGUAGE}" >&2
echo "  initial-prompt: ${INITIAL_PROMPT:-(none)}" >&2

START=$(date +%s)
if "${CMD[@]}" 2>&1 | tail -5 >&2; then
    END=$(date +%s)
    ELAPSED=$((END - START))
    echo "ok: transcription done in ${ELAPSED}s" >&2

    # Report produced files
    BASENAME=$(basename "${AUDIO}")
    STEM="${BASENAME%.*}"
    ls -la "${OUTPUT_DIR}/${STEM}".* 2>/dev/null | awk '{print "  " $NF, "(" $5 " bytes)"}' >&2
else
    echo "error: mlx-whisper failed" >&2
    exit 2
fi
