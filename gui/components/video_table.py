# gui/components/video_table.py
"""
Component hiển thị bảng danh sách video với Treeview
Bao gồm: checkbox chọn tất cả, xóa nhiều, các hành động
Hiển thị tất cả video cùng lúc (không phân trang)
"""

import tkinter as tk
from tkinter import ttk, messagebox
from gui.styles import COLORS, FONTS
from gui.components.rounded_button import RoundedButton

class VideoTable(tk.Frame):
    def __init__(self, master, video_list_ref, on_download_single=None,
                 on_edit_video=None, on_delete_video=None, on_sync_video=None,
                 on_delete_selected=None, **kwargs):
        super().__init__(master, bg=COLORS["panel_bg"], **kwargs)
        
        self.video_list = video_list_ref
        self.on_download_single = on_download_single
        self.on_edit_video = on_edit_video
        self.on_delete_video = on_delete_video
        self.on_sync_video = on_sync_video
        self.on_delete_selected = on_delete_selected
        
        # Danh sách các video object đã được chọn (trên toàn bộ dữ liệu)
        self.selected_videos = []
        
        self._setup_style()
        self._create_widgets()
        self._load_data()
    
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
        # Frame chính
        main_container = tk.Frame(self, bg=COLORS["panel_bg"])
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Header: checkbox "Chọn tất cả" và nút "Xóa đã chọn"
        header_frame = tk.Frame(main_container, bg="#f8f9fa", height=40)
        header_frame.pack(fill=tk.X, padx=2, pady=(0, 1))
        header_frame.pack_propagate(False)
        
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
        
        self.delete_selected_btn = RoundedButton(
            header_frame,
            text="🗑️ Xóa đã chọn",
            command=self._delete_selected,
            bg="#f44336",
            fg="white",
            width=120,
            height=30,
            radius=8,
            font_size=10
        )
        self.delete_selected_btn.pack(side=tk.LEFT, padx=5, pady=5)
        
        # Label hiển thị tổng số video và số lượng đã chọn
        self.total_label = tk.Label(
            header_frame,
            text=f"Tổng: {len(self.video_list)} video | Đã chọn: 0",
            bg="#f8f9fa",
            fg=COLORS["text"],
            font=FONTS["default"]
        )
        self.total_label.pack(side=tk.RIGHT, padx=15, pady=5)
        
        # Treeview và thanh cuộn dọc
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
            height=20,  # Có thể điều chỉnh theo ý muốn
            style="VideoTable.Treeview"
        )
        tree_scroll.config(command=self.tree.yview)
        
        # Đặt tiêu đề cột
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
        """Chọn hoặc bỏ chọn tất cả video trong danh sách (toàn bộ dữ liệu)"""
        if self.select_all_var.get():   # Chọn tất cả
            # Thêm các video chưa được chọn vào selected_videos
            for video in self.video_list:
                if not any(v is video for v in self.selected_videos):
                    self.selected_videos.append(video)
        else:                           # Bỏ chọn tất cả
            self.selected_videos.clear()
        
        # Cập nhật lại checkbox trên tất cả các dòng trong treeview
        self._update_checkboxes_in_tree()
        self._update_selected_count()
    
    def _update_checkboxes_in_tree(self):
        """Cập nhật trạng thái checkbox cho tất cả dòng dựa trên selected_videos"""
        for item_id in self.tree.get_children():
            values = list(self.tree.item(item_id)['values'])
            stt = values[1]
            video = next((v for v in self.video_list if v.get('stt') == stt), None)
            if video:
                is_selected = any(v is video for v in self.selected_videos)
                values[0] = '☑' if is_selected else '□'
                self.tree.item(item_id, values=values)
    
    def _update_selected_count(self):
        """Cập nhật label hiển thị tổng số video và số lượng đã chọn"""
        self.total_label.config(
            text=f"Tổng: {len(self.video_list)} video | Đã chọn: {len(self.selected_videos)}"
        )
    
    def _delete_selected(self):
        """Xóa tất cả video được chọn"""
        if not self.selected_videos:
            messagebox.showwarning("Thông báo", "Chưa chọn video nào để xóa!")
            return
        
        count = len(self.selected_videos)
        if messagebox.askyesno(
            "Xác nhận xóa",
            f"Bạn có chắc muốn xóa {count} video đã chọn?"
        ):
            if self.on_delete_selected:
                self.on_delete_selected(self.selected_videos)
            else:
                # Xóa từng video bằng callback hoặc trực tiếp
                for video in self.selected_videos[:]:   # Duyệt trên bản sao
                    if self.on_delete_video:
                        self.on_delete_video(video)
                    if video in self.video_list:
                        self.video_list.remove(video)
                
                # Cập nhật lại STT
                for i, v in enumerate(self.video_list, 1):
                    v['stt'] = i
                    v['id'] = i
                
                # Xóa toàn bộ danh sách đã chọn
                self.selected_videos.clear()
                
                # Refresh lại treeview
                self.refresh()
                messagebox.showinfo("Thành công", f"Đã xóa {count} video!")
    
    def _load_data(self):
        """Load toàn bộ dữ liệu lên treeview"""
        # Xóa các dòng cũ
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Thêm từng video
        for video in self.video_list:
            # Xác định checkbox dựa trên selected_videos
            is_selected = any(v is video for v in self.selected_videos)
            checkbox = '☑' if is_selected else '□'
            
            # Định dạng nội dung các cột
            info_video = (
                f"URL: {video.get('url', '')[:60]}{'...' if len(video.get('url', '')) > 60 else ''}\n"
                f"Tiêu đề: {video.get('title', f'Video {video.get("stt")}')}"
            )
            
            info_storage = (
                f"Thời gian tạo: {video.get('created_time', '—')}\n"
                f"Video: {video.get('video_status', 'Chờ xử lý')}"
            )
            
            status = video.get('status', 'Chờ xử lý')
            actions = "  ⬇️ Tải    ✏️ Sửa    🗑️ Xóa    🔄 Đồng bộ  "
            
            self.tree.insert('', tk.END, values=(
                checkbox,
                video.get('stt', '?'),
                info_video,
                info_storage,
                status,
                actions
            ))
        
        self._update_selected_count()
        self._update_select_all_state()
    
    def _update_select_all_state(self):
        """Đồng bộ trạng thái checkbox 'Chọn tất cả' với selected_videos"""
        all_selected = len(self.selected_videos) == len(self.video_list) and len(self.video_list) > 0
        self.select_all_var.set(all_selected)
    
    def _on_tree_click(self, event):
        """Xử lý sự kiện click trên treeview"""
        region = self.tree.identify_region(event.x, event.y)
        if region != "cell":
            return
        
        column = self.tree.identify_column(event.x)
        row_id = self.tree.identify_row(event.y)
        if not row_id:
            return
        
        item = self.tree.item(row_id)
        values = item['values']
        stt = values[1]
        
        # Tìm video tương ứng
        video = next((v for v in self.video_list if v.get('stt') == stt), None)
        if not video:
            return
        
        # Xử lý checkbox (cột đầu tiên)
        if column == '#1':
            current_check = values[0]
            if current_check == '□':   # Chọn video
                new_check = '☑'
                if not any(v is video for v in self.selected_videos):
                    self.selected_videos.append(video)
            else:                       # Bỏ chọn video
                new_check = '□'
                self.selected_videos = [v for v in self.selected_videos if v is not video]
            
            # Cập nhật dòng
            new_values = list(values)
            new_values[0] = new_check
            self.tree.item(row_id, values=new_values)
            
            # Cập nhật trạng thái header và label
            self._update_select_all_state()
            self._update_selected_count()
            return
        
        # Xử lý cột hành động (cột cuối cùng)
        if column == '#6':
            bbox = self.tree.bbox(row_id, column)
            if not bbox:
                return
            
            x_in_cell = event.x - bbox[0]
            cell_width = bbox[2]
            section_width = cell_width / 4
            
            if x_in_cell < section_width:          # Tải
                if self.on_download_single:
                    self.on_download_single(video)
            elif x_in_cell < section_width * 2:    # Sửa
                if self.on_edit_video:
                    self.on_edit_video(video)
            elif x_in_cell < section_width * 3:    # Xóa
                if messagebox.askyesno("Xác nhận xóa", f"Bạn có chắc muốn xóa video STT {stt} khỏi danh sách?"):
                    if self.on_delete_video:
                        self.on_delete_video(video)
                    self.remove_video(video)
            else:                                   # Đồng bộ
                if self.on_sync_video:
                    self.on_sync_video(video)
                    self.refresh()
    
    def _on_tree_motion(self, event):
        """Đổi con trỏ chuột khi hover lên checkbox hoặc cột hành động"""
        region = self.tree.identify_region(event.x, event.y)
        if region == "cell":
            col = self.tree.identify_column(event.x)
            if col in ('#1', '#6'):
                self.tree.config(cursor='hand2')
                return
        self.tree.config(cursor='')
    
    # ----- Các phương thức công khai -----
    def refresh(self):
        """Làm mới toàn bộ bảng (tải lại dữ liệu)"""
        self._load_data()
    
    def get_selected_videos(self):
        """Trả về danh sách các video đã được chọn (bản sao)"""
        return self.selected_videos.copy()
    
    def remove_video(self, video):
        """Xóa một video khỏi danh sách và cập nhật bảng"""
        if video in self.video_list:
            self.video_list.remove(video)
            # Xóa khỏi danh sách chọn nếu có
            self.selected_videos = [v for v in self.selected_videos if v is not video]
            
            # Cập nhật lại STT cho các video còn lại
            for i, v in enumerate(self.video_list, 1):
                v['stt'] = i
                v['id'] = i
            
            self.refresh()
    
    def select_all(self):
        """Chọn tất cả video (gọi từ bên ngoài)"""
        self.select_all_var.set(True)
        self._toggle_select_all()
    
    def deselect_all(self):
        """Bỏ chọn tất cả video (gọi từ bên ngoài)"""
        self.select_all_var.set(False)
        self._toggle_select_all()