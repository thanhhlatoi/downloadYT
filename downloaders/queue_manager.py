# downloaders/queue_manager.py
import queue
import threading
import time
import logging
import json
import os  # Thêm import os nếu cần dùng cho persist
from typing import Callable, Any, Optional
from dataclasses import dataclass, asdict
from enum import IntEnum

logger = logging.getLogger(__name__)

class Priority(IntEnum):
    HIGH = 1
    NORMAL = 2
    LOW = 3

@dataclass
class Task:
    id: Any
    func: Callable
    args: tuple
    kwargs: dict
    priority: Priority = Priority.NORMAL
    retries: int = 0
    max_retries: int = 3
    status: str = "pending"  # pending, running, completed, failed
    result: Any = None
    error: str = None

class QueueManager:
    """
    Priority queue manager with persistence and retry.
    """
    def __init__(self, num_workers: int = 3, persist_path: Optional[str] = None):
        self.num_workers = num_workers
        self.persist_path = persist_path
        self.task_queue = queue.PriorityQueue()
        self.result_queue = queue.Queue()
        self.workers = []
        self.is_running = False
        self.task_count = 0
        self.completed = 0
        self.failed = 0
        self._lock = threading.Lock()
        self._tasks = {}  # task_id -> Task (for persistence)
        self._counter = 0  # Bộ đếm để tránh so sánh Task
        self._load_persisted()

    def _load_persisted(self):
        if self.persist_path and os.path.exists(self.persist_path):
            try:
                with open(self.persist_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for task_dict in data:
                        task = Task(**task_dict)
                        # Reconstruct function? This is tricky; better to not persist tasks with functions.
                        # Instead, persist only metadata and recreate tasks on restart.
            except:
                pass

    def _worker(self, worker_id: int):
        logger.info(f"👷 Worker-{worker_id} started")
        while self.is_running:
            try:
                # Lấy tuple (priority, counter, task) - counter giúp so sánh duy nhất
                priority, counter, task = self.task_queue.get(timeout=1)
                if task is None:  # tín hiệu dừng
                    break

                with self._lock:
                    task.status = "running"
                logger.info(f"Worker-{worker_id} processing task {task.id} (priority {priority})")

                try:
                    result = task.func(*task.args, **task.kwargs)
                    task.result = result
                    task.status = "completed"
                    with self._lock:
                        self.completed += 1
                    self.result_queue.put(('success', task))
                except Exception as e:
                    task.error = str(e)
                    if task.retries < task.max_retries:
                        task.retries += 1
                        task.status = "pending"
                        # Requeue với cùng priority, thêm counter mới
                        with self._lock:
                            self._counter += 1
                            new_counter = self._counter
                        self.task_queue.put((priority, new_counter, task))
                        logger.warning(f"Worker-{worker_id} task {task.id} failed, retry {task.retries}")
                    else:
                        task.status = "failed"
                        with self._lock:
                            self.failed += 1
                        self.result_queue.put(('failed', task))
                        logger.error(f"Worker-{worker_id} task {task.id} failed: {e}")

                self.task_queue.task_done()

            except queue.Empty:
                continue
        logger.info(f"👷 Worker-{worker_id} stopped")

    def start(self):
        self.is_running = True
        self.workers = []
        for i in range(self.num_workers):
            t = threading.Thread(target=self._worker, args=(i+1,), daemon=True)
            t.start()
            self.workers.append(t)
        logger.info(f"🚀 Started {self.num_workers} workers")

    def stop(self, wait=True):
        self.is_running = False
        for _ in self.workers:
            # Gửi tín hiệu dừng với tuple (0, 0, None) - ưu tiên thấp nhất
            self.task_queue.put((0, 0, None))
        if wait:
            for t in self.workers:
                t.join(timeout=5)
        self.workers.clear()
        logger.info("🛑 Workers stopped")

    def add_task(self, task_id: Any, func: Callable, *args, priority: Priority = Priority.NORMAL, **kwargs):
        with self._lock:
            self._counter += 1
            counter = self._counter
        task = Task(id=task_id, func=func, args=args, kwargs=kwargs, priority=priority)
        with self._lock:
            self._tasks[task_id] = task
            self.task_count += 1
        self.task_queue.put((priority.value, counter, task))
        logger.info(f"➕ Added task {task_id} with priority {priority.name}")

    def wait_for_completion(self):
        self.task_queue.join()
        logger.info(f"✅ All tasks completed: {self.completed}/{self.task_count} success, {self.failed} failed")

    def get_results(self, block=True, timeout=None):
        results = []
        while not self.result_queue.empty():
            try:
                results.append(self.result_queue.get(block=block, timeout=timeout))
            except queue.Empty:
                break
        return results
    def clear(self):
    # """Xóa tất cả task khỏi queue"""
        with self._lock:
            while not self.task_queue.empty():
                try:
                    self.task_queue.get_nowait()
                    self.task_queue.task_done()
                except queue.Empty:
                    break
        logger.info("🧹 Cleared all pending tasks")