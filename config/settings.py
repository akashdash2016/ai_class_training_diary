"""
Pipeline Configuration
═══════════════════════
Edit this file to:
  • Switch AI providers
  • Change model names
  • Adjust folder paths
"""

from pathlib import Path

# ──────────────────────────────────────────────────────────────
# PROJECT ROOT
# Set this to the absolute path of your AI-Training-Diary folder.
# Using Path(__file__).parent.parent means it auto-resolves to the
# folder containing this repo — adjust only if your layout differs.
# ──────────────────────────────────────────────────────────────

PROJECT_ROOT = Path(__file__).parent.parent

# Sub-folder layout (matches your captions/ structure)
CAPTIONS_DIR       = PROJECT_ROOT / "captions"
RAW_TRANSCRIPTS    = CAPTIONS_DIR / "raw_transcripts"
HINDI_CLEANED      = CAPTIONS_DIR / "hindi_cleaned"
HINDI_SUMMARY      = CAPTIONS_DIR / "hindi_summary"
ENGLISH_SUMMARY    = CAPTIONS_DIR / "english_summary"
TRAINING_DIARY     = CAPTIONS_DIR / "training_diary"

# ──────────────────────────────────────────────────────────────
# AI PROVIDER CONFIG
# Change "provider" to switch backends:
#   "ollama"   – local Llama (default, free, private)
#   "groq"     – Groq cloud (very fast, generous free tier)
#   "openai"   – OpenAI GPT-4o
#   "together" – Together AI
# ──────────────────────────────────────────────────────────────

AI_CONFIG = {
    # ── PRIMARY: Local Ollama ────────────────────────────────
    "provider": "ollama",
    "model":    "gemma4:31b-cloud",      # or "llama3.1:70b", "mistral", "gemma2"
    "base_url": "http://localhost:11434",

    # ── OPTION 2: Groq (uncomment + fill api_key to use) ────
    # "provider": "groq",
    # "api_key":  "gsk_YOUR_GROQ_KEY_HERE",
    # "base_url": "https://api.groq.com/openai/v1",
    # "model":    "llama-3.1-70b-versatile",

    # ── OPTION 3: OpenAI ────────────────────────────────────
    # "provider": "openai",
    # "api_key":  "sk-YOUR_OPENAI_KEY_HERE",
    # "base_url": "https://api.openai.com/v1",
    # "model":    "gpt-4o",

    # ── OPTION 4: Together AI ───────────────────────────────
    # "provider": "together",
    # "api_key":  "YOUR_TOGETHER_KEY_HERE",
    # "base_url": "https://api.together.xyz/v1",
    # "model":    "meta-llama/Llama-3-70b-chat-hf",

    # ── OPTION 5: Gemini (requires google-generativeai pkg) ─
    # "provider": "gemini",
    # "api_key":  "YOUR_GEMINI_KEY_HERE",
    # "model":    "gemini-1.5-pro",
}

# ──────────────────────────────────────────────────────────────
# PIPELINE CONTROL
# Set any stage to False to skip it (useful for re-runs)
# ──────────────────────────────────────────────────────────────

PIPELINE_STAGES = {
    "stage1_srt_to_cleaned":        True,
    "stage2_cleaned_to_hindi":      True,
    "stage3_hindi_to_english":      True,
    "stage4_english_to_diary":      True,
}

# If True, skip files whose output already exists (safe re-run mode)
SKIP_EXISTING = True

# Delay between API calls in seconds (be kind to rate limits)
API_CALL_DELAY_SECONDS = 2
