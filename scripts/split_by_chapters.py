#!/usr/bin/env python3
"""
split_by_chapters.py — split a Whisper/yt-dlp JSON transcript into per-chapter
text files according to a list of chapter boundaries (start/end seconds).

Why: Whisper's natural segmentation drifts on long audio. The platform's
human-curated chapters (B 站 view_points / YouTube chapters) are the authority.
This script bins Whisper segments by their `start` time into chapter buckets.

Usage:
    python split_by_chapters.py \
        --transcript path/to/whisper-output.json \
        --chapters path/to/chapters.json \
        --output-dir path/to/output/chapters/

Input formats:
    --transcript: Whisper/mlx-whisper JSON output. Expected to have:
        { "segments": [ { "start": 0.0, "end": 2.3, "text": "..." }, ... ] }

    --chapters: JSON array, each item with start_seconds, end_seconds, title:
        [
          {"start": 0, "end": 1039, "title": "学AI是当下最重要的"},
          {"start": 1039, "end": 2187, "title": "聊聊具身智能"},
          ...
        ]
        (B站 view_points 用 from/to，YouTube chapters 用 start_time/end_time；
         调用方应预处理成统一格式)

Output:
    For each chapter, writes <output-dir>/ch{NN}-{slug}.txt with:
        # Chapter N: <title> (XXs-YYs, MMmin)
        <line per segment text, deduped consecutive duplicates>

    Also writes <output-dir>/_summary.json with chapter metadata + segment counts.

Exit codes:
    0 — success
    1 — usage / file errors
"""

import argparse
import json
import re
import sys
from pathlib import Path


def slugify(text: str, max_len: int = 30) -> str:
    """Make a filesystem-safe slug from CJK + ASCII text."""
    # Keep CJK and alphanumerics, replace others with -
    cleaned = re.sub(r"[^\w一-鿿]+", "-", text, flags=re.UNICODE).strip("-")
    return cleaned[:max_len] or "chapter"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--transcript", type=Path, required=True)
    ap.add_argument("--chapters", type=Path, required=True)
    ap.add_argument("--output-dir", type=Path, required=True)
    args = ap.parse_args()

    if not args.transcript.exists():
        print(f"error: transcript not found: {args.transcript}", file=sys.stderr)
        sys.exit(1)
    if not args.chapters.exists():
        print(f"error: chapters not found: {args.chapters}", file=sys.stderr)
        sys.exit(1)

    transcript = json.loads(args.transcript.read_text(encoding="utf-8"))
    chapters = json.loads(args.chapters.read_text(encoding="utf-8"))

    segments = transcript.get("segments", [])
    if not segments:
        print("error: transcript has no segments", file=sys.stderr)
        sys.exit(1)

    args.output_dir.mkdir(parents=True, exist_ok=True)

    summary = []
    total_segs = 0
    for i, chap in enumerate(chapters, 1):
        start = float(chap.get("start", chap.get("start_seconds", chap.get("from", 0))))
        end = float(chap.get("end", chap.get("end_seconds", chap.get("to", 0))))
        title = chap.get("title", chap.get("content", f"chapter-{i}"))

        # Bin segments whose start falls in [start, end)
        bucket = [
            s for s in segments
            if start <= float(s.get("start", 0)) < end
        ]

        # Dedupe consecutive identical text (Whisper occasionally repeats on
        # silence / music)
        lines: list[str] = []
        prev = None
        for s in bucket:
            t = (s.get("text") or "").strip()
            if t and t != prev:
                lines.append(t)
                prev = t

        # Write per-chapter file
        slug = slugify(title)
        fn = args.output_dir / f"ch{i:02d}-{slug}.txt"
        header = f"# Chapter {i}: {title} ({int(start)}s-{int(end)}s, {int(end - start) // 60}min)\n\n"
        fn.write_text(header + "\n".join(lines), encoding="utf-8")

        summary.append({
            "chapter": i,
            "title": title,
            "start": start,
            "end": end,
            "duration_seconds": end - start,
            "segment_count": len(bucket),
            "char_count": sum(len(l) for l in lines),
            "file": fn.name,
        })
        total_segs += len(bucket)

    # Write summary
    (args.output_dir / "_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # Stdout report
    print(f"split {len(segments)} segments → {len(chapters)} chapters")
    print(f"binned {total_segs}/{len(segments)} segments ({total_segs / len(segments):.0%})")
    for s in summary:
        print(f"  ch{s['chapter']:02d} [{s['title']}] {s['segment_count']:4d} segs, {s['char_count']:6d} chars  -> {s['file']}")


if __name__ == "__main__":
    main()
