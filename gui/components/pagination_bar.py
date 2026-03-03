# gui/components/pagination_bar.py
"""
Thanh phân trang đơn giản: Previous | Trang X / Y | Next
"""

import tkinter as tk
from gui.styles import COLORS, FONTS, SIZES
from gui.components.rounded_button import RoundedButton   # giả sử bạn đã tách RoundedButton

class PaginationBar(tk.Frame):
    def __init__(self, master,
                 get_current_page_callback,
                 get_total_pages_callback,
                 on_page_change_callback=None,
                 **kwargs):
        """
        Args:
            master: parent widget
            get_current_page_callback: hàm trả về trang hiện tại (int)
            get_total_pages_callback: hàm trả về tổng số trang (int)
            on_page_change_callback: hàm được gọi khi trang thay đổi (new_page: int)
        """
        super().__init__(master, bg=COLORS["panel_bg"], height=40, **kwargs)
        self.pack_propagate(False)
        
        self.get_current_page = get_current_page_callback
        self.get_total_pages = get_total_pages_callback
        self.on_page_change = on_page_change_callback
        
        self._create_widgets()
        self._update_display()  # hiển thị ban đầu

    def _create_widgets(self):
        # Nút Previous
        self.prev_button = RoundedButton(
            self,
            text="◀",
            command=self._prev_page,
            bg="#e0e0e0",
            fg=COLORS["text"],
            width=45,
            height=35,
            radius=SIZES["small_radius"],
            font_size=12
        )
        self.prev_button.pack(side=tk.RIGHT, padx=3)

        # Nút Next
        self.next_button = RoundedButton(
            self,
            text="▶",
            command=self._next_page,
            bg="#e0e0e0",
            fg=COLORS["text"],
            width=45,
            height=35,
            radius=SIZES["small_radius"],
            font_size=12
        )
        self.next_button.pack(side=tk.RIGHT, padx=3)

        # Label hiển thị trang
        self.page_label = tk.Label(
            self,
            text="Trang 1 / 1",
            bg=COLORS["panel_bg"],
            fg=COLORS["text"],
            font=FONTS["default"]
        )
        self.page_label.pack(side=tk.RIGHT, padx=15)

    def _update_display(self):
        """Cập nhật text trang và trạng thái nút"""
        current = self.get_current_page()
        total = self.get_total_pages()
        
        self.page_label.config(text=f"Trang {current} / {total}")
        
        # Vô hiệu hóa nút khi ở trang đầu/cuối
        self.prev_button.config(state=tk.NORMAL if current > 1 else tk.DISABLED)
        self.next_button.config(state=tk.NORMAL if current < total else tk.DISABLED)

    def _prev_page(self):
        current = self.get_current_page()
        if current > 1:
            new_page = current - 1
            if self.on_page_change:
                self.on_page_change(new_page)
            self._update_display()

    def _next_page(self):
        current = self.get_current_page()
        total = self.get_total_pages()
        if current < total:
            new_page = current + 1
            if self.on_page_change:
                self.on_page_change(new_page)
            self._update_display()

    # ── API công khai để component khác gọi ──────────────────────────────

    def refresh(self):
        """Cập nhật lại giao diện phân trang (gọi khi danh sách video thay đổi)"""
        self._update_display()

    def set_page(self, page: int):
        """Chuyển đến trang cụ thể và cập nhật giao diện"""
        total = self.get_total_pages()
        if 1 <= page <= total:
            if self.on_page_change:
                self.on_page_change(page)
            self._update_display()