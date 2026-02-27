 # config.py
YT_DLP_PATH = r"D:\youtube\Capcut\new\TAI VIDEO MOI NHAT - BAO GOM SUB\yt-dlp.exe"
FFMPEG_PATH = r"C:\ffmpeg\bin"
COOKIES_FILE = "cookies.txt"
ARCHIVE_FILE = "downloaded.txt"

DEFAULT_FORMAT = "(bestvideo[vcodec^=avc1][height<=480]/bestvideo[height<=480])+bestaudio[ext=m4a]/best"
DEFAULT_CONCURRENT_FRAGMENTS = "3"  # mặc định, có thể override
MAX_RETRIES_PER_VIDEO = 3
MAX_WORKERS = 4  # số video tải song song

# POT Provider settings
POT_PROVIDER_ENABLED = True  # Bật/tắt POT
POT_PROVIDER_TYPE = "plugin"  # "plugin" hoặc "server"
POT_SERVER_URL = "http://127.0.0.1:4416"  # Nếu dùng server mode

# Player clients mặc định (như checkbox trong ảnh)
DEFAULT_PLAYER_CLIENTS = ["default", "web-safari", "mweb"]