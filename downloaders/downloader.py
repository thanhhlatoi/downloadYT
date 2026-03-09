# downloaders/downloader.py
import os
import time
import threading
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from typing import List, Dict, Any, Optional, Callable

from .base_downloader import BaseDownloader
from .queue_manager import QueueManager, Priority
from core.yt_dlp_wrapper import build_txt_cmd, build_channel_cmd
from core.pot_provider import POTProviderManager
from config import load_config, save_config

class Downloader(BaseDownloader):
 
    def __init__(self, max_concurrent=3, use_queue_manager=True):
        super().__init__(max_retries=3, backoff_factor=2)
        self.config = load_config()
        self.pot_manager = None
        self.max_concurrent = max_concurrent
        self.use_queue_manager = use_queue_manager
        self.queue_manager = QueueManager(num_workers=max_concurrent) if use_queue_manager else None
        self.current_options = None
        self._active_downloads = {}
        self._lock = threading.Lock()
        self._bandwidth_limit = None  # bytes per second

    def set_options(self, options: dict):
        """Set download options from GUI"""
        self.current_options = options
        # Parse bandwidth limit if present
        limit = options.get('bandwidth_limit', 0)
        if limit and isinstance(limit, (int, float)) and limit > 0:
            self._bandwidth_limit = int(limit * 1024)  # convert KB/s to bytes/s

    def get_status(self) -> dict:
        """Return current status for GUI"""
        with self._lock:
            return {
                'total': self.total,
                'completed': self.completed,
                'failed': self.failed,
                'active': len(self._active_downloads),
                'active_details': list(self._active_downloads.values()),
                'queue_size': self.queue_manager.task_queue.qsize() if self.queue_manager else 0,
            }

    def initialize_pot(self) -> bool:
        """Initialize PO Token if enabled"""
        if not self.config.get("pot_provider_enabled", False):
            self.logger.info("ℹ️ PO Token disabled")
            return False
        if not self.pot_manager:
            self.pot_manager = POTProviderManager(self.config)
        healthy = self.pot_manager.check_health()
        if not healthy:
            self.logger.warning("⚠️ PO Token not available")
        return healthy

    def _build_cmd(self, url: str, folder: str, index: int) -> List[str]:
        """Build yt-dlp command with current options and bandwidth limit"""
        cmd = build_txt_cmd(url, folder, index, self.config, self.current_options)
        if self._bandwidth_limit:
            cmd.extend(['--limit-rate', f'{self._bandwidth_limit}'])
        return cmd

    def _download_task(self, url: str, folder: str, index: int, label: str,
                       progress_callback: Optional[Callable] = None) -> Dict[str, Any]:
        """Task to be executed by worker"""
        download_id = f"{index}_{time.time()}"
        with self._lock:
            self._active_downloads[download_id] = {
                'url': url,
                'index': index,
                'status': 'downloading',
                'start_time': time.time()
            }

        cmd = self._build_cmd(url, folder, index)
        success = self.run_command(cmd, label, progress_callback=progress_callback)

        with self._lock:
            if download_id in self._active_downloads:
                del self._active_downloads[download_id]

        return {
            'url': url,
            'index': index,
            'success': success,
            'label': label
        }

    def download_multiple(self, urls: List[str], folder: str, options: dict = None,
                          progress_callback: Optional[Callable] = None) -> List[Dict]:
        """
        Download multiple videos concurrently with priority support.
        Returns list of result dicts with keys: url, index, success, label, (error if failed)
        """
        if options:
            self.set_options(options)

        # Lấy start_stt từ options (do settings panel cung cấp)
        start_stt = 1
        if options and 'start_stt' in options:
            try:
                start_stt = int(options['start_stt'])
            except (ValueError, TypeError):
                start_stt = 1

        if self.current_options and self.current_options.get('pot_enabled'):
            self.initialize_pot()

        if not urls:
            self.logger.warning("No URLs provided")
            return []

        self.total = len(urls)
        self.completed = 0
        self.failed = 0
        self.logger.info(f"📥 Starting download of {self.total} videos, max concurrent={self.max_concurrent}")

        if self.use_queue_manager and self.queue_manager:
            # Use priority queue
            self.queue_manager.start()
            for i, url in enumerate(urls, 1):
                actual_index = start_stt + i - 1  # số thứ tự thực tế cho tên file
                priority = Priority.NORMAL
                if options and options.get('priority_mode') == 'short_first':
                    # Would need video length info; ignore for now
                    pass
                self.queue_manager.add_task(
                    f"video_{i}",
                    self._download_task,
                    url, folder, actual_index, f"[{actual_index:03d}]",
                    priority=priority,
                    progress_callback=progress_callback
                )
            self.queue_manager.wait_for_completion()
            raw_results = self.queue_manager.get_results()
            self.completed = self.queue_manager.completed
            self.failed = self.queue_manager.failed
            self.queue_manager.stop()

            # Chuyển đổi kết quả từ queue manager thành list dict
            results = []
            for status, task in raw_results:
                if status == 'success':
                    results.append(task.result)
                else:
                    # Tạo dict báo lỗi từ thông tin task
                    url = task.args[0] if len(task.args) > 0 else None
                    index = task.args[2] if len(task.args) > 2 else None
                    label = task.kwargs.get('label', f'[{index:03d}]')
                    results.append({
                        'url': url,
                        'index': index,
                        'success': False,
                        'label': label,
                        'error': task.error
                    })
            return results
        else:
            # Fallback to simple ThreadPoolExecutor
            with ThreadPoolExecutor(max_workers=self.max_concurrent) as executor:
                futures = []
                for i, url in enumerate(urls, 1):
                    actual_index = start_stt + i - 1
                    future = executor.submit(
                        self._download_task,
                        url, folder, actual_index, f"[{actual_index:03d}]",
                        progress_callback
                    )
                    futures.append(future)

                results = []
                for future in futures:
                    results.append(future.result())
                # completed/failed updated inside run_command via locks
                return results

    def download_single(self, url: str, folder: str, options: dict = None, index: int = 1) -> bool:
        """Download a single video"""
        result = self.download_multiple([url], folder, options)
        return result[0]['success'] if result else False

    def download_from_channel(self, channel: str, start: int, end: int, folder: str, options: dict = None) -> bool:
        """Download a range from a channel (uses single command, not concurrent)"""
        if options:
            self.set_options(options)
        if self.current_options and self.current_options.get('pot_enabled'):
            self.initialize_pot()

        self.total = end - start + 1
        cmd = build_channel_cmd(channel, start, end, folder, self.config, self.current_options)
        if self._bandwidth_limit:
            cmd.extend(['--limit-rate', f'{self._bandwidth_limit}'])
        success = self.run_command(cmd, "[Channel]")
        if success:
            self.completed = self.total
        else:
            self.failed = self.total
        return success

    def pause_all(self):
        """Pause all active downloads (requires yt-dlp's internal pause? Not straightforward)"""
        self.logger.warning("Pause not implemented at process level")

    def resume_all(self):
        """Resume paused downloads"""
        pass

    def cancel_all(self):
        """Cancel all downloads"""
        self.logger.info("🛑 Cancelling all downloads...")
        self.stop()  # set _stop_event từ BaseDownloader
        if self.queue_manager:
            self.queue_manager.stop(wait=False)
            # Xóa sạch queue để không xử lý task cũ
            self.queue_manager.clear()
    