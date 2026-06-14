"""
Stages 2–4: AI-powered processing
──────────────────────────────────
Stage 2: Hindi-Cleaned  →  Hindi-Summary     (~800 words)
Stage 3: Hindi-Summary  →  English-Summary   (~800 words)
Stage 4: English-Summary →  Training-Diary   (~100 words)
"""

from __future__ import annotations

import logging
from pathlib import Path

from .ai_provider import BaseProvider

logger = logging.getLogger(__name__)


# ──────────────────────────────────────────────────────────────
# System prompts
# ──────────────────────────────────────────────────────────────

HINDI_SUMMARY_SYSTEM = """
आप एक AI/ML शिक्षा विशेषज्ञ हैं जो तकनीकी प्रशिक्षण सत्रों का सारांश बनाने में माहिर हैं।

आपका काम:
- दिए गए हिंदी transcript का एक व्यापक सारांश **हिंदी में** लिखना है।
- सारांश लगभग 800 शब्दों का होना चाहिए।
- सभी तकनीकी शब्द (जैसे: Neural Network, Backpropagation, Transformer, LLM, API, 
  Tokenization, Fine-tuning, Embeddings, RAG, Attention Mechanism) को 
  **यथावत (original English में)** रखें — उनका अनुवाद न करें।
- मुख्य अवधारणाएँ, सिखाए गए concepts, और व्यावहारिक उदाहरण शामिल करें।
- Markdown formatting का उपयोग करें: headings, bullet points।
- केवल सारांश लिखें, कोई प्रस्तावना या अंत में टिप्पणी न दें।
""".strip()

ENGLISH_SUMMARY_SYSTEM = """
You are an expert AI/ML educator who specializes in translating and summarizing 
technical Hindi training sessions into clear English documentation.

Your task:
- Translate and summarize the provided Hindi summary into **English**.
- The output should be approximately 800 words.
- Preserve ALL technical terminology exactly as-is (e.g., Neural Network, 
  Backpropagation, Transformer, LLM, RAG, Fine-tuning, Tokenization).
- Maintain the original meaning, context, and pedagogical intent.
- Structure the output with Markdown: use headings and bullet points.
- Do not add any preamble or closing remarks — just the summary.
""".strip()

TRAINING_DIARY_SYSTEM = """
You are a personal learning coach helping someone document their AI/ML training journey.

Your task:
- Write a concise Training Diary entry in **English** based on the provided summary.
- Target length: exactly 100 words (±10 words is acceptable).
- Write in first-person, reflective style (e.g., "Today I learned…", "Key insight:…").
- Highlight the single most important concept or skill covered.
- Keep it human, personal, and motivating — like a real diary entry.
- Do NOT use Markdown formatting. Write plain flowing prose.
- Do not add any preamble or closing remarks.
""".strip()


# ──────────────────────────────────────────────────────────────
# Stage processors
# ──────────────────────────────────────────────────────────────

def _chunk_text(text: str, max_chars: int = 80_000) -> list[str]:
    """
    Split long text into chunks that fit within the model's context window.
    Splits on paragraph boundaries to avoid cutting mid-sentence.
    """
    if len(text) <= max_chars:
        return [text]

    chunks, current = [], []
    current_len = 0

    for para in text.split("\n\n"):
        para_len = len(para) + 2  # +2 for the \n\n
        if current_len + para_len > max_chars and current:
            chunks.append("\n\n".join(current))
            current, current_len = [], 0
        current.append(para)
        current_len += para_len

    if current:
        chunks.append("\n\n".join(current))

    return chunks


def _summarize_chunked(
    provider: BaseProvider,
    system_prompt: str,
    user_prefix: str,
    text: str,
    target_words: int,
) -> str:
    """
    If text fits in one call, summarize directly.
    If it's too long, summarize each chunk then merge.
    """
    chunks = _chunk_text(text)

    if len(chunks) == 1:
        user_prompt = f"{user_prefix}\n\n{text}"
        return provider.complete(system_prompt, user_prompt)

    # Multi-chunk: summarize each, then merge summaries
    logger.info(f"  Text split into {len(chunks)} chunks for processing…")
    partial_summaries = []
    for i, chunk in enumerate(chunks, 1):
        logger.info(f"  Processing chunk {i}/{len(chunks)}…")
        partial = provider.complete(
            system_prompt,
            f"{user_prefix} (Part {i} of {len(chunks)})\n\n{chunk}"
        )
        partial_summaries.append(partial)

    # Merge step
    merged_input = "\n\n---\n\n".join(partial_summaries)
    merge_prompt = (
        f"The following are partial summaries of a single document. "
        f"Merge them into one cohesive summary of approximately {target_words} words. "
        f"Remove any redundancy, keep all unique technical content.\n\n{merged_input}"
    )
    return provider.complete(system_prompt, merge_prompt)


def hindi_cleaned_to_summary(
    provider: BaseProvider, cleaned_path: Path, output_dir: Path
) -> Path:
    """Stage 2: Hindi cleaned MD → Hindi summary MD (~800 words)."""
    output_dir.mkdir(parents=True, exist_ok=True)
    out_path = output_dir / cleaned_path.name

    text = cleaned_path.read_text(encoding="utf-8")
    user_prefix = (
        "नीचे दिया गया transcript एक AI/ML training session का है। "
        "इसका ~800 शब्दों में हिंदी सारांश लिखें।"
    )

    summary = _summarize_chunked(provider, HINDI_SUMMARY_SYSTEM, user_prefix, text, 800)

    # Prepend a title
    title = cleaned_path.stem.replace("_", " ").title()
    out_path.write_text(f"# {title} — Hindi Summary\n\n{summary}\n", encoding="utf-8")
    return out_path


def hindi_summary_to_english(
    provider: BaseProvider, hindi_summary_path: Path, output_dir: Path
) -> Path:
    """Stage 3: Hindi summary MD → English summary MD (~800 words)."""
    output_dir.mkdir(parents=True, exist_ok=True)
    out_path = output_dir / hindi_summary_path.name

    text = hindi_summary_path.read_text(encoding="utf-8")
    user_prefix = (
        "Below is a Hindi summary of an AI/ML training session. "
        "Translate and summarize it into ~800 words of English."
    )

    summary = _summarize_chunked(
        provider, ENGLISH_SUMMARY_SYSTEM, user_prefix, text, 800
    )

    title = hindi_summary_path.stem.replace("_", " ").title()
    out_path.write_text(
        f"# {title} — English Summary\n\n{summary}\n", encoding="utf-8"
    )
    return out_path


def english_summary_to_diary(
    provider: BaseProvider, english_summary_path: Path, output_dir: Path
) -> Path:
    """Stage 4: English summary MD → Training Diary entry (~100 words)."""
    output_dir.mkdir(parents=True, exist_ok=True)
    out_path = output_dir / english_summary_path.name

    text = english_summary_path.read_text(encoding="utf-8")
    user_prompt = (
        "Below is an English summary of an AI/ML training session. "
        "Write a ~100-word personal Training Diary entry from it.\n\n"
        + text
    )

    entry = provider.complete(TRAINING_DIARY_SYSTEM, user_prompt)

    title = english_summary_path.stem.replace("_", " ").title()
    out_path.write_text(f"# {title} — Training Diary\n\n{entry}\n", encoding="utf-8")
    return out_path
