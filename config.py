# config.py
import json
from pathlib import Path

BASE_DIR = Path(__file__).parent

YT_DLP_PATH = r"E:\Tool\yt-dlp.exe"
FFMPEG_PATH = r"E:\Tool\ffmpeg\bin"
COOKIES_FILE = str(BASE_DIR / "cookies.txt")
ARCHIVE_FILE = str(BASE_DIR / "archive.txt")
DEFAULT_FORMAT = "best[height<=1080][ext=mp4]"
MAX_WORKERS = 2

POT_CONFIG = {
    "pot_provider_enabled": True,
    "pot_provider_type": "script",
    "pot_server_url": "http://127.0.0.1:4416",
    "pot_use_docker": False,
    "pot_provider_healthy": False,
}

CONFIG_FILE = BASE_DIR / "config.json"

def load_config():
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, encoding='utf-8') as f:
            config = json.load(f)
            return {**POT_CONFIG, **config}
    return POT_CONFIG.copy()

def save_config(config):
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2, ensure_ascii=False)