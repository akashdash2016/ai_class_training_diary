"""
AI Training Diary — Processing Pipeline
════════════════════════════════════════
Run with:  python run_pipeline.py

Options:
  python run_pipeline.py --stage 1          # run only Stage 1
  python run_pipeline.py --stage 1 2        # run Stages 1 and 2
  python run_pipeline.py --file video3.srt  # process one file only
  python run_pipeline.py --no-skip          # re-process even existing files
"""

from __future__ import annotations

import argparse
import logging
import sys
import time
from pathlib import Path

# ── make local imports work regardless of CWD ─────────────────
sys.path.insert(0, str(Path(__file__).parent))

from config.settings import (
    AI_CONFIG,
    API_CALL_DELAY_SECONDS,
    ENGLISH_SUMMARY,
    HINDI_CLEANED,
    HINDI_SUMMARY,
    PIPELINE_STAGES,
    RAW_TRANSCRIPTS,
    SKIP_EXISTING,
    TRAINING_DIARY,
)
from pipeline.ai_provider import get_provider
from pipeline.srt_cleaner import process_all_srt, srt_to_markdown
from pipeline.utils import get_next_video_number
from pipeline.youtube_service import YouTubeService
from pipeline.stages import (
    english_summary_to_diary,
    hindi_cleaned_to_summary,
    hindi_summary_to_english,
)

# ──────────────────────────────────────────────────────────────
# Logging setup
# ──────────────────────────────────────────────────────────────

LOG_DIR = Path(__file__).parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(LOG_DIR / "pipeline.log", encoding="utf-8"),
    ],
)
log = logging.getLogger(__name__)


# ──────────────────────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────────────────────

def _should_skip(path: Path, skip: bool) -> bool:
    if skip and path.exists():
        log.info(f"    ⏭  Skipping (exists): {path.name}")
        return True
    return False


def _banner(msg: str) -> None:
    log.info("─" * 60)
    log.info(f"  {msg}")
    log.info("─" * 60)


# ──────────────────────────────────────────────────────────────
# Per-stage runners
# ──────────────────────────────────────────────────────────────

def run_stage1(srt_files: list[Path], skip: bool) -> list[Path]:
    _banner("STAGE 1 — SRT → Hindi Cleaned Markdown")
    outputs = []
    for srt in srt_files:
        out = HINDI_CLEANED / (srt.stem + ".md")
        if _should_skip(out, skip):
            outputs.append(out)
            continue
        log.info(f"  ✂  Cleaning: {srt.name}")
        md = srt_to_markdown(srt, HINDI_CLEANED)
        log.info(f"     → {md.name}")
        outputs.append(md)
    log.info(f"Stage 1 complete. {len(outputs)} files processed.\n")
    return outputs


def run_stage2(
    provider, cleaned_files: list[Path], skip: bool, delay: int
) -> list[Path]:
    _banner("STAGE 2 — Hindi Cleaned → Hindi Summary (~800 words)")
    outputs = []
    for i, md in enumerate(cleaned_files, 1):
        out = HINDI_SUMMARY / md.name
        if _should_skip(out, skip):
            outputs.append(out)
            continue
        log.info(f"  🤖 [{i}/{len(cleaned_files)}] Summarizing (Hindi): {md.name}")
        result = hindi_cleaned_to_summary(provider, md, HINDI_SUMMARY)
        log.info(f"     → {result.name}")
        outputs.append(result)
        if i < len(cleaned_files):
            time.sleep(delay)
    log.info(f"Stage 2 complete. {len(outputs)} files processed.\n")
    return outputs


def run_stage3(
    provider, hindi_files: list[Path], skip: bool, delay: int
) -> list[Path]:
    _banner("STAGE 3 — Hindi Summary → English Summary (~800 words)")
    outputs = []
    for i, md in enumerate(hindi_files, 1):
        out = ENGLISH_SUMMARY / md.name
        if _should_skip(out, skip):
            outputs.append(out)
            continue
        log.info(f"  🤖 [{i}/{len(hindi_files)}] Translating → English: {md.name}")
        result = hindi_summary_to_english(provider, md, ENGLISH_SUMMARY)
        log.info(f"     → {result.name}")
        outputs.append(result)
        if i < len(hindi_files):
            time.sleep(delay)
    log.info(f"Stage 3 complete. {len(outputs)} files processed.\n")
    return outputs


def run_stage4(
    provider, english_files: list[Path], skip: bool, delay: int
) -> list[Path]:
    _banner("STAGE 4 — English Summary → Training Diary (~100 words)")
    outputs = []
    for i, md in enumerate(english_files, 1):
        out = TRAINING_DIARY / md.name
        if _should_skip(out, skip):
            outputs.append(out)
            continue
        log.info(f"  🤖 [{i}/{len(english_files)}] Writing diary entry: {md.name}")
        result = english_summary_to_diary(provider, md, TRAINING_DIARY)
        log.info(f"     → {result.name}")
        outputs.append(result)
        if i < len(english_files):
            time.sleep(delay)
    log.info(f"Stage 4 complete. {len(outputs)} files processed.\n")
    return outputs


# ──────────────────────────────────────────────────────────────
# Main orchestrator
# ──────────────────────────────────────────────────────────────

