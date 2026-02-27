# downloaders/base_downloader.py
import subprocess
import time
from threading import Lock
import logging

lock = Lock()

class BaseDownloader:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.completed = 0
        self.failed = 0
        self.total = 0

    def run_command(self, cmd, label=""):
        for attempt in range(1, 4):  # MAX_RETRIES = 3
            self.logger.info(f"{label} Thử lần {attempt}: {' '.join(cmd[:5])}...")
            try:
                result = subprocess.run(cmd, check=False, capture_output=True, text=True, encoding="utf-8")
                if result.returncode == 0:
                    with lock:
                        self.completed += 1
                    self.logger.info(f"{label} Hoàn tất ({self.completed}/{self.total})")
                    return True
                else:
                    self.logger.warning(f"{label} Lỗi lần {attempt}: {result.stderr[:300]}...")
            except Exception as e:
                self.logger.error(f"{label} Exception: {e}")
            time.sleep(5)
        with lock:
            self.failed += 1
        self.logger.error(f"{label} BỎ QUA SAU 3 LẦN THẤT BẠI")
        return False