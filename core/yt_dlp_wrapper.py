# core/yt_dlp_wrapper.py
from config import YT_DLP_PATH, FFMPEG_PATH, COOKIES_FILE, ARCHIVE_FILE, DEFAULT_FORMAT
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent

def build_common_args(folder, config):
    args = [
        "--ffmpeg-location", FFMPEG_PATH,
        "--js-runtimes", "node",
        "--download-archive", ARCHIVE_FILE,
        "--write-auto-sub", "--sub-lang", "en", "--convert-subs", "srt",
        "--write-thumbnail", "--convert-thumbnails", "jpg",
        "--no-embed-subs", "--no-mtime",
        "--merge-output-format", "mp4",
        "--ignore-errors",
        "--windows-filenames",
        "--no-overwrites",
        "--user-agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "--sleep-interval", "5",
        "--max-sleep-interval", "30",
        "--sleep-requests", "1.0",
    ]

    # Xử lý PO Token
    if config.get("pot_provider_enabled", False):
        print("🔑 Đang sử dụng PO Token...")
        # Plugin bgutil tự xử lý, chỉ cần extractor-args cơ bản
        args.extend(["--extractor-args", "youtubepot-bgutilscript:"])
    else:
        args.extend(["--cookies", COOKIES_FILE])

    return args

def build_txt_cmd(url, folder, index, config):
    args = build_common_args(folder, config)
    args.extend([
        "--format", DEFAULT_FORMAT,
        "--concurrent-fragments", "3",
        "-N", "3",
        "--retries", "10",
        "--fragment-retries", "10",
        "-o", f"{folder}/%(autonumber)03d - %(title).100s.%(ext)s"
    ])
    return [YT_DLP_PATH, url] + args

def build_channel_cmd(channel, start, end, folder, config):
    args = build_common_args(folder, config)
    args.extend([
        "--playlist-start", str(start),
        "--playlist-end", str(end),
        "--format", DEFAULT_FORMAT,
        "--concurrent-fragments", "2",
        "--retries", "infinite",
        "--fragment-retries", "infinite",
        "-o", f"{folder}/%(playlist_index)03d %(title).100s.%(ext)s"
    ])
    return [YT_DLP_PATH, f"{channel}/videos"] + args