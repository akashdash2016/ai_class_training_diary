from pathlib import Path
import re
from config.settings import RAW_TRANSCRIPTS

def get_next_video_number() -> int:
    """Finds the highest video number in RAW_TRANSCRIPTS and returns next."""
    if not RAW_TRANSCRIPTS.exists():
        RAW_TRANSCRIPTS.mkdir(parents=True, exist_ok=True)
        return 1

    files = RAW_TRANSCRIPTS.glob("*.srt")
    numbers = []
    for f in files:
        match = re.search(r"video(\d+)", f.name, re.IGNORECASE)
        if match:
            numbers.append(int(match.group(1)))

    return max(numbers) + 1 if numbers else 1