def main(
    stages_to_run: set[int] | None = None,
    single_file: str | None = None,
    youtube_url: str | None = None,
    skip: bool = SKIP_EXISTING,
) -> None:

    _banner("AI TRAINING DIARY PIPELINE — START")
    log.info(f"  Provider : {AI_CONFIG['provider']}  |  Model: {AI_CONFIG.get('model','')}")
    log.info(f"  Skip existing: {skip}")

    # Determine which SRT files to process
    if single_file:
        srt_path = RAW_TRANSCRIPTS / single_file
        if not srt_path.exists():
            log.error(f"File not found: {srt_path}")
            sys.exit(1)
        srt_files = [srt_path]
        log.info(f"  Single-file mode: {single_file}")
    elif youtube_url:
        log.info(f"  YouTube mode: {youtube_url}")
        try:
            service = YouTubeService(RAW_TRANSCRIPTS)
            transcripts = service.list_transcripts(youtube_url)

            print("\nAvailable transcripts:")
            for i, t in enumerate(transcripts):
                print(f"  [{i}] {t['language']} [{t['code']}] {'(Auto-generated)' if t['is_generated'] else ''}")

            idx = input("\nSelect transcript index (default 0): ").strip()
            idx = int(idx) if idx.isdigit() else 0

            next_num = get_next_video_number()
            target_filename = f"video{next_num}.srt"
            target_path = RAW_TRANSCRIPTS / target_filename

            log.info(f"  Downloading transcript to {target_filename}...")
            downloaded_path = service.download_as_srt(youtube_url, idx, target_path)
            srt_files = [downloaded_path]
            log.info(f"  Successfully downloaded: {downloaded_path.name}")
        except Exception as e:
            log.error(f"YouTube extraction failed: {e}")
            sys.exit(1)
    else:
        srt_files = sorted(RAW_TRANSCRIPTS.glob("*.srt"))
        if not srt_files:
            log.error(f"No .srt files found in {RAW_TRANSCRIPTS}")
            sys.exit(1)
        log.info(f"  Found {len(srt_files)} SRT files in {RAW_TRANSCRIPTS}")

    # Determine which stages are active
    active = stages_to_run or {
        s for s, enabled in {
            1: PIPELINE_STAGES["stage1_srt_to_cleaned"],
            2: PIPELINE_STAGES["stage2_cleaned_to_hindi"],
            3: PIPELINE_STAGES["stage3_hindi_to_english"],
            4: PIPELINE_STAGES["stage4_english_to_diary"],
        }.items() if enabled
    }

    # Lazy-load AI provider (only needed for stages 2–4)
    provider = None
    if active & {2, 3, 4}:
        log.info(f"\n  Loading AI provider: {AI_CONFIG['provider']}…")
        provider = get_provider(AI_CONFIG)
        log.info("  Provider ready.\n")

    delay = API_CALL_DELAY_SECONDS
    t_start = time.time()

    # ── Stage 1 ──────────────────────────────────────────────
    cleaned_files: list[Path] = []
    if 1 in active:
        cleaned_files = run_stage1(srt_files, skip)
    else:
        # Pick up existing cleaned files if stage 1 was skipped
        cleaned_files = sorted(HINDI_CLEANED.glob("*.md"))
        if single_file:
            stem = Path(single_file).stem
            cleaned_files = [f for f in cleaned_files if f.stem == stem]

    # ── Stage 2 ──────────────────────────────────────────────
    hindi_files: list[Path] = []
    if 2 in active and cleaned_files:
        hindi_files = run_stage2(provider, cleaned_files, skip, delay)
    else:
        hindi_files = sorted(HINDI_SUMMARY.glob("*.md"))
        if single_file:
            stem = Path(single_file).stem
            hindi_files = [f for f in hindi_files if f.stem == stem]

    # ── Stage 3 ──────────────────────────────────────────────
    english_files: list[Path] = []
    if 3 in active and hindi_files:
        english_files = run_stage3(provider, hindi_files, skip, delay)
    else:
        english_files = sorted(ENGLISH_SUMMARY.glob("*.md"))
        if single_file:
            stem = Path(single_file).stem
            english_files = [f for f in english_files if f.stem == stem]

    # ── Stage 4 ──────────────────────────────────────────────
    if 4 in active and english_files:
        run_stage4(provider, english_files, skip, delay)

    # ── Summary ──────────────────────────────────────────────
    elapsed = time.time() - t_start
    _banner(f"PIPELINE COMPLETE  ⏱  {elapsed/60:.1f} min")
    _print_file_counts()


def _print_file_counts() -> None:
    """Print a quick count of files in each output folder."""
    folders = {
        "hindi_cleaned":   HINDI_CLEANED,
        "hindi_summary":   HINDI_SUMMARY,
        "english_summary": ENGLISH_SUMMARY,
        "training_diary":  TRAINING_DIARY,
    }
    log.info("\n  Output file counts:")
    for name, folder in folders.items():
        count = len(list(folder.glob("*.md"))) if folder.exists() else 0
        log.info(f"    {name:<20} {count:>3} .md files")


# ──────────────────────────────────────────────────────────────
# CLI entry point
# ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="AI Training Diary — SRT Processing Pipeline"
    )
    parser.add_argument(
        "--stage",
        nargs="+",
        type=int,
        choices=[1, 2, 3, 4],
        help="Run only specific stage(s). E.g. --stage 1 2",
    )
    parser.add_argument(
        "--file",
        type=str,
        help="Process a single SRT file only. E.g. --file video3.srt",
    )
    parser.add_argument(
        "--url",
        type=str,
        help="YouTube URL to extract transcript from",
    )
    parser.add_argument(
        "--no-skip",
        action="store_true",
        help="Re-process files even if output already exists.",
    )

    args = parser.parse_args()

    main(
        stages_to_run=set(args.stage) if args.stage else None,
        single_file=args.file,
        youtube_url=args.url,
        skip=not args.no_skip,
    )
