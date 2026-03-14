# downloaders/base_downloader.py
import subprocess
import time
import threading
import logging
from typing import Optional, Callable
from datetime import datetime
import os

class BaseDownloader:
    """Base downloader with advanced retry and monitoring"""

    def __init__(self, max_retries=3, backoff_factor=2):
        self.logger = logging.getLogger(self.__class__.__name__)
        self.completed = 0
        self.failed = 0
        self.total = 0
        self._lock = threading.Lock()
        self.max_retries = max_retries
        self.backoff_factor = backoff_factor
        self._stop_event = threading.Event()

    def run_command(self, cmd, label="", retry_count=None, 
                    progress_callback: Optional[Callable[[str], None]] = None) -> bool:
        """
        Run a command with exponential backoff retry.
        Returns True if successful, False otherwise.
        """
        if retry_count is None:
            retry_count = self.max_retries

        for attempt in range(1, retry_count + 1):
            if self._stop_event.is_set():
                self.logger.warning(f"{label} ⏸️ Bị dừng bởi người dùng")
                return False

            self.logger.info(f"{label} Thử lần {attempt}/{retry_count}")
            start_time = time.time()
            try:
                # Kiểm tra file thực thi tồn tại
                if not os.path.exists(cmd[0]):
                    self.logger.error(f"{label} ❌ Không tìm thấy {cmd[0]}")
                    return False

                process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    universal_newlines=True,
                    bufsize=1,
                    creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
                )

                # Đọc output realtime (có thể dùng để cập nhật progress)
                for line in process.stdout:
                    if progress_callback:
                        progress_callback(line.strip())
                    # Có thể parse % progress ở đây nếu muốn

                process.wait()
                elapsed = time.time() - start_time

                if process.returncode == 0:
                    with self._lock:
                        self.completed += 1
                    self.logger.info(f"{label} ✅ Thành công ({elapsed:.1f}s) [{self.completed}/{self.total}]")
                    return True
                else:
                    # Phân tích lỗi
                    error_msg = f"Lỗi {process.returncode}"
                    self.logger.warning(f"{label} ⚠️ {error_msg}")

            except FileNotFoundError as e:
                self.logger.error(f"{label} 🔥 Không tìm thấy file: {e}")
                return False
            except Exception as e:
                self.logger.error(f"{label} 🔥 Lỗi: {e}")

            # Nếu còn lượt retry, đợi với exponential backoff
            if attempt < retry_count:
                wait_time = self.backoff_factor ** (attempt - 1) * 5  # 5, 10, 20, ...
                self.logger.info(f"{label} ⏳ Chờ {wait_time}s trước khi thử lại...")
                time.sleep(wait_time)

        with self._lock:
            self.failed += 1
        self.logger.error(f"{label} ❌ Thất bại sau {retry_count} lần")
        return False

    def stop(self):
        """Yêu cầu dừng tất cả tiến trình đang chạy"""
        self._stop_event.set()