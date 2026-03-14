# gui/components/settings_dialog.py
import tkinter as tk
from tkinter import ttk, messagebox
from gui.styles import COLORS, FONTS, SIZES
from gui.components.rounded_button import RoundedButton
from config import save_config

class SettingsDialog:
    """Dialog cấu hình nâng cao cho phép chỉnh sửa các tham số tải"""

    def __init__(self, parent, config, on_save_callback=None):
        """
        Args:
            parent: cửa sổ cha (tk.Tk hoặc tk.Toplevel)
            config: dict chứa cấu hình hiện tại
            on_save_callback: hàm được gọi sau khi lưu thành công (nhận config mới)
        """
        self.parent = parent
        self.config = config.copy()  # làm việc trên bản sao
        self.on_save_callback = on_save_callback
        self.result = None

        self._create_dialog()

    def _create_dialog(self):
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("Cấu hình nâng cao")
        self.dialog.geometry("500x450")
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        self.dialog.configure(bg=COLORS["panel_bg"])

        # Center dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (500 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (450 // 2)
        self.dialog.geometry(f'+{x}+{y}')

        # Frame chính có padding
        main_frame = tk.Frame(self.dialog, bg=COLORS["panel_bg"], padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # --- Các control ---
        row = 0

        # 1. Số luồng tải đồng thời
        tk.Label(main_frame, text="Số video tải cùng lúc:",
                 bg=COLORS["panel_bg"], font=FONTS["bold"]).grid(row=row, column=0, sticky=tk.W, pady=5)
        self.concurrent_var = tk.IntVar(value=self.config.get("max_concurrent", 3))
        tk.Spinbox(main_frame, from_=1, to=10, textvariable=self.concurrent_var,
                   width=10, font=FONTS["default"]).grid(row=row, column=1, sticky=tk.W, padx=10, pady=5)
        row += 1

        # 2. Giới hạn băng thông
        tk.Label(main_frame, text="Giới hạn băng thông:",
                 bg=COLORS["panel_bg"], font=FONTS["bold"]).grid(row=row, column=0, sticky=tk.W, pady=5)
        self.bandwidth_options = [
            ("Không giới hạn", ""),
            ("512 KB/s", "512K"),
            ("1 MB/s", "1M"),
            ("2 MB/s", "2M"),
            ("5 MB/s", "5M"),
            ("10 MB/s", "10M"),
        ]
        # Tìm giá trị hiện tại
        current_bw = self.config.get("bandwidth_limit", "")
        # Lấy display tương ứng
        display_list = [disp for disp, _ in self.bandwidth_options]
        default_disp = "Không giới hạn"
        for disp, val in self.bandwidth_options:
            if val == current_bw:
                default_disp = disp
                break
        self.bandwidth_var = tk.StringVar(value=default_disp)
        self.bandwidth_combo = ttk.Combobox(main_frame, textvariable=self.bandwidth_var,
                                            values=display_list, state="readonly", width=20)
        self.bandwidth_combo.grid(row=row, column=1, sticky=tk.W, padx=10, pady=5)
        # Map display -> value
        self.bandwidth_map = {disp: val for disp, val in self.bandwidth_options}
        row += 1

        # 3. Chế độ ưu tiên
        tk.Label(main_frame, text="Chế độ ưu tiên:",
                 bg=COLORS["panel_bg"], font=FONTS["bold"]).grid(row=row, column=0, sticky=tk.W, pady=5)
        self.priority_options = [
            ("Theo thứ tự nhập", "sequential"),
            ("Video ngắn trước", "short_first"),
            ("Video dài trước", "long_first"),
        ]
        current_prio = self.config.get("priority_mode", "sequential")
        prio_display_list = [disp for disp, _ in self.priority_options]
        default_prio_disp = next(disp for disp, val in self.priority_options if val == current_prio)
        self.priority_var = tk.StringVar(value=default_prio_disp)
        self.priority_combo = ttk.Combobox(main_frame, textvariable=self.priority_var,
                                           values=prio_display_list, state="readonly", width=20)
        self.priority_combo.grid(row=row, column=1, sticky=tk.W, padx=10, pady=5)
        self.priority_map = {disp: val for disp, val in self.priority_options}
        row += 1

        # 4. Số lần retry khi lỗi
        tk.Label(main_frame, text="Số lần retry:",
                 bg=COLORS["panel_bg"], font=FONTS["bold"]).grid(row=row, column=0, sticky=tk.W, pady=5)
        self.retry_var = tk.IntVar(value=self.config.get("retry_count", 3))
        tk.Spinbox(main_frame, from_=0, to=10, textvariable=self.retry_var,
                   width=10, font=FONTS["default"]).grid(row=row, column=1, sticky=tk.W, padx=10, pady=5)
        row += 1

        # 5. Retry cho fragment
        tk.Label(main_frame, text="Fragment retry:",
                 bg=COLORS["panel_bg"], font=FONTS["bold"]).grid(row=row, column=0, sticky=tk.W, pady=5)
        self.frag_retry_var = tk.IntVar(value=self.config.get("fragment_retries", 10))
        tk.Spinbox(main_frame, from_=0, to=20, textvariable=self.frag_retry_var,
                   width=10, font=FONTS["default"]).grid(row=row, column=1, sticky=tk.W, padx=10, pady=5)
        row += 1

        # 6. Tự động bật PO Token (checkbox)
        self.pot_var = tk.BooleanVar(value=self.config.get("pot_provider_enabled", False))
        tk.Checkbutton(main_frame, text="Bật PO Token (chống chặn YouTube)",
                       variable=self.pot_var, bg=COLORS["panel_bg"],
                       font=FONTS["default"]).grid(row=row, column=0, columnspan=2, sticky=tk.W, pady=5)
        row += 1

        # --- Frame chứa nút ---
        btn_frame = tk.Frame(main_frame, bg=COLORS["panel_bg"])
        btn_frame.grid(row=row, column=0, columnspan=2, pady=20)

        # Nút Lưu
        self.save_btn = RoundedButton(
            btn_frame,
            text="Lưu cấu hình",
            command=self._save,
            bg=COLORS["success"],
            width=120,
            height=SIZES["button_height"],
            radius=SIZES["rounded_radius"]
        )
        self.save_btn.pack(side=tk.LEFT, padx=5)

        # Nút Hủy
        self.cancel_btn = RoundedButton(
            btn_frame,
            text="Hủy",
            command=self._cancel,
            bg="#9e9e9e",
            width=80,
            height=SIZES["button_height"],
            radius=SIZES["rounded_radius"]
        )
        self.cancel_btn.pack(side=tk.LEFT, padx=5)

    def _save(self):
        """Thu thập dữ liệu và lưu"""
        # Cập nhật config từ các control
        self.config["max_concurrent"] = self.concurrent_var.get()
        selected_bw_disp = self.bandwidth_var.get()
        self.config["bandwidth_limit"] = self.bandwidth_map.get(selected_bw_disp, "")
        selected_prio_disp = self.priority_var.get()
        self.config["priority_mode"] = self.priority_map.get(selected_prio_disp, "sequential")
        self.config["retry_count"] = self.retry_var.get()
        self.config["fragment_retries"] = self.frag_retry_var.get()
        self.config["pot_provider_enabled"] = self.pot_var.get()

        # Lưu vào file
        save_config(self.config)

        # Thông báo
        messagebox.showinfo("Thông báo", "Đã lưu cấu hình!")

        # Gọi callback nếu có
        if self.on_save_callback:
            self.on_save_callback(self.config)

        self.dialog.destroy()

    def _cancel(self):
        self.dialog.destroy()

    def show(self):
        """Hiển thị dialog và chờ đóng"""
        self.dialog.wait_window()
        return self.config if hasattr(self, 'config') else None