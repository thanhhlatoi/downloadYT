# core/yt_dlp_wrapper.py
from config import YT_DLP_PATH, FFMPEG_PATH, COOKIES_FILE, ARCHIVE_FILE
from pathlib import Path
import re

BASE_DIR = Path(__file__).parent.parent

def _detect_source(url: str) -> str:
    """Xác định nguồn video từ URL"""
    if re.search(r'youtube\.com|youtu\.be', url):
        return 'youtube'
    elif 'vimeo.com' in url:
        return 'vimeo'
    elif 'dailymotion.com' in url:
        return 'dailymotion'
    elif 'facebook.com' in url:
        return 'facebook'
    elif 'tiktok.com' in url:
        return 'tiktok'
    elif 'twitter.com' in url or 'x.com' in url:
        return 'twitter'
    else:
        return 'generic'

def _build_format_string(download_options: dict) -> str:
    """Xây dựng format string cho yt-dlp"""
    selected = download_options.get('format', 'best')
    want_video = download_options.get('video', True)
    audio_lang = download_options.get('audio_lang')

    # Nếu không tải video, chỉ lấy audio
    if not want_video:
        base = 'bestaudio/best'
    else:
        quality_map = {
            'best': 'bestvideo+bestaudio/best',
            '1080p': 'bestvideo[height<=1080]+bestaudio/best[height<=1080]',
            '720p': 'bestvideo[height<=720]+bestaudio/best[height<=720]',
            '480p': 'bestvideo[height<=480]+bestaudio/best[height<=480]',
            'audio only': 'bestaudio/best',
            'worst': 'worst'
        }
        base = quality_map.get(selected, 'best')

    # TODO: Thêm bộ lọc ngôn ngữ audio nếu cần (phức tạp hơn)
    return base

def build_common_args(folder: str, config: dict, download_options: dict = None, url: str = None):
    """
    Xây dựng danh sách arguments chung cho yt-dlp.
    
    Args:
        folder: Thư mục lưu file.
        config: Cấu hình từ file (chứa các đường dẫn, cài đặt mặc định).
        download_options: Các tùy chọn từ SettingsPanel (format, subtitle, v.v.).
        url: URL của video (dùng để phát hiện nguồn).
    """
    args = [
        "--ffmpeg-location", FFMPEG_PATH,
        "--js-runtimes", "node",
        "--download-archive", ARCHIVE_FILE,
        "--no-mtime",
        "--ignore-errors",
        "--windows-filenames",
        "--no-overwrites",
        # User-Agent mặc định (sẽ bị ghi đè nếu có trong options)
        "--user-agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "--sleep-interval", "5",
        "--max-sleep-interval", "30",
        "--sleep-requests", "1.0",
    ]

    if download_options:
        # 1. Xử lý User-Agent
        if download_options.get('user_agent'):
            # Xóa user-agent mặc định và thêm cái mới
            # (Cách đơn giản: thêm sau, yt-dlp sẽ dùng cái cuối cùng)
            args.extend(["--user-agent", download_options['user_agent']])

        # 2. Xử lý Subtitle
        if download_options.get('subtitle', False):
            sub_lang = download_options.get('subtitle_lang', 'en')
            args.extend(["--write-subs", "--sub-lang", sub_lang, "--convert-subs", "srt"])
        else:
            args.append("--no-write-subs")

        # 3. Xử lý Thumbnail
        if download_options.get('thumbnail', True):
            args.extend(["--write-thumbnail", "--convert-thumbnails", "jpg"])
        else:
            args.append("--no-write-thumbnail")

        # 4. Xử lý Format
        format_str = _build_format_string(download_options)
        args.extend(["--format", format_str])

        # 5. Xử lý PO Token
        if download_options.get("pot_enabled", False):
            print("🔑 Sử dụng PO Token...")
            args.extend(["--extractor-args", "youtubepot-bgutilhttp:"])  # Hoặc bgutilscript
        else:
            args.extend(["--cookies", COOKIES_FILE])

        # 6. Điều chỉnh số lượng fragment dựa trên chất lượng
        selected_fmt = download_options.get('format', 'best')
        if selected_fmt in ['1080p', '4k']:
            args.extend(["--concurrent-fragments", "4", "-N", "4"])
        elif selected_fmt in ['720p', '480p']:
            args.extend(["--concurrent-fragments", "3", "-N", "3"])
        else:
            args.extend(["--concurrent-fragments", "2", "-N", "2"])

        # 7. Xử lý giới hạn băng thông
        if download_options.get('bandwidth_limit'):
            args.extend(["--limit-rate", download_options['bandwidth_limit']])

    else:
        # Nếu không có options, dùng các giá trị mặc định từ config
        args.extend(["--format", config.get('DEFAULT_FORMAT', 'best')])
        args.extend(["--cookies", COOKIES_FILE])
        args.extend(["--concurrent-fragments", "3", "-N", "3"])

    # 8. Xử lý retries từ config
    retries = config.get('download_retries', 10)
    fragment_retries = config.get('fragment_retries', 10)
    args.extend([
        "--retries", str(retries),
        "--fragment-retries", str(fragment_retries),
        "--file-access-retries", str(retries),
        "--extractor-retries", str(retries)
    ])

    # 9. Xử lý đặc thù theo nguồn (nếu có URL)
    if url:
        source = _detect_source(url)
        if source == 'youtube':
            # Có thể thêm các tham số đặc biệt cho YouTube nếu cần
            # args.extend(["--extractor-args", "youtube:player_client=android"]) # Ví dụ
            pass

    return args

def build_txt_cmd(url: str, folder: str, index: int, config: dict, download_options: dict = None):
    """Xây dựng lệnh tải cho một URL đơn lẻ"""
    args = build_common_args(folder, config, download_options, url)
    # Tạo tên file có số thứ tự
    output_template = f"{folder}/%(autonumber)03d - %(title).100s.%(ext)s"
    args.extend(["-o", output_template])
    return [YT_DLP_PATH, url] + args

def build_channel_cmd(channel: str, start: int, end: int, folder: str, config: dict, download_options: dict = None):
    """Xây dựng lệnh tải cho một channel/playlist"""
    args = build_common_args(folder, config, download_options, channel)
    args.extend([
        "--playlist-start", str(start),
        "--playlist-end", str(end),
        "-o", f"{folder}/%(playlist_index)03d - %(title).100s.%(ext)s"
    ])
    # Channel thường cần ít luồng hơn để tránh bị chặn
    # Có thể ghi đè concurrent fragments ở đây nếu muốn
    return [YT_DLP_PATH, f"{channel}/videos"] + args