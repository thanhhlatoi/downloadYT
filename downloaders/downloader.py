# downloaders/downloader.py
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import queue
import threading
import time
from .base_downloader import BaseDownloader
from core.yt_dlp_wrapper import build_txt_cmd, build_channel_cmd
from core.pot_provider import POTProviderManager
from config import load_config, save_config, MAX_WORKERS

class Downloader(BaseDownloader):
    """
    ALL-IN-ONE Downloader với Queue để quản lý tải
    """
    def __init__(self, max_concurrent=3):  # Mặc định tải 3 video cùng lúc
        super().__init__()
        self.config = load_config()
        self.pot_manager = None
        self.download_queue = queue.Queue()
        self.result_queue = queue.Queue()
        self.max_concurrent = max_concurrent
        self.active_threads = []
        self.is_running = False
        
    def initialize_pot(self):
        """Khởi tạo PO Token nếu được bật"""
        if not self.config.get("pot_provider_enabled", False):
            self.logger.info("ℹ️ PO Token không được bật")
            return False
        
        self.pot_manager = POTProviderManager(self.config)
        is_healthy = self.pot_manager.start()
        self.config["pot_provider_healthy"] = is_healthy
        save_config(self.config)
        
        if is_healthy:
            self.logger.info("✅ PO Token sẵn sàng")
        else:
            self.logger.warning("⚠️ PO Token không khả dụng")
        return is_healthy
    
    def _worker(self):
        """Worker thread xử lý các task trong queue"""
        while self.is_running:
            try:
                # Lấy task từ queue, timeout 1s để kiểm tra is_running
                task = self.download_queue.get(timeout=1)
                if task is None:  # Signal để dừng
                    break
                
                url, folder, index, label = task
                self.logger.info(f"📥 Worker bắt đầu: {label}")
                
                # Xây dựng lệnh và chạy
                cmd = build_txt_cmd(url, folder, index, self.config)
                success = self.run_command(cmd, label)
                
                # Đưa kết quả vào result_queue
                self.result_queue.put({
                    'url': url,
                    'index': index,
                    'success': success,
                    'label': label
                })
                
                self.download_queue.task_done()
                
            except queue.Empty:
                continue
            except Exception as e:
                self.logger.error(f"🔥 Lỗi worker: {e}")
    
    def start_workers(self):
        """Khởi động các worker threads"""
        self.is_running = True
        for i in range(self.max_concurrent):
            t = threading.Thread(target=self._worker, name=f"Worker-{i+1}", daemon=True)
            t.start()
            self.active_threads.append(t)
        self.logger.info(f"🚀 Đã khởi động {self.max_concurrent} workers")
    
    def stop_workers(self):
        """Dừng các worker threads"""
        self.is_running = False
        # Thêm None vào queue để báo hiệu dừng
        for _ in self.active_threads:
            self.download_queue.put(None)
        
        # Đợi các threads kết thúc
        for t in self.active_threads:
            t.join(timeout=2)
        
        self.active_threads.clear()
        self.logger.info("🛑 Đã dừng workers")
    
    def add_to_queue(self, url, folder, index):
        """Thêm video vào hàng đợi"""
        label = f"[{index:03d}]"
        self.download_queue.put((url, folder, index, label))
        self.total += 1
        self.logger.info(f"➕ Đã thêm vào hàng đợi: {label}")
    
    def wait_for_completion(self):
        """Đợi tất cả task hoàn thành và xử lý kết quả"""
        self.download_queue.join()
        
        # Xử lý kết quả
        while not self.result_queue.empty():
            result = self.result_queue.get()
            if result['success']:
                self.completed += 1
            else:
                self.failed += 1
        
        self.logger.info(f"📊 Kết quả: {self.completed}/{self.total} thành công, {self.failed} thất bại")
    
    def download_from_txt_with_queue(self, folder: str):
        """Tải từ file links.txt SỬ DỤNG QUEUE"""
        self.initialize_pot()
        self.total = 0
        self.completed = 0
        self.failed = 0
        
        link_file = Path(__file__).parent.parent / "links.txt"
        if not link_file.exists():
            self.logger.error("❌ Không tìm thấy links.txt")
            return
        
        # Đọc URLs
        with open(link_file, encoding="utf-8") as f:
            urls = [l.strip() for l in f if l.strip() and not l.startswith("#")]
        
        self.logger.info(f"📥 Chuẩn bị tải {len(urls)} video từ links.txt (tối đa {self.max_concurrent} video cùng lúc)")
        
        # Khởi động workers
        self.start_workers()
        
        # Thêm tất cả vào queue
        for i, url in enumerate(urls, 1):
            self.add_to_queue(url, folder, i)
        
        # Đợi hoàn thành
        self.wait_for_completion()
        self.stop_workers()
        
        self.logger.info(f"✅ Hoàn tất: {self.completed}/{self.total} thành công, {self.failed} thất bại")
    
    def download_from_txt(self, folder: str):
        """Tải từ file links.txt (cách cũ - không queue)"""
        self.initialize_pot()
        
        link_file = Path(__file__).parent.parent / "links.txt"
        if not link_file.exists():
            self.logger.error("❌ Không tìm thấy links.txt")
            return
        
        with open(link_file, encoding="utf-8") as f:
            urls = [l.strip() for l in f if l.strip() and not l.startswith("#")]
        
        self.total = len(urls)
        self.logger.info(f"📥 Tải {self.total} video từ links.txt (song song {MAX_WORKERS} luồng)")
        
        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            futures = []
            for i, url in enumerate(urls, 1):
                cmd = build_txt_cmd(url, folder, i, self.config)
                futures.append(executor.submit(self.run_command, cmd, f"[{i:03d}]"))
            
            for future in as_completed(futures):
                future.result()
        
        self.logger.info(f"✅ Hoàn tất: {self.completed}/{self.total} thành công, {self.failed} thất bại")
    
    def download_from_channel(self, folder: str, channel_link: str, start_num: int, end_num: int):
        """Tải từ kênh YouTube (giữ nguyên)"""
        self.initialize_pot()
        
        if start_num > end_num or start_num < 1:
            self.logger.error("❌ Range không hợp lệ (start phải <= end và > 0)")
            return
        
        self.total = end_num - start_num + 1
        self.logger.info(f"📥 Tải {self.total} video từ kênh {channel_link}")
        self.logger.info(f"📊 Range: {start_num} → {end_num}")
        
        cmd = build_channel_cmd(channel_link, start_num, end_num, folder, self.config)
        success = self.run_command(cmd, "[Channel]")
        
        if success:
            self.logger.info(f"✅ Hoàn tất channel: {self.completed}/{self.total}")
        else:
            self.logger.warning(f"⚠️ Channel có lỗi: {self.completed}/{self.total} thành công")
    
    def download_single(self, url: str, folder: str, index: int = 1):
        """Tải một video đơn lẻ"""
        self.initialize_pot()
        self.total = 1
        
        cmd = build_txt_cmd(url, folder, index, self.config)
        success = self.run_command(cmd, f"[{index:03d}]")
        
        if success:
            self.logger.info(f"✅ Hoàn tất tải video {index}")
            return True
        else:
            self.logger.error(f"❌ Thất bại khi tải video {index}")
            return False