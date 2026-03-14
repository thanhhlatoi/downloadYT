# gui/main_window.py
"""
Class chính quản lý toàn bộ cửa sổ ứng dụng YouTube Downloader
Tất cả các component được ghép lại ở đây
"""

import tkinter as tk
from tkinter import messagebox
import threading
import queue
from datetime import datetime
from pathlib import Path
import sys

# Thêm thư mục gốc vào sys.path
current_dir = Path(__file__).parent
root_dir = current_dir.parent
sys.path.insert(0, str(root_dir))

from gui.styles import COLORS
from gui.components.header import HeaderFrame
from gui.components.url_input_section import UrlInputSection
from gui.components.settings_panel import SettingsPanel
from gui.components.video_table import VideoTable
from gui.components.log_panel import LogPanel

from core.pot_provider import POTProviderManager
from downloaders.downloader import Downloader
from config import load_config


class YouTubeDownloaderGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Youtube Downloader")
        self.root.geometry("1200x750")
        self.root.configure(bg=COLORS["bg"])

        # Load config
        self.config = load_config()

        # PO Token manager
        self.pot_manager = POTProviderManager(self.config)

        # Danh sách video (list of dict)
        self.video_list = []
        self._load_videos_from_file()

        # Log queue
        self.log_queue = queue.Queue()

        # Trạng thái tải
        self.is_downloading = False
        self.current_downloader = None

        # Callback references
        self._create_ui()
        self._start_background_tasks()

    def _load_videos_from_file(self):
        """Đọc danh sách từ links.txt"""
        link_file = root_dir / "links.txt"
        if link_file.exists():
            with open(link_file, encoding="utf-8") as f:
                for i, line in enumerate(f, 1):
                    url = line.strip()
                    if url and not url.startswith("#"):
                        self.video_list.append({
                            'id': i,
                            'stt': i,
                            'url': url,
                            'title': f'Video {i}',
                            'created_time': datetime.now().strftime('%d/%m/%Y %H:%M:%S'),
                            'video_status': 'Chờ xử lý',
                            'thumbnail': '',
                            'status': 'Chờ xử lý'
                        })

    def _create_ui(self):
        # ── Header ───────────────────────────────────────────────────────
        self.header = HeaderFrame(
            self.root,
            pot_status_callback=self._update_pot_status
        )
        self.header.pack(fill=tk.X, side=tk.TOP, padx=10, pady=(10, 0))

        # ── Main content ─────────────────────────────────────────────────
        main_frame = tk.Frame(self.root, bg=COLORS["bg"])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # Top section: Input + Settings
        top_section = tk.Frame(main_frame, bg=COLORS["bg"])
        top_section.pack(fill=tk.X, pady=(0, 15))

        # Left: URL input
        self.url_section = UrlInputSection(
            top_section,
            on_add_callback=self._on_add_videos
        )
        self.url_section.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))

        # Right: Settings
        self.settings_panel = SettingsPanel(
            top_section,
            config=self.config,
            on_download_callback=self._start_bulk_download
        )
        self.settings_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(8, 0))

        # ── Video Table ──────────────────────────────────────────────────
        self.video_table = VideoTable(
            main_frame,
            video_list_ref=self.video_list,
            on_download_single=self._download_single_video,
            on_edit_video=self._edit_video,
            on_delete_video=self._delete_video,
            on_sync_video=self._sync_video,
            on_delete_selected=self._delete_selected_videos
        )
        self.video_table.pack(fill=tk.BOTH, expand=True, pady=(0, 5))

        # ── Log Panel ────────────────────────────────────────────────────
        self.log_panel = LogPanel(
            main_frame,
            log_queue=self.log_queue
        )
        self.log_panel.pack(fill=tk.X, pady=(5, 0))

    # ── Background tasks ─────────────────────────────────────────────────
    def _start_background_tasks(self):
        self._process_log_queue()
        self._check_pot_status_periodically()

    def _process_log_queue(self):
        try:
            while True:
                msg = self.log_queue.get_nowait()
                self.log_panel.add_log(f"{datetime.now().strftime('%H:%M:%S')} - {msg}")
        except queue.Empty:
            pass
        self.root.after(100, self._process_log_queue)

    def _check_pot_status_periodically(self):
        online = self.pot_manager.check_health()
        self.header.update_pot_status(online)
        self.root.after(30000, self._check_pot_status_periodically)

    # ── Callbacks ────────────────────────────────────────────────────────
    def _update_pot_status(self, online: bool):
        self.header.update_pot_status(online)

    def _on_add_videos(self, text_content: str):
        urls = [line.strip() for line in text_content.split('\n') if line.strip()]
        valid_urls = [u for u in urls if 'youtube.com' in u or 'youtu.be' in u]

        if not valid_urls:
            messagebox.showwarning("Cảnh báo", "Không tìm thấy URL YouTube hợp lệ")
            return

        start_id = len(self.video_list) + 1
        new_videos = []
        for i, url in enumerate(valid_urls):
            vid = {
                'id': start_id + i,
                'stt': start_id + i,
                'url': url,
                'title': f'Video {start_id + i}',
                'created_time': datetime.now().strftime('%d/%m/%Y %H:%M:%S'),
                'video_status': 'Chờ xử lý',
                'thumbnail': '',
                'status': 'Chờ xử lý'
            }
            new_videos.append(vid)
            self.video_list.append(vid)

            # Ghi vào file
            with open(root_dir / "links.txt", 'a', encoding='utf-8') as f:
                f.write(f"{url}\n")

        self.video_table.refresh()
        self.log(f"Đã thêm {len(new_videos)} video vào danh sách")
        self.url_section.url_text.delete("1.0", tk.END)

    def _start_bulk_download(self):
        """Bắt đầu tải nhiều video được chọn"""
        # Nếu đang tải, hủy tác vụ cũ
        if self.current_downloader:
            self.log("🛑 Hủy tác vụ tải trước đó...")
            self.current_downloader.cancel_all()
            self.current_downloader = None
            # Không cần đợi, cứ tiếp tục

        selected = self.video_table.get_selected_videos()
        if not selected:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn ít nhất một video")
            return

        folder = self.settings_panel.path_entry.get().strip() or "./downloads"

        # Vô hiệu hóa nút download
        if hasattr(self.settings_panel, 'download_btn'):
            self.settings_panel.download_btn.config(state=tk.DISABLED)

        self.is_downloading = True
        self.current_downloader = Downloader()
        threading.Thread(
            target=self._download_thread,
            args=(selected, folder, self.current_downloader),
            daemon=True
        ).start()

    def _download_single_video(self, video):
        """Tải một video đơn lẻ"""
        # Nếu đang tải, hủy tác vụ cũ
        if self.current_downloader:
            self.log("🛑 Hủy tác vụ tải trước đó...")
            self.current_downloader.cancel_all()
            self.current_downloader = None

        folder = self.settings_panel.path_entry.get().strip() or "./downloads"

        if hasattr(self.settings_panel, 'download_btn'):
            self.settings_panel.download_btn.config(state=tk.DISABLED)

        self.is_downloading = True
        self.current_downloader = Downloader()
        threading.Thread(
            target=self._download_thread,
            args=([video], folder, self.current_downloader),
            daemon=True
        ).start()

    def _download_thread(self, videos, folder, downloader):
        """Thread tải video (chạy nền)"""
        self.log(f"📥 Bắt đầu tải {len(videos)} video...")

        # Lấy danh sách URL
        urls = [v['url'] for v in videos]

        # Lấy options từ settings panel
        options = self.settings_panel.get_download_options()

        try:
            # Gọi download_multiple
            results = downloader.download_multiple(urls, folder, options)

            # Cập nhật trạng thái từng video dựa trên kết quả
            for res in results:
                # Tìm video theo URL
                video = next((v for v in videos if v['url'] == res['url']), None)
                if video:
                    if res['success']:
                        video['status'] = '✅ Đã tải'
                        video['video_status'] = 'Hoàn thành'
                    else:
                        video['status'] = '❌ Lỗi'
                        video['video_status'] = f'Thất bại: {res.get("error", "Không rõ lỗi")}'
                else:
                    self.log(f"⚠️ Không tìm thấy video cho URL: {res['url']}")

            # Thông báo tổng kết
            success_count = sum(1 for r in results if r['success'])
            fail_count = len(results) - success_count
            self.log(f"✅ Hoàn tất: {success_count} thành công, {fail_count} thất bại")

        except Exception as e:
            self.log(f"🔥 Lỗi tải xuống: {str(e)}")
            import traceback
            traceback.print_exc()
        finally:
            # Kết thúc, kích hoạt lại nút và refresh bảng
            self.root.after(0, self._finish_download)

    def _finish_download(self):
        """Dọn dẹp sau khi tải xong (chạy trên main thread)"""
        self.is_downloading = False
        self.current_downloader = None
        if hasattr(self.settings_panel, 'download_btn'):
            self.settings_panel.download_btn.config(state=tk.NORMAL)
        self.video_table.refresh()

    def _edit_video(self, video):
        messagebox.showinfo("Chỉnh sửa", f"Chỉnh sửa video ID: {video['id']}\n(Chức năng đang phát triển)")

    def _delete_video(self, video):
        self.video_list.remove(video)
        # Cập nhật file links.txt
        with open(root_dir / "links.txt", 'w', encoding='utf-8') as f:
            for v in self.video_list:
                f.write(f"{v['url']}\n")

        self.video_table.refresh()
        self.log(f"Đã xóa video ID {video['id']}")

    def _delete_selected_videos(self, selected_videos):
        """Xóa nhiều video cùng lúc"""
        for video in selected_videos:
            if video in self.video_list:
                self.video_list.remove(video)

        # Cập nhật lại STT
        for i, v in enumerate(self.video_list, 1):
            v['stt'] = i
            v['id'] = i

        # Cập nhật file links.txt
        with open(root_dir / "links.txt", 'w', encoding='utf-8') as f:
            for v in self.video_list:
                f.write(f"{v['url']}\n")

        self.video_table.refresh()
        self.log(f"Đã xóa {len(selected_videos)} video")

    def _sync_video(self, video):
        self.log(f"Đang đồng bộ thông tin video ID {video['id']}...")
        # TODO: gọi API lấy title, thumbnail, ...
        video['title'] = f"Video từ {video['url'][:40]}..."
        self.video_table.refresh()
        self.log(f"Đã đồng bộ video ID {video['id']}")

    def log(self, message: str):
        """Gửi log vào queue để hiển thị"""
        self.log_queue.put(message)


def main():
    root = tk.Tk()
    app = YouTubeDownloaderGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()