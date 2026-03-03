# gui/components/video_table.py
"""
Component hiển thị bảng danh sách video với Treeview
Bao gồm: checkbox chọn, phân trang, xóa video, các hành động
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from gui.styles import COLORS, FONTS, SIZES
from gui.components.rounded_button import RoundedButton

class VideoTable(tk.Frame):
    def __init__(self, master, video_list_ref, on_download_single=None,
                 on_edit_video=None, on_delete_video=None, on_sync_video=None,
                 on_delete_selected=None, **kwargs):  # Thêm callback xóa nhiều
        super().__init__(master, bg=COLORS["panel_bg"], **kwargs)
        
        self.video_list = video_list_ref
        self.current_page = 1
        self.items_per_page = SIZES["items_per_page"]
        self.total_pages = self._calculate_total_pages()
        
        self.on_download_single = on_download_single
        self.on_edit_video = on_edit_video
        self.on_delete_video = on_delete_video
        self.on_sync_video = on_sync_video
        self.on_delete_selected = on_delete_selected  # Callback xóa nhiều
        
        self.all_selected = False
        
        self._setup_style()
        self._create_widgets()
        self._load_data()

    def _calculate_total_pages(self):
        """Tính tổng số trang"""
        total_items = len(self.video_list)
        return max(1, (total_items + self.items_per_page - 1) // self.items_per_page)

    def _setup_style(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure("VideoTable.Treeview",
                        background=COLORS["panel_bg"],
                        foreground=COLORS["text"],
                        rowheight=90,
                        fieldbackground=COLORS["panel_bg"],
                        borderwidth=0,
                        font=FONTS["default"])
        
        style.configure("VideoTable.Treeview.Heading",
                        background="#f8f9fa",
                        foreground=COLORS["text"],
                        relief=tk.FLAT,
                        borderwidth=1,
                        font=FONTS["bold"])
        
        style.map("VideoTable.Treeview",
                  background=[('selected', '#e3f2fd')],
                  foreground=[('selected', COLORS["text"])])

    def _create_widgets(self):
        # ── Frame chính ─────────────────────────────────────────────────
        main_container = tk.Frame(self, bg=COLORS["panel_bg"])
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # ── Header với checkbox và các nút chức năng ────────────────────
        header_frame = tk.Frame(main_container, bg="#f8f9fa", height=40)
        header_frame.pack(fill=tk.X, padx=2, pady=(0, 1))
        header_frame.pack_propagate(False)
        
        # Checkbox "Chọn tất cả"
        self.select_all_var = tk.BooleanVar(value=False)
        self.select_all_cb = tk.Checkbutton(
            header_frame, 
            text="Chọn tất cả", 
            variable=self.select_all_var,
            command=self._toggle_select_all,
            bg="#f8f9fa",
            fg=COLORS["text"],
            font=FONTS["bold"]
        )
        self.select_all_cb.pack(side=tk.LEFT, padx=10, pady=5)
        
        # Nút xóa các video đã chọn
        self.delete_selected_btn = RoundedButton(
            header_frame,
            text="🗑️ Xóa đã chọn",
            command=self._delete_selected,
            bg="#f44336",  # Màu đỏ
            fg="white",
            width=120,
            height=30,
            radius=8,
            font_size=10
        )
        self.delete_selected_btn.pack(side=tk.LEFT, padx=5, pady=5)
        
        # Nút chuyển trang nhanh
        tk.Label(header_frame, text="|", bg="#f8f9fa", fg="#ccc", 
                font=("Segoe UI", 14)).pack(side=tk.LEFT, padx=5)
        
        # Nút về trang đầu
        self.first_page_btn = RoundedButton(
            header_frame,
            text="⏮ Đầu",
            command=self._first_page,
            bg="#e0e0e0",
            fg=COLORS["text"],
            width=60,
            height=30,
            radius=8,
            font_size=9
        )
        self.first_page_btn.pack(side=tk.LEFT, padx=2, pady=5)
        
        # Nút trang trước
        self.prev_page_btn = RoundedButton(
            header_frame,
            text="◀ Trước",
            command=self._prev_page,
            bg="#e0e0e0",
            fg=COLORS["text"],
            width=70,
            height=30,
            radius=8,
            font_size=9
        )
        self.prev_page_btn.pack(side=tk.LEFT, padx=2, pady=5)
        
        # Label hiển thị trang
        self.page_label = tk.Label(
            header_frame,
            text=f"{self.current_page}/{self.total_pages}",
            bg="#f8f9fa",
            fg=COLORS["text"],
            font=FONTS["bold"],
            width=8
        )
        self.page_label.pack(side=tk.LEFT, padx=5, pady=5)
        
        # Nút trang sau
        self.next_page_btn = RoundedButton(
            header_frame,
            text="Sau ▶",
            command=self._next_page,
            bg="#e0e0e0",
            fg=COLORS["text"],
            width=70,
            height=30,
            radius=8,
            font_size=9
        )
        self.next_page_btn.pack(side=tk.LEFT, padx=2, pady=5)
        
        # Nút đến trang cuối
        self.last_page_btn = RoundedButton(
            header_frame,
            text="Cuối ⏭",
            command=self._last_page,
            bg="#e0e0e0",
            fg=COLORS["text"],
            width=60,
            height=30,
            radius=8,
            font_size=9
        )
        self.last_page_btn.pack(side=tk.LEFT, padx=2, pady=5)
        
        # Ô nhập số trang
        tk.Label(header_frame, text="Đến trang:", bg="#f8f9fa", 
                fg=COLORS["text"]).pack(side=tk.LEFT, padx=(15, 2))
        
        self.go_to_page_var = tk.StringVar()
        self.go_to_page_entry = tk.Entry(
            header_frame,
            textvariable=self.go_to_page_var,
            width=4,
            font=FONTS["default"],
            bg=COLORS["input_bg"],
            relief=tk.FLAT
        )
        self.go_to_page_entry.pack(side=tk.LEFT, padx=2, pady=5)
        self.go_to_page_entry.bind('<Return>', self._go_to_page)
        
        self.go_btn = RoundedButton(
            header_frame,
            text="Đi",
            command=self._go_to_page,
            bg="#2196F3",
            fg="white",
            width=40,
            height=30,
            radius=8,
            font_size=9
        )
        self.go_btn.pack(side=tk.LEFT, padx=2, pady=5)
        
        # Label hiển thị tổng số video
        self.total_label = tk.Label(
            header_frame,
            text=f"Tổng: {len(self.video_list)} video",
            bg="#f8f9fa",
            fg=COLORS["text"],
            font=FONTS["default"]
        )
        self.total_label.pack(side=tk.RIGHT, padx=15, pady=5)
        
        # ── Table và Scrollbar ──────────────────────────────────────────
        table_container = tk.Frame(main_container, bg=COLORS["panel_bg"])
        table_container.pack(fill=tk.BOTH, expand=True)
        
        tree_scroll = ttk.Scrollbar(table_container)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 2))
        
        columns = ('checkbox', 'STT', 'info_video', 'info_storage', 'status', 'actions')
        
        self.tree = ttk.Treeview(
            table_container,
            columns=columns,
            show='headings',
            yscrollcommand=tree_scroll.set,
            height=12,
            style="VideoTable.Treeview"
        )
        tree_scroll.config(command=self.tree.yview)
        
        # Đặt heading
        self.tree.heading('checkbox', text='')
        self.tree.heading('STT', text='STT')
        self.tree.heading('info_video', text='Thông tin Video')
        self.tree.heading('info_storage', text='Thông tin tải lưu trữ')
        self.tree.heading('status', text='Trạng thái')
        self.tree.heading('actions', text='Hành động')
        
        # Đặt độ rộng cột
        self.tree.column('checkbox', width=40, anchor='center')
        self.tree.column('STT', width=50, anchor='center')
        self.tree.column('info_video', width=350, anchor='w')
        self.tree.column('info_storage', width=300, anchor='w')
        self.tree.column('status', width=150, anchor='center')
        self.tree.column('actions', width=200, anchor='center')
        
        self.tree.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        # Bind sự kiện
        self.tree.bind('<Button-1>', self._on_tree_click)
        self.tree.bind('<Motion>', self._on_tree_motion)

    def _toggle_select_all(self):
        """Chọn hoặc bỏ chọn tất cả video trong trang hiện tại"""
        self.all_selected = self.select_all_var.get()
        
        for item_id in self.tree.get_children():
            values = list(self.tree.item(item_id)['values'])
            values[0] = '☑' if self.all_selected else '□'
            self.tree.item(item_id, values=values)
        
        # Cập nhật số lượng đã chọn
        self._update_selected_count()

    def _update_selected_count(self):
        """Cập nhật số lượng video đã chọn"""
        selected_count = len(self.get_selected_videos())
        self.total_label.config(
            text=f"Tổng: {len(self.video_list)} video | Đã chọn: {selected_count}"
        )

    def _delete_selected(self):
        """Xóa tất cả video được chọn"""
        selected = self.get_selected_videos()
        if not selected:
            messagebox.showwarning("Thông báo", "Chưa chọn video nào để xóa!")
            return
        
        count = len(selected)
        if messagebox.askyesno(
            "Xác nhận xóa", 
            f"Bạn có chắc muốn xóa {count} video đã chọn?"
        ):
            if self.on_delete_selected:
                self.on_delete_selected(selected)
            else:
                # Mặc định xóa từng video nếu không có callback
                for video in selected:
                    if self.on_delete_video:
                        self.on_delete_video(video)
                    if video in self.video_list:
                        self.video_list.remove(video)
                
                # Cập nhật lại STT
                for i, v in enumerate(self.video_list, 1):
                    v['stt'] = i
                    v['id'] = i
                
                self.total_pages = self._calculate_total_pages()
                
                # Điều chỉnh trang nếu cần
                if self.current_page > self.total_pages:
                    self.current_page = self.total_pages
                
                self.refresh()
                self.select_all_var.set(False)
                messagebox.showinfo("Thành công", f"Đã xóa {count} video!")

    def _load_data(self):
        """Xóa cũ và load dữ liệu trang hiện tại"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        self.total_pages = self._calculate_total_pages()
        
        start = (self.current_page - 1) * self.items_per_page
        end = min(start + self.items_per_page, len(self.video_list))
        
        for i in range(start, end):
            video = self.video_list[i]
            
            info_video = (
                f"URL: {video.get('url', '')[:60]}{'...' if len(video.get('url', '')) > 60 else ''}\n"
                f"Tiêu đề: {video.get('title', f'Video {video.get("stt")}')}"
            )
            
            info_storage = (
                f"Thời gian tạo: {video.get('created_time', '—')}\n"
                f"Video: {video.get('video_status', 'Chờ xử lý')}"
            )
            
            status = video.get('status', 'Chờ xử lý')
            
            # Icon hành động
            actions = "  ⬇️ Tải    ✏️ Sửa    🗑️ Xóa    🔄 Đồng bộ  "
            
            self.tree.insert('', tk.END, values=(
                '□',                  # checkbox
                video.get('stt', '?'),
                info_video,
                info_storage,
                status,
                actions
            ))
        
        # Cập nhật thông tin
        self._update_info()

    def _update_info(self):
        """Cập nhật thông tin hiển thị"""
        self.page_label.config(text=f"{self.current_page}/{self.total_pages}")
        self.total_label.config(text=f"Tổng: {len(self.video_list)} video")
        
        # Cập nhật trạng thái các nút chuyển trang
        self.first_page_btn.config(state=tk.NORMAL if self.current_page > 1 else tk.DISABLED)
        self.prev_page_btn.config(state=tk.NORMAL if self.current_page > 1 else tk.DISABLED)
        self.next_page_btn.config(state=tk.NORMAL if self.current_page < self.total_pages else tk.DISABLED)
        self.last_page_btn.config(state=tk.NORMAL if self.current_page < self.total_pages else tk.DISABLED)

    def _on_tree_click(self, event):
        """Xử lý click trên tree"""
        region = self.tree.identify_region(event.x, event.y)
        if region != "cell":
            return
        
        column = self.tree.identify_column(event.x)
        row_id = self.tree.identify_row(event.y)
        if not row_id:
            return
        
        item = self.tree.item(row_id)
        values = item['values']
        stt = values[1]  # STT ở cột thứ 2
        
        video = next((v for v in self.video_list if v.get('stt') == stt), None)
        if not video:
            return
        
        # ── Checkbox ───────────────────────────────────────────────────
        if column == '#1':  # cột checkbox
            new_check = '☑' if values[0] == '□' else '□'
            new_values = list(values)
            new_values[0] = new_check
            self.tree.item(row_id, values=new_values)
            self._check_select_all_status()
            self._update_selected_count()
            return
        
        # ── Hành động (icon) ──────────────────────────────────────────
        if column == '#6':  # cột actions (cột cuối)
            bbox = self.tree.bbox(row_id, column)
            if not bbox:
                return
            
            x_in_cell = event.x - bbox[0]
            cell_width = bbox[2]
            
            # Chia cột actions thành 4 phần tương ứng với 4 icon
            section_width = cell_width / 4
            
            if x_in_cell < section_width:  # ⬇️ Tải
                if self.on_download_single:
                    self.on_download_single(video)
                    
            elif x_in_cell < section_width * 2:  # ✏️ Sửa
                if self.on_edit_video:
                    self.on_edit_video(video)
                    
            elif x_in_cell < section_width * 3:  # 🗑️ Xóa
                if messagebox.askyesno("Xác nhận xóa", f"Bạn có chắc muốn xóa video STT {stt} khỏi danh sách?"):
                    if self.on_delete_video:
                        self.on_delete_video(video)
                    self.remove_video(video)
                        
            else:  # 🔄 Đồng bộ
                if self.on_sync_video:
                    self.on_sync_video(video)
                    self.refresh()

    def _on_tree_motion(self, event):
        """Đổi cursor khi hover lên checkbox hoặc cột hành động"""
        region = self.tree.identify_region(event.x, event.y)
        if region == "cell":
            col = self.tree.identify_column(event.x)
            if col in ('#1', '#6'):
                self.tree.config(cursor='hand2')
                return
        self.tree.config(cursor='')

    def _check_select_all_status(self):
        """Kiểm tra xem tất cả checkbox trong trang có được chọn không"""
        all_checked = True
        for item_id in self.tree.get_children():
            values = self.tree.item(item_id)['values']
            if values[0] == '□':
                all_checked = False
                break
        
        self.select_all_var.set(all_checked)

    # ── Các hàm chuyển trang ────────────────────────────────────────────
    def _first_page(self):
        """Về trang đầu"""
        if self.current_page != 1:
            self.current_page = 1
            self.refresh()
            self.select_all_var.set(False)

    def _prev_page(self):
        """Trang trước"""
        if self.current_page > 1:
            self.current_page -= 1
            self.refresh()
            self.select_all_var.set(False)

    def _next_page(self):
        """Trang sau"""
        if self.current_page < self.total_pages:
            self.current_page += 1
            self.refresh()
            self.select_all_var.set(False)

    def _last_page(self):
        """Đến trang cuối"""
        if self.current_page != self.total_pages:
            self.current_page = self.total_pages
            self.refresh()
            self.select_all_var.set(False)

    def _go_to_page(self, event=None):
        """Đến trang cụ thể"""
        try:
            page = int(self.go_to_page_var.get())
            if 1 <= page <= self.total_pages:
                self.current_page = page
                self.refresh()
                self.select_all_var.set(False)
            else:
                messagebox.showerror("Lỗi", f"Trang phải từ 1 đến {self.total_pages}")
        except ValueError:
            messagebox.showerror("Lỗi", "Vui lòng nhập số trang hợp lệ")
        finally:
            self.go_to_page_var.set("")

    # ── API công khai ───────────────────────────────────────────────────
    def refresh(self):
        """Cập nhật lại bảng"""
        self.total_pages = self._calculate_total_pages()
        self._load_data()
        self.select_all_var.set(False)
        self._update_selected_count()

    def get_selected_videos(self):
        """Trả về list các video được chọn trong trang hiện tại"""
        selected = []
        for item_id in self.tree.get_children():
            values = self.tree.item(item_id)['values']
            if values[0] == '☑':
                stt = values[1]
                video = next((v for v in self.video_list if v.get('stt') == stt), None)
                if video:
                    selected.append(video)
        return selected

    def get_all_selected_videos(self):
        """Trả về tất cả video được chọn (tất cả các trang)"""
        # TODO: Nếu cần lấy tất cả video được chọn ở tất cả các trang
        # Cần lưu trạng thái checkbox cho mỗi video
        return self.get_selected_videos()

    def remove_video(self, video):
        """Xóa video khỏi danh sách và cập nhật bảng"""
        if video in self.video_list:
            self.video_list.remove(video)
            
            # Cập nhật lại STT cho các video còn lại
            for i, v in enumerate(self.video_list, 1):
                v['stt'] = i
                v['id'] = i
            
            self.total_pages = self._calculate_total_pages()
            
            # Điều chỉnh trang hiện tại nếu cần
            if self.current_page > self.total_pages:
                self.current_page = self.total_pages
            
            self.refresh()

    def select_all(self):
        """Chọn tất cả video trong trang hiện tại"""
        self.select_all_var.set(True)
        self._toggle_select_all()

    def deselect_all(self):
        """Bỏ chọn tất cả video trong trang hiện tại"""
        self.select_all_var.set(False)
        self._toggle_select_all()

    def set_page(self, page: int):
        """Chuyển đến trang cụ thể"""
        if 1 <= page <= self.total_pages:
            self.current_page = page
            self.refresh()
            self.select_all_var.set(False)

    def get_current_page(self):
        return self.current_page

    def get_total_pages(self):
        return self.total_pages