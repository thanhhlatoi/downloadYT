# downloaders/queue_manager.py
import queue
import threading
import time
import logging
from typing import Callable, Any

logger = logging.getLogger(__name__)

class QueueManager:
    """
    Quản lý hàng đợi và worker threads
    Có thể dùng riêng hoặc tích hợp vào Downloader
    """
    
    def __init__(self, num_workers: int = 3):
        self.num_workers = num_workers
        self.task_queue = queue.Queue()
        self.result_queue = queue.Queue()
        self.workers = []
        self.is_running = False
        self.task_count = 0
        self.completed = 0
        self.failed = 0
        
    def _worker(self, worker_id: int):
        """Worker thread xử lý task"""
        logger.info(f"👷 Worker-{worker_id} bắt đầu")
        
        while self.is_running:
            try:
                task = self.task_queue.get(timeout=1)
                if task is None:  # Signal dừng
                    break
                
                task_id, func, args, kwargs = task
                logger.info(f"Worker-{worker_id} xử lý task {task_id}")
                
                try:
                    result = func(*args, **kwargs)
                    self.result_queue.put({
                        'task_id': task_id,
                        'success': True,
                        'result': result
                    })
                    self.completed += 1
                except Exception as e:
                    logger.error(f"Worker-{worker_id} lỗi task {task_id}: {e}")
                    self.result_queue.put({
                        'task_id': task_id,
                        'success': False,
                        'error': str(e)
                    })
                    self.failed += 1
                
                self.task_queue.task_done()
                
            except queue.Empty:
                continue
        
        logger.info(f"👷 Worker-{worker_id} kết thúc")
    
    def start(self):
        """Khởi động tất cả workers"""
        self.is_running = True
        self.workers = []
        
        for i in range(self.num_workers):
            t = threading.Thread(target=self._worker, args=(i+1,), daemon=True)
            t.start()
            self.workers.append(t)
        
        logger.info(f"🚀 Đã khởi động {self.num_workers} workers")
    
    def stop(self, wait=True):
        """Dừng tất cả workers"""
        self.is_running = False
        
        # Thêm signal dừng cho mỗi worker
        for _ in self.workers:
            self.task_queue.put(None)
        
        if wait:
            for t in self.workers:
                t.join(timeout=5)
        
        self.workers.clear()
        logger.info("🛑 Đã dừng tất cả workers")
    
    def add_task(self, task_id: Any, func: Callable, *args, **kwargs):
        """Thêm task vào hàng đợi"""
        self.task_queue.put((task_id, func, args, kwargs))
        self.task_count += 1
        logger.info(f"➕ Đã thêm task {task_id} vào queue")
    
    def wait_for_completion(self):
        """Đợi tất cả tasks hoàn thành"""
        self.task_queue.join()
        logger.info(f"✅ Hoàn tất: {self.completed}/{self.task_count} thành công, {self.failed} thất bại")
    
    def get_results(self, timeout=None):
        """Lấy tất cả kết quả"""
        results = []
        while not self.result_queue.empty():
            try:
                results.append(self.result_queue.get(timeout=timeout))
            except queue.Empty:
                break
        return results