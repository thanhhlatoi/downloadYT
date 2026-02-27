# core/yt_dlp_wrapper.py (sửa lại hoàn chỉnh)

from config import YT_DLP_PATH, FFMPEG_PATH, COOKIES_FILE, ARCHIVE_FILE, DEFAULT_FORMAT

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
    ]

    # Nếu dùng POT → ưu tiên bỏ cookie
    if config.get("pot_provider_enabled", False):
        print("POT bật → không dùng cookie")
    else:
        args.extend(["--cookies", COOKIES_FILE])

    # Thêm extractor-args cho player clients và POT nếu có
    extractor_parts = []
    if config.get("player_clients"):
        clients = ",".join(config["player_clients"])
        extractor_parts.append(f"player_client={clients}")

    if config.get("pot_provider_enabled", False):
        if config.get("pot_provider_type") == "server":
            pot_url = config.get("pot_server_url", "http://127.0.0.1:4416")
            extractor_parts.append(f"pot_provider_url={pot_url}")
        # Plugin bgutil tự động, không cần thêm

    if extractor_parts:
        args.extend(["--extractor-args", f"youtube:{';'.join(extractor_parts)}"])

    return args

def build_txt_cmd(url, folder, index, config):
    args = build_common_args(folder, config)
    args.extend([
        "--format", DEFAULT_FORMAT,
        "--concurrent-fragments", "6",
        "-N", "6",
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
        "--concurrent-fragments", "3",
        "--retries", "infinite",
        "--fragment-retries", "infinite",
        "-o", f"{folder}/%(playlist_index)03d %(title).100s.%(ext)s"
    ])
    return [YT_DLP_PATH, f"{channel}/videos"] + args