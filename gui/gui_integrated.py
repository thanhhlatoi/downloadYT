# GUI/gui_original.py
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
from datetime import datetime
import threading
import queue
import sys
from pathlib import Path

# Thêm thư mục gốc vào path
current_dir = Path(__file__).parent
root_dir = current_dir.parent
sys.path.insert(0, str(root_dir))

from core.pot_provider import POTProviderManager
from downloaders.txt_downloader import TxtDownloader
from downloaders.channel_downloader import ChannelDownloader
from config import load_config, save_config

class ClickableIcon(tk.Label):
    """Label với icon có thể click được"""
    def __init__(self, parent, text, command=None, color='#333', hover_color='#666', **kwargs):
        super().__init__(parent, text=text, fg=color, cursor='hand2', 
                        font=('Segoe UI', 14), **kwargs)
        self.command = command
        self.default_color = color
        self.hover_color = hover_color
        
        self.bind('<Button-1>', self.on_click)
        self.bind('<Enter>', self.on_hover)
        self.bind('<Leave>', self.on_leave)
    
    def on_click(self, event):
        if self.command:
            self.command()
    
    def on_hover(self, event):
        self.config(fg=self.hover_color)
    
    def on_leave(self, event):
        self.config(fg=self.default_color)

class RoundedButton(tk.Canvas):
    def __init__(self, parent, text, command=None, bg='#4CAF50', fg='white', 
                 width=100, height=35, radius=10, font_size=10, **kwargs):
        tk.Canvas.__init__(self, parent, width=width, height=height, 
                          bg=parent.cget('bg'), highlightthickness=0, **kwargs)
        self.command = command
        self.bg = bg
        self.fg = fg
        self.radius = radius
        self.text = text
        self.font_size = font_size
        
        self.draw_rounded_rect(0, 0, width, height, radius, bg)
        self.create_text(width/2, height/2, text=text, fill=fg, 
                        font=('Segoe UI', font_size, 'bold'))
        
        self.bind('<Button-1>', self.on_click)
        self.bind('<Enter>', self.on_hover)
        self.bind('<Leave>', self.on_leave)
    
    def draw_rounded_rect(self, x1, y1, x2, y2, r, fill):
        points = [x1+r, y1, x1+r, y1, x2-r, y1, x2-r, y1, x2, y1,
                 x2, y1+r, x2, y1+r, x2, y2-r, x2, y2-r, x2, y2,
                 x2-r, y2, x2-r, y2, x1+r, y2, x1+r, y2, x1, y2,
                 x1, y2-r, x1, y2-r, x1, y1+r, x1, y1+r, x1, y1]
        return self.create_polygon(points, fill=fill, smooth=True, tags='bg')
    
    def on_click(self, event):
        if self.command:
            self.command()
    
    def on_hover(self, event):
        darker = self.darken_color(self.bg)
        self.itemconfig('bg', fill=darker)
    
    def on_leave(self, event):
        self.itemconfig('bg', fill=self.bg)
    
    def darken_color(self, color):
        if color.startswith('#'):
            r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
            r, g, b = max(0, r-20), max(0, g-20), max(0, b-20)
            return f'#{r:02x}{g:02x}{b:02x}'
        return color

class YouTubeDownloaderGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Youtube Downloader")
        self.root.geometry("1200x750")
        self.root.configure(bg='#f5f5f5')
        
        # Load config và khởi tạo
        self.config = load_config()
        self.pot_manager = POTProviderManager(self.config)
        self.log_queue = queue.Queue()
        
        # Danh sách video thật từ links.txt
        self.video_list = []
        self.load_videos_from_file()
        
        self.current_page = 1
        self.total_pages = max(1, (len(self.video_list) + 9) // 10)
        self.items_per_page = 10
        
        self.create_widgets()
        self.process_log_queue()
        self.check_pot_status()
        
    def load_videos_from_file(self):
        """Đọc danh sách video từ links.txt thật"""
        link_file = root_dir / "links.txt"
        if link_file.exists():
            with open(link_file, encoding="utf-8") as f:
                for i, line in enumerate(f, 1):
                    line = line.strip()
                    if line and not line.startswith("#"):
                        self.video_list.append({
                            'id': i,
                            'stt': i,
                            'url': line,
                            'title': f'Video {i}',
                            'created_time': datetime.now().strftime('%d/%m/%Y %H:%M:%S'),
                            'video_status': 'Chờ xử lý',
                            'thumbnail': '',
                            'status': 'Chờ xử lý'
                        })
            self.total_pages = max(1, (len(self.video_list) + 9) // 10)
    
    def check_pot_status(self):
        """Kiểm tra và hiển thị trạng thái PO Token"""
        if self.pot_manager.check_health():
            self.pot_status_label.config(text="✅ PO Token: ONLINE", fg='lightgreen')
        else:
            self.pot_status_label.config(text="⚠️ PO Token: OFFLINE", fg='yellow')
        self.root.after(30000, self.check_pot_status)
    
    def process_log_queue(self):
        """Xử lý log queue"""
        try:
            while True:
                msg = self.log_queue.get_nowait()
                self.log_text.insert(tk.END, f"{datetime.now().strftime('%H:%M:%S')} - {msg}\n")
                self.log_text.see(tk.END)
        except queue.Empty:
            pass
        finally:
            self.root.after(100, self.process_log_queue)
    
    def log(self, message):
        """Thêm log"""
        self.log_queue.put(message)
    
    def create_widgets(self):
        # Header frame
        header_frame = tk.Frame(self.root, bg='#2c5aa0', height=45)
        header_frame.pack(fill=tk.X, side=tk.TOP, padx=10, pady=(10, 0))
        header_frame.pack_propagate(False)
        
        # Title with icon
        icon_label = tk.Label(header_frame, text="⌂", bg='#2c5aa0', fg='white', 
                             font=('Segoe UI', 22, 'bold'))
        icon_label.pack(side=tk.LEFT, padx=(15, 5))
        
        title_label = tk.Label(header_frame, text="Youtube Downloader", 
                              bg='#2c5aa0', fg='white', font=('Segoe UI', 13, 'bold'))
        title_label.pack(side=tk.LEFT, padx=(0, 15))
        
        # PO Token Status
        self.pot_status_label = tk.Label(header_frame, text="⏳ Đang kiểm tra PO Token...", 
                                       bg='#2c5aa0', fg='white', font=('Segoe UI', 10, 'bold'))
        self.pot_status_label.pack(side=tk.RIGHT, padx=15, pady=8)
        
        # Main content frame
        main_frame = tk.Frame(self.root, bg='#f5f5f5')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # Top section with input and settings
        top_section = tk.Frame(main_frame, bg='#f5f5f5')
        top_section.pack(fill=tk.X, pady=(0, 15))
        
        # Left side - URL input
        left_frame = tk.Frame(top_section, bg='white', relief=tk.FLAT, borderwidth=0)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))
        
        url_label = tk.Label(left_frame, text="Tải xuống video", bg='white', 
                            font=('Segoe UI', 11, 'bold'), fg='#333')
        url_label.pack(anchor=tk.W, padx=15, pady=(15, 8))
        
        text_container = tk.Frame(left_frame, bg='#f9f9f9', relief=tk.FLAT)
        text_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 10))
        
        self.url_text = scrolledtext.ScrolledText(text_container, height=4, 
                                                  font=('Segoe UI', 9), wrap=tk.WORD,
                                                  relief=tk.FLAT, borderwidth=0,
                                                  bg='#f9f9f9', padx=6, pady=6)
        self.url_text.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        btn_container = tk.Frame(left_frame, bg='white')
        btn_container.pack(side=tk.BOTTOM, pady=10)
        
        download_icon_btn = RoundedButton(btn_container, text="+ THÊM VIDEO", 
                                         command=self.add_video, bg='#4CAF50',
                                         width=140, height=36, radius=20)
        download_icon_btn.pack()
        
        # Right side - Settings
        right_frame = tk.Frame(top_section, bg='white', relief=tk.FLAT, borderwidth=0)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(8, 0))
        
        # Download path
        path_label = tk.Label(right_frame, text="Đường dẫn lưu file download", 
                             bg='white', font=('Segoe UI', 9, 'bold'), fg='#333')
        path_label.pack(anchor=tk.W, padx=15, pady=(10, 3))
        
        path_frame = tk.Frame(right_frame, bg='white')
        path_frame.pack(fill=tk.X, padx=15, pady=(0, 8))
        
        entry_bg = tk.Frame(path_frame, bg='#f0f0f0', relief=tk.FLAT)
        entry_bg.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.path_entry = tk.Entry(entry_bg, font=('Segoe UI', 9), relief=tk.FLAT,
                                   bg='#f0f0f0', fg='#333', borderwidth=0)
        self.path_entry.pack(fill=tk.X, padx=8, pady=6)
        self.path_entry.insert(0, "./downloads")
        
        path_btn = RoundedButton(path_frame, text="...", command=self.browse_path,
                                bg='#e0e0e0', fg='#333', width=40, height=30, 
                                radius=8, font_size=12)
        path_btn.pack(side=tk.RIGHT, padx=(6, 0))
        
        # File format
        format_label = tk.Label(right_frame, text="Định dạng file download", 
                               bg='white', font=('Segoe UI', 9, 'bold'), fg='#333')
        format_label.pack(anchor=tk.W, padx=15, pady=(0, 3))
        
        format_frame = tk.Frame(right_frame, bg='white')
        format_frame.pack(fill=tk.X, padx=15, pady=(0, 8))
        
        format_entry_bg = tk.Frame(format_frame, bg='#f0f0f0', relief=tk.FLAT)
        format_entry_bg.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.format_entry = tk.Entry(format_entry_bg, font=('Segoe UI', 9), relief=tk.FLAT,
                                     bg='#f0f0f0', fg='#333', borderwidth=0)
        self.format_entry.pack(fill=tk.X, padx=8, pady=6)
        self.format_entry.insert(0, "best")
        
        format_btn = RoundedButton(format_frame, text="...", command=self.browse_format,
                                  bg='#e0e0e0', fg='#333', width=40, height=30, 
                                  radius=8, font_size=12)
        format_btn.pack(side=tk.RIGHT, padx=(6, 0))
        
        # Language settings
        lang_frame = tk.Frame(right_frame, bg='white')
        lang_frame.pack(fill=tk.X, padx=15, pady=(0, 8))
        
        # Subtitle language
        subtitle_frame = tk.Frame(lang_frame, bg='white')
        subtitle_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))
        
        subtitle_label = tk.Label(subtitle_frame, text="Ngôn ngữ phụ đề", 
                                 bg='white', font=('Segoe UI', 9, 'bold'), fg='#333')
        subtitle_label.pack(anchor=tk.W, pady=(0, 3))
        
        subtitle_search_bg = tk.Frame(subtitle_frame, bg='#f0f0f0', relief=tk.FLAT)
        subtitle_search_bg.pack(fill=tk.X)
        
        subtitle_inner = tk.Frame(subtitle_search_bg, bg='#f0f0f0')
        subtitle_inner.pack(fill=tk.X, padx=2, pady=2)
        
        self.subtitle_entry = tk.Entry(subtitle_inner, font=('Segoe UI', 9), relief=tk.FLAT,
                                       bg='#f0f0f0', fg='#333', borderwidth=0)
        self.subtitle_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=6, pady=5)
        self.subtitle_entry.insert(0, "vi")
        
        # Audio language
        audio_frame = tk.Frame(lang_frame, bg='white')
        audio_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(8, 0))
        
        audio_label = tk.Label(audio_frame, text="Ngôn ngữ âm thanh", 
                              bg='white', font=('Segoe UI', 9, 'bold'), fg='#333')
        audio_label.pack(anchor=tk.W, pady=(0, 3))
        
        audio_search_bg = tk.Frame(audio_frame, bg='#f0f0f0', relief=tk.FLAT)
        audio_search_bg.pack(fill=tk.X)
        
        audio_inner = tk.Frame(audio_search_bg, bg='#f0f0f0')
        audio_inner.pack(fill=tk.X, padx=2, pady=2)
        
        self.audio_entry = tk.Entry(audio_inner, font=('Segoe UI', 9), relief=tk.FLAT,
                                    bg='#f0f0f0', fg='#333', borderwidth=0)
        self.audio_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=6, pady=5)
        self.audio_entry.insert(0, "vi")
        
        # Số thứ tự
        stt_label = tk.Label(right_frame, text="Số thứ tự", 
                            bg='white', font=('Segoe UI', 9, 'bold'), fg='#333')
        stt_label.pack(anchor=tk.W, padx=15, pady=(0, 3))
        
        stt_entry_bg = tk.Frame(right_frame, bg='#f0f0f0', relief=tk.FLAT)
        stt_entry_bg.pack(fill=tk.X, padx=15, pady=(0, 8))
        
        self.stt_entry = tk.Entry(stt_entry_bg, font=('Segoe UI', 9), relief=tk.FLAT,
                                  bg='#f0f0f0', fg='#333', borderwidth=0)
        self.stt_entry.pack(fill=tk.X, padx=8, pady=6)
        self.stt_entry.insert(0, "1")
        
        # Checkboxes
        checkbox_frame = tk.Frame(right_frame, bg='white')
        checkbox_frame.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        self.download_video_var = tk.BooleanVar(value=True)
        self.download_thumbnail_var = tk.BooleanVar(value=True)
        self.download_subtitle_var = tk.BooleanVar(value=False)
        
        video_cb = tk.Checkbutton(checkbox_frame, text="Download Video", 
                                 variable=self.download_video_var, bg='white',
                                 font=('Segoe UI', 9), fg='#333', activebackground='white',
                                 relief=tk.FLAT)
        video_cb.pack(side=tk.LEFT, padx=(0, 12))
        
        thumbnail_cb = tk.Checkbutton(checkbox_frame, text="Download Thumbnail", 
                                     variable=self.download_thumbnail_var, bg='white',
                                     font=('Segoe UI', 9), fg='#333', activebackground='white',
                                     relief=tk.FLAT)
        thumbnail_cb.pack(side=tk.LEFT, padx=(0, 12))
        
        subtitle_cb = tk.Checkbutton(checkbox_frame, text="Download Subtitles", 
                                    variable=self.download_subtitle_var, bg='white',
                                    font=('Segoe UI', 9), fg='#333', activebackground='white',
                                    relief=tk.FLAT)
        subtitle_cb.pack(side=tk.LEFT)
        
        # PO Token Checkbox
        self.pot_var = tk.BooleanVar(value=self.config.get("pot_provider_enabled", True))
        pot_cb = tk.Checkbutton(checkbox_frame, text="PO Token", 
                               variable=self.pot_var, bg='white',
                               font=('Segoe UI', 9, 'bold'), fg='#2c5aa0',
                               command=self.toggle_pot)
        pot_cb.pack(side=tk.LEFT, padx=(20, 0))
        
        # Action buttons
        button_frame = tk.Frame(right_frame, bg='white')
        button_frame.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        edit_btn = RoundedButton(button_frame, text="✎ CHỈNH SỬA", 
                                command=self.edit_settings, bg='#9e9e9e',
                                width=120, height=36, radius=20)
        edit_btn.pack(side=tk.LEFT, padx=(0, 8))
        
        download_btn = RoundedButton(button_frame, text="⬇ DOWNLOAD", 
                                    command=self.start_download, bg='#4CAF50',
                                    width=120, height=36, radius=20)
        download_btn.pack(side=tk.LEFT)
        
        clear_link_label = tk.Label(button_frame, text="Lọc danh sách", 
                                   fg='#2c5aa0', cursor='hand2', bg='white',
                                   font=('Segoe UI', 9, 'underline'))
        clear_link_label.pack(side=tk.RIGHT, padx=(0, 3))
        clear_link_label.bind('<Button-1>', lambda e: self.clear_list())
        
        # Table frame
        table_frame = tk.Frame(main_frame, bg='white', relief=tk.FLAT, borderwidth=0)
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        # Style
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Treeview", 
                       background="white",
                       foreground="#333",
                       rowheight=90,
                       fieldbackground="white",
                       borderwidth=0,
                       relief=tk.FLAT,
                       font=('Segoe UI', 9))
        style.configure("Treeview.Heading",
                       background="#f8f9fa",
                       foreground="#333",
                       relief=tk.FLAT,
                       borderwidth=1,
                       font=('Segoe UI', 10, 'bold'))
        
        # Scrollbar
        tree_scroll = ttk.Scrollbar(table_frame)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 2))
        
        columns = ('checkbox', 'ID', 'STT', 'Thông tin Video', 
                  'Thông tin tải lưu trữ', 'Trạng thái', 'Hành động')
        
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings',
                                yscrollcommand=tree_scroll.set, height=12)
        tree_scroll.config(command=self.tree.yview)
        
        # Configure columns
        self.tree.heading('checkbox', text='□')
        self.tree.heading('ID', text='ID')
        self.tree.heading('STT', text='STT')
        self.tree.heading('Thông tin Video', text='Thông tin Video')
        self.tree.heading('Thông tin tải lưu trữ', text='Thông tin tải lưu trữ')
        self.tree.heading('Trạng thái', text='Trạng thái')
        self.tree.heading('Hành động', text='Hành động')
        
        self.tree.column('checkbox', width=40, anchor='center')
        self.tree.column('ID', width=50, anchor='center')
        self.tree.column('STT', width=50, anchor='center')
        self.tree.column('Thông tin Video', width=300, anchor='w')
        self.tree.column('Thông tin tải lưu trữ', width=300, anchor='w')
        self.tree.column('Trạng thái', width=150, anchor='center')
        self.tree.column('Hành động', width=150, anchor='center')
        
        self.tree.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        # Bind events
        self.tree.bind('<Button-1>', self.on_tree_click)
        self.tree.bind('<Motion>', self.on_tree_motion)
        
        # Load data
        self.load_table_data()
        
        # Pagination
        pagination_frame = tk.Frame(main_frame, bg='white', height=40)
        pagination_frame.pack(fill=tk.X, pady=(5, 0))
        
        # Page info
        self.page_label = tk.Label(pagination_frame, 
                                   text=f"Trang {self.current_page}/{self.total_pages}",
                                   bg='white', font=('Segoe UI', 10))
        self.page_label.pack(side=tk.RIGHT, padx=15)
        
        # Navigation buttons
        self.next_btn = RoundedButton(pagination_frame, text="▶", 
                                     command=self.next_page, bg='#e0e0e0', fg='#333',
                                     width=45, height=35, radius=8, font_size=12)
        self.next_btn.pack(side=tk.RIGHT, padx=3)
        
        self.prev_btn = RoundedButton(pagination_frame, text="◀", 
                                     command=self.prev_page, bg='#e0e0e0', fg='#333',
                                     width=45, height=35, radius=8, font_size=12)
        self.prev_btn.pack(side=tk.RIGHT, padx=3)
        
        # Log text
        log_frame = tk.Frame(main_frame, bg='white', height=100)
        log_frame.pack(fill=tk.X, pady=(5, 0))
        
        log_label = tk.Label(log_frame, text="Log hoạt động:", bg='white', 
                            font=('Segoe UI', 9, 'bold'))
        log_label.pack(anchor=tk.W, padx=10, pady=(5, 0))
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=3,
                                                  font=('Consolas', 9),
                                                  bg='#f0f0f0')
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 5))
    
    def load_table_data(self):
        """Load dữ liệu vào bảng"""
        # Clear existing
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Pagination
        start = (self.current_page - 1) * self.items_per_page
        end = min(start + self.items_per_page, len(self.video_list))
        
        for i in range(start, end):
            video = self.video_list[i]
            video_info = f"URL: {video['url'][:50]}...\nTiêu đề: {video['title']}"
            download_info = f"Thời gian tạo: {video['created_time']}\nVideo: {video['video_status']}\nThumbnail:"
            action_icons = "  ⬇️    ✏️    🗑️    🔄  "
            
            self.tree.insert('', tk.END, values=(
                '□',
                video['id'],
                video['stt'],
                video_info,
                download_info,
                video['status'],
                action_icons
            ))
    
    def on_tree_click(self, event):
        """Xử lý click trên tree"""
        region = self.tree.identify_region(event.x, event.y)
        if region != "cell":
            return
        
        column = self.tree.identify_column(event.x)
        row = self.tree.identify_row(event.y)
        
        if not row:
            return
        
        item = self.tree.item(row)
        values = item['values']
        
        # Click vào checkbox
        if column == '#1':
            values = list(self.tree.item(row)['values'])
            values[0] = '☑' if values[0] == '□' else '□'
            self.tree.item(row, values=values)
        
        # Click vào Hành động
        elif column == '#7':
            video_id = values[1]
            video = next((v for v in self.video_list if v['id'] == video_id), None)
            if not video:
                return
            
            # Xác định icon được click
            bbox = self.tree.bbox(row, column)
            if bbox:
                x_in_cell = event.x - bbox[0]
                icon_index = int(x_in_cell / (bbox[2] / 4))
                
                if icon_index == 0:      # Download
                    self.download_single(video)
                elif icon_index == 1:    # Edit
                    self.edit_video(video)
                elif icon_index == 2:    # Delete
                    self.delete_video(video)
                elif icon_index == 3:    # Sync
                    self.sync_video(video)
    
    def on_tree_motion(self, event):
        """Đổi cursor khi hover"""
        region = self.tree.identify_region(event.x, event.y)
        if region == "cell":
            column = self.tree.identify_column(event.x)
            if column in ('#1', '#7'):
                self.tree.config(cursor='hand2')
                return
        self.tree.config(cursor='')
    
    def toggle_pot(self):
        """Bật/tắt PO Token"""
        self.config["pot_provider_enabled"] = self.pot_var.get()
        save_config(self.config)
        status = "bật" if self.pot_var.get() else "tắt"
        self.log(f"🔑 Đã {status} PO Token")
    
    def get_selected_videos(self):
        """Lấy danh sách video được chọn"""
        selected = []
        for item in self.tree.get_children():
            values = self.tree.item(item)['values']
            if values[0] == '☑':
                video_id = values[1]
                video = next((v for v in self.video_list if v['id'] == video_id), None)
                if video:
                    selected.append(video)
        return selected
    
    def download_single(self, video):
        """Tải một video"""
        folder = self.path_entry.get()
        threading.Thread(target=self._download_thread, 
                        args=([video], folder), 
                        daemon=True).start()
    
    def start_download(self):
        """Bắt đầu tải các video được chọn"""
        selected = self.get_selected_videos()
        if not selected:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn ít nhất một video")
            return
        
        folder = self.path_entry.get()
        threading.Thread(target=self._download_thread, 
                        args=(selected, folder), 
                        daemon=True).start()
    
    def _download_thread(self, videos, folder):
        """Thread tải video"""
        self.log(f"🚀 Bắt đầu tải {len(videos)} video...")
        
        # Cập nhật config
        self.config["pot_provider_enabled"] = self.pot_var.get()
        
        # Tạo links.txt tạm thời
        with open(root_dir / 'links_temp.txt', 'w', encoding='utf-8') as f:
            for v in videos:
                f.write(f"{v['url']}\n")
        
        try:
            downloader = TxtDownloader()
            downloader.download(folder)
            self.log(f"✅ Hoàn tất tải {len(videos)} video")
            
            # Cập nhật trạng thái
            for v in videos:
                v['status'] = '✅ Đã tải'
                v['video_status'] = 'Hoàn thành'
            self.root.after(0, self.load_table_data)
            
        except Exception as e:
            self.log(f"❌ Lỗi: {str(e)}")
        
        # Xóa file tạm
        temp_file = root_dir / 'links_temp.txt'
        if temp_file.exists():
            temp_file.unlink()
    
    def add_video(self):
        """Thêm video từ URL"""
        urls = self.url_text.get("1.0", tk.END).strip().split('\n')
        new_urls = []
        
        with open(root_dir / "links.txt", 'a', encoding='utf-8') as f:
            for url in urls:
                url = url.strip()
                if url and ('youtube.com' in url or 'youtu.be' in url):
                    f.write(f"{url}\n")
                    new_urls.append(url)
        
        if new_urls:
            # Thêm vào danh sách
            start_id = len(self.video_list) + 1
            for i, url in enumerate(new_urls):
                self.video_list.append({
                    'id': start_id + i,
                    'stt': start_id + i,
                    'url': url,
                    'title': f'Video {start_id + i}',
                    'created_time': datetime.now().strftime('%d/%m/%Y %H:%M:%S'),
                    'video_status': 'Chờ xử lý',
                    'thumbnail': '',
                    'status': 'Chờ xử lý'
                })
            
            self.total_pages = max(1, (len(self.video_list) + 9) // 10)
            self.load_table_data()
            self.url_text.delete("1.0", tk.END)
            self.log(f"✅ Đã thêm {len(new_urls)} video vào danh sách")
        else:
            messagebox.showwarning("Cảnh báo", "Không có URL YouTube hợp lệ")
    
    def browse_path(self):
        """Chọn thư mục lưu"""
        folder = filedialog.askdirectory()
        if folder:
            self.path_entry.delete(0, tk.END)
            self.path_entry.insert(0, folder)
    
    def browse_format(self):
        """Chọn định dạng"""
        messagebox.showinfo("Định dạng", "Chọn định dạng file")
    
    def edit_settings(self):
        """Chỉnh sửa cấu hình"""
        # TODO: Mở dialog chỉnh sửa
        messagebox.showinfo("Thông báo", "Chức năng đang phát triển")
    
    def edit_video(self, video):
        """Chỉnh sửa video"""
        # TODO: Mở dialog chỉnh sửa
        messagebox.showinfo("Thông báo", f"Chỉnh sửa video ID: {video['id']}")
    
    def delete_video(self, video):
        """Xóa video"""
        if messagebox.askyesno("Xác nhận", f"Xóa video ID {video['id']}?"):
            self.video_list.remove(video)
            
            # Cập nhật file links.txt
            with open(root_dir / "links.txt", 'w', encoding='utf-8') as f:
                for v in self.video_list:
                    f.write(f"{v['url']}\n")
            
            self.total_pages = max(1, (len(self.video_list) + 9) // 10)
            self.load_table_data()
            self.log(f"🗑️ Đã xóa video ID {video['id']}")
    
    def sync_video(self, video):
        """Đồng bộ thông tin video"""
        self.log(f"🔄 Đang đồng bộ video ID {video['id']}...")
        # TODO: Lấy thông tin từ YouTube
        video['title'] = f"Video từ {video['url'][:30]}..."
        self.load_table_data()
        self.log(f"✅ Đã đồng bộ video ID {video['id']}")
    
    def clear_list(self):
        """Xóa danh sách"""
        if messagebox.askyesno("Xác nhận", "Xóa toàn bộ danh sách?"):
            self.video_list.clear()
            # Xóa file links.txt
            with open(root_dir / "links.txt", 'w', encoding='utf-8') as f:
                pass
            self.total_pages = 1
            self.load_table_data()
            self.log("🗑️ Đã xóa toàn bộ danh sách")
    
    def next_page(self):
        """Trang tiếp theo"""
        if self.current_page < self.total_pages:
            self.current_page += 1
            self.load_table_data()
            self.page_label.config(text=f"Trang {self.current_page}/{self.total_pages}")
    
    def prev_page(self):
        """Trang trước"""
        if self.current_page > 1:
            self.load_table_data()
            self.page_label.config(text=f"Trang {self.current_page}/{self.total_pages}")
def main():
    root = tk.Tk()
    app = YouTubeDownloaderGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()