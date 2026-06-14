"""
Stage 1: SRT → Hindi-Cleaned Markdown
Removes all timestamps and subtitle indices, outputs clean Markdown.
"""

import re
from pathlib import Path


def parse_srt(srt_path: Path) -> str:
    """
    Strips SRT timing blocks and merges subtitle fragments into
    continuous flowing paragraphs — exactly like the target output.

    SRT format per block:
        <index>
        HH:MM:SS,mmm --> HH:MM:SS,mmm
        <subtitle text line(s)>
        <blank line>

    Strategy:
        1. Parse each block individually to extract just the text lines.
        2. Collect all text fragments into one list.
        3. Join them with a single space so short subtitle fragments
           merge into natural flowing sentences/paragraphs.
        4. Re-wrap into paragraphs every ~15 sentences for readability.
    """
    content = srt_path.read_text(encoding="utf-8", errors="replace")

    # Remove BOM if present
    content = content.lstrip("\ufeff")

    # Split into individual SRT blocks (separated by blank lines)
    blocks = re.split(r"\n\s*\n", content.strip())

    fragments = []
    timestamp_re = re.compile(
        r"^\d{2}:\d{2}:\d{2},\d{3}\s*-->\s*\d{2}:\d{2}:\d{2},\d{3}"
    )

    for block in blocks:
        lines = block.strip().splitlines()
        text_lines = []
        for line in lines:
            line = line.strip()
            if not line:
                continue
            if re.match(r"^\d+$", line):          # subtitle index number
                continue
            if timestamp_re.match(line):           # timestamp line
                continue
            text_lines.append(line)

        if text_lines:
            # Join multi-line subtitles within the same block with a space
            fragment = " ".join(text_lines)
            fragments.append(fragment)

    # ── Join all fragments into one continuous text ────────────
    # Use a space between fragments so subtitle boundaries disappear.
    # SRT subtitles often cut mid-sentence, so joining with space is correct.
    full_text = " ".join(fragments)

    # ── Clean up common SRT artefacts ─────────────────────────
    # Remove HTML tags sometimes embedded in SRTs (e.g. <i>, <b>)
    full_text = re.sub(r"<[^>]+>", "", full_text)

    # Collapse multiple spaces
    full_text = re.sub(r" {2,}", " ", full_text)

    # ── Re-wrap into readable paragraphs ──────────────────────
    # Split on sentence-ending punctuation (।  ?  !  .) and group
    # every SENTENCES_PER_PARA sentences into one paragraph.
    SENTENCES_PER_PARA = 12

    # Sentence splitter that keeps the delimiter attached
    sentence_re = re.compile(r"(?<=[।?!.।])\s+")
    sentences = [s.strip() for s in sentence_re.split(full_text) if s.strip()]

    paragraphs = []
    for i in range(0, len(sentences), SENTENCES_PER_PARA):
        chunk = sentences[i : i + SENTENCES_PER_PARA]
        paragraphs.append(" ".join(chunk))

    # If no sentence boundaries found (e.g. pure Hindi without punctuation),
    # fall back to the full joined text as a single paragraph
    if not paragraphs:
        paragraphs = [full_text]

    return "\n\n".join(paragraphs).strip()


def srt_to_markdown(srt_path: Path, output_dir: Path) -> Path:
    """
    Convert a single SRT file to a cleaned Markdown file.
    Returns the path to the output file.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    md_path = output_dir / (srt_path.stem + ".md")

    raw_text = parse_srt(srt_path)

    # Build minimal Markdown document
    title = srt_path.stem.replace("_", " ").title()
    md_content = f"# {title}\n\n{raw_text}\n"

    md_path.write_text(md_content, encoding="utf-8")
    return md_path


def process_all_srt(raw_dir: Path, cleaned_dir: Path) -> list[Path]:
    """
    Batch-process every *.srt in raw_dir → cleaned_dir.
    Returns list of generated .md paths.
    """
    srt_files = sorted(raw_dir.glob("*.srt"))
    if not srt_files:
        raise FileNotFoundError(f"No .srt files found in {raw_dir}")

    outputs = []
    for srt_file in srt_files:
        md_path = srt_to_markdown(srt_file, cleaned_dir)
        outputs.append(md_path)

    return outputs
