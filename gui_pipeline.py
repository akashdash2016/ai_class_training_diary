import re
import shutil
import threading
import logging
import sys
from pathlib import Path
from datetime import datetime

import customtkinter as ctk
from tkinterdnd2 import TkinterDnD, DND_FILES

# ── Make local imports work ────────────────────────────────────────
sys.path.insert(0, str(Path(__file__).parent))

from config.settings import (
    AI_CONFIG,
    RAW_TRANSCRIPTS,
    HINDI_CLEANED,
    HINDI_SUMMARY,
    ENGLISH_SUMMARY,
    TRAINING_DIARY,
)
from pipeline.ai_provider import get_provider
from pipeline.srt_cleaner import srt_to_markdown
from pipeline.youtube_service import YouTubeService
from pipeline.utils import get_next_video_number
from pipeline.stages import (
    hindi_cleaned_to_summary,
    hindi_summary_to_english,
    english_summary_to_diary,
)

# ──────────────────────────────────────────────────────────────────
# Logging setup
# ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger("GUI_Pipeline")

# ──────────────────────────────────────────────────────────────────
# Logic Components
# ──────────────────────────────────────────────────────────────────

from pipeline.utils import get_next_video_number

def process_single_file(input_path: Path, provider, update_callback):
    """Orchestrates the 4-stage pipeline for a single file."""
    try:
        # 1. Auto-Naming & Setup
        # If the file is already named 'videoN.srt', use it as is. Otherwise, rename it.
        if re.search(r"^video\d+\.srt$", input_path.name, re.IGNORECASE):
            target_path = input_path
            target_filename = input_path.name
        else:
            next_num = get_next_video_number()
            target_filename = f"video{next_num}.srt"
            target_path = RAW_TRANSCRIPTS / target_filename

            update_callback(f"🚀 Preparing: {input_path.name} → {target_filename}")
            shutil.copy(input_path, target_path)

        # Stage 1: SRT -> Cleaned MD
        update_callback("✂️ Stage 1: Cleaning SRT...")
        cleaned_md = srt_to_markdown(target_path, HINDI_CLEANED)
        update_callback(f"✅ Cleaned: {cleaned_md.name}")

        # Stage 2: Cleaned -> Hindi Summary
        update_callback("🤖 Stage 2: Summarizing (Hindi)...")
        hindi_sum_md = hindi_cleaned_to_summary(provider, cleaned_md, HINDI_SUMMARY)
        update_callback(f"✅ Summarized (HI): {hindi_sum_md.name}")

        # Stage 3: Hindi Summary -> English Summary
        update_callback("🤖 Stage 3: Translating to English...")
        eng_sum_md = hindi_summary_to_english(provider, hindi_sum_md, ENGLISH_SUMMARY)
        update_callback(f"✅ Translated (EN): {eng_sum_md.name}")

        # Stage 4: English Summary -> Diary
        update_callback("✍️ Stage 4: Writing Diary Entry...")
        diary_md = english_summary_to_diary(provider, eng_sum_md, TRAINING_DIARY)
        update_callback(f"✅ Diary Entry Ready: {diary_md.name}")

        # Final Output
        final_text = diary_md.read_text(encoding="utf-8")
        return True, final_text

    except Exception as e:
        logger.error(f"Pipeline Error: {e}")
        return False, str(e)

# ──────────────────────────────────────────────────────────────────
# GUI Implementation
# ──────────────────────────────────────────────────────────────────

class TranscriptSelectionDialog(ctk.CTkToplevel):
    def __init__(self, parent, transcripts):
        super().__init__(parent)
        self.title("Select Transcript")
        self.geometry("500x400")
        self.result = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.label = ctk.CTkLabel(self, text="Available transcripts found. Please select one:", font=ctk.CTkFont(size=14))
        self.label.grid(row=0, column=0, padx=20, pady=(20, 10))

        self.scroll_frame = ctk.CTkScrollableFrame(self)
        self.scroll_frame.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")

        self.transcript_options = []
        for i, t in enumerate(transcripts):
            gen_text = " (Auto-generated)" if t["is_generated"] else ""
            btn = ctk.CTkButton(
                self.scroll_frame,
                text=f"{i}: {t['language']} [{t['code']}]{gen_text}",
                command=lambda idx=i: self._select(idx)
            )
            btn.pack(fill="x", pady=5, padx=10)
            self.transcript_options.append(btn)

        self.btn_cancel = ctk.CTkButton(self, text="Cancel", command=self.destroy, fg_color="transparent", border_width=1)
        self.btn_cancel.grid(row=2, column=0, padx=20, pady=20)

    def _select(self, index):
        self.result = index
        self.destroy()

