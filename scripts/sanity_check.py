#!/usr/bin/env python3
"""
sanity_check.py — verify a transcript / subtitle sample actually belongs to
the video it claims to be from.

Background: Bilibili's ai_subtitle CDN occasionally returns a "wrong" subtitle
URL — same cid, different content. If we don't catch this before downstream
processing, the whole note ends up about a different video.

Strategy: extract a set of "keyword anchors" from the title + description +
any provided extra keywords, and check what fraction appear in the transcript
sample. Below threshold → FAIL.

Usage:
    python sanity_check.py \
        --transcript-sample "字幕前 500 字..." \
        --title "视频标题" \
        --description "视频简介..." \
        [--extra-keywords "更多,关键,词"]

    # Or read transcript from a file:
    python sanity_check.py \
        --transcript-file path/to/subtitle.txt \
        --title "..." \
        --description "..."

Exit code:
    0 — PASS
    2 — FAIL (caller should fall back to next subtitle source)
    1 — usage error

Stdout: PASS or FAIL followed by short explanation on the same line.
"""

import argparse
import re
import sys
import unicodedata
from pathlib import Path

# Tunables
MIN_KEYWORD_HIT_RATE = 0.12  # 12% 阈值：足以区分串号（命中率近 0）和短样本（命中率 15-30%）
MIN_ANCHORS = 5              # 标题+简介里至少要抽出这么多锚点；不够就放低门槛
MIN_ABSOLUTE_HITS = 2        # 即便锚点很多，至少要 2 个明确命中才算通过
SAMPLE_TRIM = 3000           # 看 transcript 的前 3000 字符
MAX_ANCHOR_LEN = 6           # CJK 锚点最长 6 字；超过就用 2-gram 滑窗切碎

# Stop words for both languages
ZH_STOP = set("的了和是在我有也不就都说一这那他她它")
EN_STOP = {
    "the", "a", "an", "and", "or", "but", "is", "are", "was", "were",
    "be", "been", "being", "have", "has", "had", "do", "does", "did",
    "will", "would", "should", "could", "may", "might", "must", "can",
    "this", "that", "these", "those", "i", "you", "he", "she", "it",
    "we", "they", "to", "of", "in", "on", "at", "by", "for", "with",
    "from", "as", "up", "about", "into", "through", "during", "before",
    "after", "above", "below", "between", "under",
}


def extract_anchors(text: str) -> set[str]:
    """Pull keyword-like anchors from text.

    Strategy:
    - English / mixed alphanumeric tokens (3+ chars) as-is
    - Model numbers / dimension tokens (M100, L9, 800V, 2560)
    - CJK runs: if short (2-MAX_ANCHOR_LEN), keep as-is; if longer, slice
      into 2-grams + 3-grams so we still get atomic terms like 李想 / 具身智能
      out of clumped strings like "理想汽车创始人李想做客".
    - Skip anchors that start/end with common Chinese particles.
    """
    anchors: set[str] = set()
    LEADING_TRAILING_STOPS = "的了和是在我有也不就都说一这那这些那些以也对呢吧啊"

    # CJK runs
    for m in re.finditer(r"[一-鿿]{2,}", text):
        s = m.group()
        if len(s) <= MAX_ANCHOR_LEN:
            # Short enough — keep as a single anchor (after trimming stops)
            stripped = s.strip(LEADING_TRAILING_STOPS)
            if len(stripped) >= 2 and not all(c in ZH_STOP for c in stripped):
                anchors.add(stripped)
        else:
            # Long run — slice into 2-grams and 3-grams for proper-noun catching
            for n in (2, 3):
                for i in range(len(s) - n + 1):
                    gram = s[i:i + n]
                    # Skip grams starting/ending with particle / containing only stops
                    if gram[0] in LEADING_TRAILING_STOPS or gram[-1] in LEADING_TRAILING_STOPS:
                        continue
                    if all(c in ZH_STOP for c in gram):
                        continue
                    anchors.add(gram)

    # English/alpha tokens (3+ chars), case-preserved
    for m in re.finditer(r"[A-Za-z][A-Za-z0-9]{2,}", text):
        s = m.group()
        if s.lower() not in EN_STOP:
            anchors.add(s)

    # Model-number style (M100, L9, 800V, 2560, GPT4...)
    for m in re.finditer(r"\b[A-Za-z]?\d{2,4}[A-Za-z]*\b", text):
        s = m.group()
        if len(s) >= 2:
            anchors.add(s)

    return anchors


def normalize(text: str) -> str:
    """NFKC + lower + collapse whitespace."""
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", text)).strip().lower()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--transcript-sample", help="字幕/转写前若干字符（直接传字符串）")
    ap.add_argument("--transcript-file", type=Path, help="转写文件路径，读前 SAMPLE_TRIM 字符")
    ap.add_argument("--title", required=True)
    ap.add_argument("--description", default="")
    ap.add_argument("--extra-keywords", default="", help="额外锚点，逗号分隔")
    args = ap.parse_args()

    # Load transcript sample
    if args.transcript_sample:
        sample = args.transcript_sample
    elif args.transcript_file:
        sample = args.transcript_file.read_text(encoding="utf-8", errors="replace")
    else:
        print("FAIL: 必须传 --transcript-sample 或 --transcript-file", file=sys.stderr)
        sys.exit(1)

    sample = sample[:SAMPLE_TRIM]
    sample_norm = normalize(sample)

    # Extract anchors from title + description + extra
    source_text = f"{args.title} {args.description} {args.extra_keywords.replace(',', ' ')}"
    anchors = extract_anchors(source_text)

    if not anchors:
        print("PASS: 无法从元信息抽出锚点（标题简介为空？），跳过校验")
        return

    # Drop tiny/noisy anchors
    anchors = {a for a in anchors if 2 <= len(a) <= 20}

    if len(anchors) < MIN_ANCHORS:
        # Too few anchors — loosen the bar
        threshold = 0.08
    else:
        threshold = MIN_KEYWORD_HIT_RATE

    # Count hits
    hits = sorted([a for a in anchors if normalize(a) in sample_norm])
    hit_rate = len(hits) / len(anchors) if anchors else 1.0

    # Pass if either: enough rate, OR enough absolute hits (covers small-sample case)
    passes_rate = hit_rate >= threshold
    passes_absolute = len(hits) >= MIN_ABSOLUTE_HITS and hit_rate > 0
    # Hard fail: zero hits in non-empty anchor set is almost certainly wrong-video
    hard_fail = len(hits) == 0 and len(anchors) >= MIN_ANCHORS

    if (passes_rate or passes_absolute) and not hard_fail:
        print(f"PASS: {len(hits)}/{len(anchors)} 锚点命中 ({hit_rate:.0%})，命中样例: {hits[:6]}")
        sys.exit(0)
    else:
        print(
            f"FAIL: 命中率 {hit_rate:.0%} 低于阈值 {threshold:.0%}（绝对命中 {len(hits)}/{len(anchors)}）。"
            f"命中: {hits[:5]} 未命中样例: {sorted(set(anchors) - set(hits))[:6]}",
            file=sys.stderr,
        )
        sys.exit(2)


if __name__ == "__main__":
    main()
