import sys
import subprocess
import threading
import os
import re
import json

PROGRESS_REGEX = re.compile(r"(\d{1,3}\.\d+)%")

def get_ffmpeg_path():
    # Works both in dev mode and PyInstaller EXE
    if getattr(sys, 'frozen', False):
        base = sys._MEIPASS
    else:
        base = os.path.dirname(__file__)
    return os.path.join(base, "ffmpeg")

def is_playlist(url):
    # Reliable fast check (handles video-in-playlist URLs)
    if "list=" in url:
        return True

    # Fallback metadata check
    cmd = [
        sys.executable,
        "-m", "yt_dlp",
        "--dump-single-json",
        "--skip-download",
        url
    ]

    try:
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10
        )
        data = json.loads(result.stdout)
        return "entries" in data
    except Exception:
        return False

def download(url, format_type, output_dir, playlist_mode, log_callback, progress_callback):
    def run():
        os.makedirs(output_dir, exist_ok=True)
        output_template = os.path.join(output_dir, "%(title)s.%(ext)s")

        base_cmd = [
            sys.executable, "-m", "yt_dlp",
            "--ffmpeg-location", get_ffmpeg_path(),
            "-o", output_template
        ]

        if playlist_mode == "single":
            base_cmd.append("--no-playlist")

        if format_type == "mp3":
            base_cmd += ["-x", "--audio-format", "mp3"]
        else:
            base_cmd += [
                "-f",
                "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b"
        ]
        base_cmd.append(url)

        process = subprocess.Popen(
            base_cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1
        )

        for line in process.stdout:
            log_callback(line.strip())

            match = PROGRESS_REGEX.search(line)
            if match:
                progress_callback(int(float(match.group(1))))

        progress_callback(100)

    threading.Thread(target=run, daemon=True).start()
