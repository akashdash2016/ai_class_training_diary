import re
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import SRTFormatter

VIDEO_ID_RE = re.compile(r"^[A-Za-z0-9_-]{11}$")

def extract_video_id(url: str) -> str:
    """Parses YouTube URLs to extract the 11-character video ID."""
    parsed = urlparse(url)
    if parsed.netloc in {"youtu.be", "www.youtu.be"}:
        candidate = parsed.path.strip("/").split("/")[0]
    elif "youtube.com" in parsed.netloc:
        if parsed.path.startswith(("/shorts/", "/live/", "/embed/")):
            candidate = parsed.path.strip("/").split("/")[1]
        else:
            candidate = parse_qs(parsed.query).get("v", [""])[0]
    else:
        raise ValueError(f"Unsupported YouTube URL: {url}")

    if not VIDEO_ID_RE.match(candidate):
        raise ValueError(f"Could not parse video id from URL: {url}")
    return candidate

class YouTubeService:
    def __init__(self, raw_dir: Path):
        """
        :param raw_dir: The directory where downloaded SRTs should be saved
                         (e.g., RAW_TRANSCRIPTS)
        """
        self.raw_dir = raw_dir

    def list_transcripts(self, url: str) -> list[dict]:
        """
        Returns a list of available transcripts for the given URL.
        Each item contains: language, code, is_generated, and the transcript object.
        """
        video_id = extract_video_id(url)
        try:
            from youtube_transcript_api import YouTubeTranscriptApi
            api = YouTubeTranscriptApi()
            transcript_list = api.list(video_id)
            return [
                {
                    "language": t.language,
                    "code": t.language_code,
                    "is_generated": t.is_generated,
                    "transcript_obj": t,
                }
                for t in transcript_list
            ]
        except Exception as exc:
            raise RuntimeError(f"Could not list transcripts for video {video_id}: {exc}")

    def download_as_srt(self, url: str, transcript_index: int, target_path: Path) -> Path:
        """
        Downloads a specific transcript and saves it as an SRT file at target_path.
        """
        transcripts = self.list_transcripts(url)
        if transcript_index < 0 or transcript_index >= len(transcripts):
            raise IndexError("Invalid transcript selection index.")

        selected = transcripts[transcript_index]
        try:
            from youtube_transcript_api.formatters import SRTFormatter
            data = selected["transcript_obj"].fetch()
            srt_content = SRTFormatter().format_transcript(data)

            self.raw_dir.mkdir(parents=True, exist_ok=True)
            target_path.write_text(srt_content, encoding="utf-8")
            return target_path
        except Exception as exc:
            raise RuntimeError(f"Failed to download transcript: {exc}")
