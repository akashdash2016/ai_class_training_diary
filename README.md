# AI Training Diary — Processing Pipeline

Automated 4-stage pipeline that converts raw Hindi SRT transcripts into 
polished Training Diary entries.

```
raw_transcripts/   →   hindi_cleaned/   →   hindi_summary/   →   english_summary/   →   training_diary/
  video1.srt            video1.md            video1.md             video1.md               video1.md
  <!-- (22,000 words)        (clean text)         (~800 words, HI)      (~800 words, EN)        (~100 words) -->
```

---

## Quick Start

### 1. Place this folder next to your project

Your directory layout must be:

```
📁 AI-Training-Diary/           ← your existing project
    📁 captions/
        📁 raw_transcripts/     ← your 12 .srt files go here
        📁 hindi_cleaned/       ← auto-created
        📁 hindi_summary/       ← auto-created
        📁 english_summary/     ← auto-created
        📁 training_diary/      ← auto-created
📁 AI-Training-Diary-Pipeline/  ← this repo (place alongside)
    run_pipeline.py
    config/settings.py
    ...
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Start Ollama (default provider — free, local, private)

```bash
# Install Ollama from https://ollama.com if you haven't already
ollama serve                    # start the server (leave this terminal open)
ollama pull llama3.1:8b         # download the model (~5 GB, first time only)
```

### 4. Run the full pipeline

```bash
python run_pipeline.py
```

---

## Usage Options

```bash
# Full pipeline (all 12 files, all 4 stages)
python run_pipeline.py

# Run only Stage 1 (SRT cleaning — no AI needed, very fast)
python run_pipeline.py --stage 1

# Run Stages 2 and 3 only
python run_pipeline.py --stage 2 3

# Process a single file (great for testing)
python run_pipeline.py --file video1.srt

# Re-process everything, even if output files already exist
python run_pipeline.py --no-skip
```

---

## Switching AI Providers

Open `config/settings.py` and change the `AI_CONFIG` block:

### Ollama (default — local, free)
```python
AI_CONFIG = {
    "provider": "ollama",
    "model":    "llama3.1:8b",
    "base_url": "http://localhost:11434",
}
```

### Groq (cloud, very fast, generous free tier)
```python
AI_CONFIG = {
    "provider": "groq",
    "api_key":  "gsk_YOUR_KEY",
    "base_url": "https://api.groq.com/openai/v1",
    "model":    "llama-3.1-70b-versatile",
}
```

### OpenAI
```python
AI_CONFIG = {
    "provider": "openai",
    "api_key":  "sk-YOUR_KEY",
    "base_url": "https://api.openai.com/v1",
    "model":    "gpt-4o",
}
```

---

## File Structure

```
AI-Training-Diary-Pipeline/
├── run_pipeline.py          # main entry point — run this
├── requirements.txt
├── README.md
├── config/
│   └── settings.py          # ← edit this to configure paths & provider
├── pipeline/
│   ├── srt_cleaner.py       # Stage 1: SRT → Markdown (no AI)
│   ├── stages.py            # Stages 2-4: AI summarization & translation
│   └── ai_provider.py       # Provider abstraction (Ollama / cloud)
└── logs/
    └── pipeline.log         # auto-generated run logs
```

---

## Expected Runtime

| Provider          | Per file  | 12 files   |
|-------------------|-----------|------------|
| Ollama llama3.1:8b (CPU) | 15–40 min | 3–8 hrs |
| Ollama llama3.1:8b (GPU) | 3–8 min   | 36–96 min  |
| Groq (cloud)      | 1–3 min   | 12–36 min  |
| OpenAI GPT-4o     | 1–2 min   | 12–24 min  |

Stage 1 (SRT cleaning) takes under 1 second per file regardless of provider.

---

## Tips

- **First run**: test with `--file video1.srt` before processing all 12 files.
- **Resume safely**: the pipeline skips files whose output already exists. 
  If it stops midway, just re-run — it picks up where it left off.
- **Bigger context**: for the 22,000-word files, Ollama needs `num_ctx 32768` 
  or higher. The pipeline sets this automatically.
- **Logs**: check `logs/pipeline.log` for a complete run history.
# ai_class_training_diary
