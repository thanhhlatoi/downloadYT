 # downloaders/txt_downloader.py
from concurrent.futures import ThreadPoolExecutor, as_completed
from .base_downloader import BaseDownloader
from core.yt_dlp_wrapper import build_txt_cmd
from config import MAX_WORKERS

class TxtDownloader(BaseDownloader):
    def download(self, folder):
        from pathlib import Path
        link_file = Path(__file__).parent.parent / "links.txt"
        if not link_file.exists():
            self.logger.error("Không tìm thấy links.txt")
            return

        with open(link_file, encoding="utf-8") as f:
            urls = [l.strip() for l in f if l.strip() and not l.startswith("#")]

        self.total = len(urls)
        self.logger.info(f"Tải {self.total} video từ links.txt")

        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            futures = [
                executor.submit(self.run_command, build_txt_cmd(url, folder, i+1), f"[{i+1:03d}]")
                for i, url in enumerate(urls)
            ]
            for future in as_completed(futures):
                future.result()