class AIPipelineGUI(ctk.CTk):
    def __init__(self):
        super().__init__()
        # Enable DnD capabilities on the CTk window
        self.TkdndVersion = TkinterDnD._require(self)

        self.title("AI Training Diary Pipeline")
        self.geometry("900x700")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.selected_files = []
        self.provider = None

        self._setup_ui()

    def _setup_ui(self):
        # Main container
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # --- Header ---
        self.header = ctk.CTkLabel(
            self, text="AI Training Diary Pipeline",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        self.header.grid(row=0, column=0, padx=20, pady=(20, 10))

        # --- Input Area ---
        self.input_frame = ctk.CTkFrame(self)
        self.input_frame.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        self.input_frame.grid_columnconfigure(0, weight=1)
        # We don't set weight=1 for row 0 anymore to prevent it from stretching

        # YouTube URL Input
        self.yt_label = ctk.CTkLabel(
            self.input_frame,
            text="YouTube Video URL:",
            font=ctk.CTkFont(size=13, weight="bold")
        )
        self.yt_label.grid(row=0, column=0, padx=20, pady=(20, 0), sticky="w")

        self.yt_frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")
        self.yt_frame.grid(row=1, column=0, padx=20, pady=(5, 15), sticky="ew")
        self.yt_frame.grid_columnconfigure(0, weight=1)

        self.url_entry = ctk.CTkEntry(self.yt_frame, placeholder_text="Enter YouTube URL (e.g. https://www.youtube.com/watch?v=...)")
        self.url_entry.grid(row=0, column=0, padx=(0, 10), sticky="ew")

        self.btn_fetch = ctk.CTkButton(self.yt_frame, text="Fetch Transcripts", command=self._fetch_transcripts)
        self.btn_fetch.grid(row=0, column=1)

        # Drop Zone
        self.drop_label = ctk.CTkLabel(
            self.input_frame,
            text="Drag & Drop .srt files here\nor click 'Choose Files'",
            font=ctk.CTkFont(size=14),
            fg_color="#2B2B2B",
            corner_radius=10
        )
        self.drop_label.grid(row=2, column=0, padx=20, pady=20, sticky="nsew")

        # Register DnD
        self.drop_label.drop_target_register(DND_FILES)
        self.drop_label.dnd_bind('<<Drop>>', self._on_drop)

        # Buttons
        self.btn_frame = ctk.CTkFrame(self.input_frame, fg_color="transparent")
        self.btn_frame.grid(row=1, column=0, pady=(0, 20))

        self.btn_choose = ctk.CTkButton(self.btn_frame, text="Choose Files", command=self._choose_files)
        self.btn_choose.pack(side="left", padx=10)

        self.btn_process = ctk.CTkButton(
            self.btn_frame, text="Start Processing",
            command=self._start_processing,
            fg_color="#1f6aa5", hover_color="#144870"
        )
        self.btn_process.pack(side="left", padx=10)

        self.btn_clear = ctk.CTkButton(self.btn_frame, text="Clear", command=self._clear_files, fg_color="transparent", border_width=1)
        self.btn_clear.pack(side="left", padx=10)

        # --- Progress & Logs ---
        self.log_frame = ctk.CTkFrame(self)
        self.log_frame.grid(row=2, column=0, padx=20, pady=20, sticky="nsew")
        self.log_frame.grid_columnconfigure(0, weight=1)

        self.progress_bar = ctk.CTkProgressBar(self.log_frame)
        self.progress_bar.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="ew")
        self.progress_bar.set(0)

        self.log_text = ctk.CTkTextbox(
            self.log_frame, height=200, font=ctk.CTkFont(family="Consolas", size=12)
        )
        self.log_text.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.log_text.configure(state="disabled")

        # --- Final Output Display ---
        self.output_label = ctk.CTkLabel(self, text="Final Diary Entry:", font=ctk.CTkFont(weight="bold"))
        self.output_label.grid(row=3, column=0, padx=20, pady=(10, 0), sticky="w")

        self.result_text = ctk.CTkTextbox(self, height=150, font=ctk.CTkFont(size=13))
        self.result_text.grid(row=4, column=0, padx=20, pady=(5, 20), sticky="nsew")
        self.result_text.configure(state="disabled")

    # ──────────────────────────────────────────────────────────────────
    # Event Handlers
    # ──────────────────────────────────────────────────────────────────

    def _on_drop(self, event):
        # Handle paths with curly braces (common in tkinterdnd2)
        files = self._parse_dnd_files(event.data)
        self._add_files(files)

    def _parse_dnd_files(self, data):
        # tkinterdnd2 sometimes returns paths wrapped in {} if they have spaces
        import shlex
        return shlex.split(data)

    def _choose_files(self):
        from tkinter import filedialog
        files = filedialog.askopenfilenames(filetypes=[("SRT files", "*.srt")])
        if files:
            self._add_files(files)

    def _add_files(self, files):
        for f in files:
            if f.lower().endswith(".srt") and f not in self.selected_files:
                self.selected_files.append(f)

        self.drop_label.configure(text=f"Selected {len(self.selected_files)} files\nReady to process")
        self._log(f"Added {len(files)} file(s). Total selected: {len(self.selected_files)}")

    def _clear_files(self):
        self.selected_files = []
        self.drop_label.configure(text="Drag & Drop .srt files here\nor click 'Choose Files'")
        self.result_text.configure(state="normal")
        self.result_text.delete("1.0", "end")
        self.result_text.configure(state="disabled")
        self._log("Cleared selected files.")

    def _fetch_transcripts(self):
        url = self.url_entry.get().strip()
        if not url:
            self._log("❌ Please enter a YouTube URL!")
            return

        self._log(f"🔍 Fetching transcripts for: {url}...")
        self.btn_fetch.configure(state="disabled")

        def worker():
            try:
                service = YouTubeService(RAW_TRANSCRIPTS)
                transcripts = service.list_transcripts(url)
                self.after(0, self._show_transcript_dialog, url, transcripts)
            except Exception as e:
                self.after(0, lambda: self._log(f"❌ Error: {e}"))
                self.after(0, lambda: self.btn_fetch.configure(state="normal"))

        threading.Thread(target=worker, daemon=True).start()

    def _show_transcript_dialog(self, url, transcripts):
        self.btn_fetch.configure(state="normal")
        if not transcripts:
            self._log("❌ No transcripts available for this video.")
            return

        self._log(f"✅ Found {len(transcripts)} transcripts. Opening selection dialog...")
        dialog = TranscriptSelectionDialog(self, transcripts)
        self.wait_window(dialog)

        if dialog.result is not None:
            self._on_transcript_selected(url, dialog.result)

    def _on_transcript_selected(self, url, index):
        self._log(f"📥 Downloading selected transcript (index {index})...")

        def worker():
            try:
                service = YouTubeService(RAW_TRANSCRIPTS)
                next_num = get_next_video_number()
                target_filename = f"video{next_num}.srt"
                target_path = RAW_TRANSCRIPTS / target_filename

                srt_path = service.download_as_srt(url, index, target_path)
                self.after(0, lambda: self._add_files([str(srt_path)]))
                self.after(0, lambda: self._log(f"✅ Downloaded to {target_filename}"))
                self.after(0, self._start_processing)
            except Exception as e:
                self.after(0, lambda: self._log(f"❌ Download failed: {e}"))

        threading.Thread(target=worker, daemon=True).start()

    def _log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        full_msg = f"[{timestamp}] {message}\n"

        # Update GUI
        self.log_text.configure(state="normal")
        self.log_text.insert("end", full_msg)
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

        # Update Terminal
        logger.info(message)

    def _start_processing(self):
        if not self.selected_files:
            self._log("❌ No files selected!")
            return

        self.btn_process.configure(state="disabled")
        self.btn_choose.configure(state="disabled")
        self.progress_bar.set(0)

        # Start background thread
        threading.Thread(target=self._processing_thread, daemon=True).start()

    def _processing_thread(self):
        # Initialize provider once
        self.provider = get_provider(AI_CONFIG)

        total = len(self.selected_files)

        for i, file_path in enumerate(self.selected_files, 1):
            self._log(f"--- Processing File {i}/{total}: {Path(file_path).name} ---")

            success, result = process_single_file(Path(file_path), self.provider, self._log)

            if success:
                self._log(f"✨ Successfully processed {Path(file_path).name}")
                # Show the final result in the GUI
                self.after(0, self._update_result_area, result)
            else:
                self._log(f"❌ Error processing {Path(file_path).name}: {result}")

            self.after(0, self._update_progress, i / total)

        self._log("🏁 All files processed!")
        self.after(0, self._reset_buttons)

    def _update_progress(self, value):
        self.progress_bar.set(value)

    def _update_result_area(self, text):
        self.result_text.configure(state="normal")
        self.result_text.delete("1.0", "end")
        self.result_text.insert("end", text)
        self.result_text.configure(state="disabled")

    def _reset_buttons(self):
        self.btn_process.configure(state="normal")
        self.btn_choose.configure(state="normal")

if __name__ == "__main__":
    app = AIPipelineGUI()
    app.mainloop()
