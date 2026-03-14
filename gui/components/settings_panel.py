# gui/components/settings_panel.py
"""
Panel cài đặt bên phải: đường dẫn lưu, định dạng, ngôn ngữ, checkbox, nút hành động
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from gui.components.settings_dialog import SettingsDialog
from gui.styles import COLORS, FONTS, SIZES
from gui.components.rounded_button import RoundedButton


class SettingsPanel(tk.Frame):
    def __init__(self, master, config, on_download_callback=None, **kwargs):
        super().__init__(master, bg=COLORS["panel_bg"], **kwargs)
        self.config = config
        self.on_download = on_download_callback

        self._create_path_section()
        self._create_format_section()
        self._create_language_section()
        self._create_stt_section()
        self._create_checkboxes()
        self._create_action_buttons()

    def _create_path_section(self):
        tk.Label(
            self,
            text="Đường dẫn lưu file download",
            bg=COLORS["panel_bg"],
            font=FONTS["bold"],
            fg=COLORS["text"]
        ).pack(anchor=tk.W, padx=15, pady=(10, 3))

        path_frame = tk.Frame(self, bg=COLORS["panel_bg"])
        path_frame.pack(fill=tk.X, padx=15, pady=(0, 8))

        entry_bg = tk.Frame(path_frame, bg=COLORS["input_bg"])
        entry_bg.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.path_entry = tk.Entry(
            entry_bg,
            font=FONTS["default"],
            relief=tk.FLAT,
            bg=COLORS["input_bg"],
            fg=COLORS["text"],
            borderwidth=0
        )
        self.path_entry.pack(fill=tk.X, padx=8, pady=6)
        self.path_entry.insert(0, self.config.get("download_path", "./downloads"))

        RoundedButton(
            path_frame,
            text="...",
            command=self._browse_path,
            bg="#e0e0e0",
            fg=COLORS["text"],
            width=40,
            height=SIZES["small_button"],
            radius=SIZES["small_radius"]
        ).pack(side=tk.RIGHT, padx=(6, 0))

    def _create_format_section(self):
        tk.Label(
            self,
            text="Định dạng file download",
            bg=COLORS["panel_bg"],
            font=FONTS["bold"],
            fg=COLORS["text"]
        ).pack(anchor=tk.W, padx=15, pady=(10, 3))

        format_frame = tk.Frame(self, bg=COLORS["panel_bg"])
        format_frame.pack(fill=tk.X, padx=15, pady=(0, 8))

        self.format_combo = ttk.Combobox(
            format_frame,
            values=["best", "1080p", "720p", "480p", "audio only", "worst"],
            width=20,
            state='readonly',
            font=FONTS["default"]
        )
        self.format_combo.set("best")
        self.format_combo.pack(side=tk.LEFT, fill=tk.X, expand=True)

    def _create_language_section(self):
        lang_frame = tk.Frame(self, bg=COLORS["panel_bg"])
        lang_frame.pack(fill=tk.X, padx=15, pady=(0, 8))

        # ── Ngôn ngữ phụ đề ──────────────────────────────────────────────
        sub_frame = tk.Frame(lang_frame, bg=COLORS["panel_bg"])
        sub_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))

        tk.Label(
            sub_frame,
            text="Ngôn ngữ phụ đề",
            bg=COLORS["panel_bg"],
            font=FONTS["bold"],
            fg=COLORS["text"]
        ).pack(anchor=tk.W, pady=(0, 3))

        self.subtitle_options = [
            ("vi,en",     "Tiếng Việt + English"),
            ("en",        "English"),
            ("en-US",     "English (Mỹ)"),
            ("en-GB",     "English (Anh)"),
            ("fr",        "Français (Pháp)"),
            ("de",        "Deutsch (Đức)"),
            ("es",        "Español (Tây Ban Nha)"),
            ("it",        "Italiano (Ý)"),
            ("pt",        "Português (Bồ Đào Nha)"),
            ("pt-BR",     "Português (Brazil)"),
            ("nl",        "Nederlands (Hà Lan)"),
            ("ru",        "Русский (Nga)"),
            ("pl",        "Polski (Ba Lan)"),
            ("sv",        "Svenska (Thụy Điển)"),
            ("da",        "Dansk (Đan Mạch)"),
            ("no",        "Norsk (Na Uy)"),
            ("fi",        "Suomi (Phần Lan)"),
            ("el",        "Ελληνικά (Hy Lạp)"),
            ("cs",        "Čeština (Séc)"),
            ("hu",        "Magyar (Hungary)"),
            ("ro",        "Română (Romania)"),
            ("bg",        "Български (Bulgaria)"),
            ("hr",        "Hrvatski (Croatia)"),
            ("uk",        "Українська (Ukraine)"),
            ("ar",        "العربية (Ả Rập)"),
            ("hi",        "हिन्दी (Ấn Độ)"),
            ("ja",        "日本語 (Nhật Bản)"),
            ("ko",        "한국어 (Hàn Quốc)"),
            ("zh-Hans",   "简体中文 (Trung Quốc giản thể)"),
            ("zh-Hant",   "繁體中文 (Trung Quốc phồn thể)"),
        ]

        subtitle_displays = [disp for _, disp in self.subtitle_options]

        self.subtitle_combo = ttk.Combobox(
            sub_frame,
            values=subtitle_displays,
            width=30,
            state='readonly',
            font=FONTS["default"]
        )
        self.subtitle_combo.set("Tiếng Việt + English")
        self.subtitle_combo.pack(fill=tk.X, pady=(2, 0))

        # ── Ngôn ngữ âm thanh ────────────────────────────────────────────
        audio_frame = tk.Frame(lang_frame, bg=COLORS["panel_bg"])
        audio_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(8, 0))

        tk.Label(
            audio_frame,
            text="Ngôn ngữ âm thanh",
            bg=COLORS["panel_bg"],
            font=FONTS["bold"],
            fg=COLORS["text"]
        ).pack(anchor=tk.W, pady=(0, 3))

        self.audio_options = [
            (None,        "--- Mặc định (tự động chọn) ---"),
            ("vi",        "Tiếng Việt"),
            ("en",        "English"),
            ("en-US",     "English (Mỹ)"),
            ("en-GB",     "English (Anh)"),
            ("fr",        "Français"),
            ("de",        "Deutsch"),
            ("es",        "Español"),
            ("it",        "Italiano"),
            ("pt",        "Português"),
            ("pt-BR",     "Português (Brazil)"),
            ("ru",        "Русский"),
            ("ja",        "日本語"),
            ("ko",        "한국어"),
            ("zh-Hans",   "简体中文"),
        ]

        audio_displays = [disp for _, disp in self.audio_options]

        self.audio_combo = ttk.Combobox(
            audio_frame,
            values=audio_displays,
            width=30,
            state='readonly',
            font=FONTS["default"]
        )
        self.audio_combo.set("--- Mặc định (tự động chọn) ---")
        self.audio_combo.pack(fill=tk.X, pady=(2, 0))

    def _create_stt_section(self):
        tk.Label(
            self,
            text="Số thứ tự bắt đầu",
            bg=COLORS["panel_bg"],
            font=FONTS["bold"],
            fg=COLORS["text"]
        ).pack(anchor=tk.W, padx=15, pady=(8, 3))

        self.stt_entry = tk.Entry(
            self,
            font=FONTS["default"],
            width=10,
            bg=COLORS["input_bg"],
            relief=tk.FLAT
        )
        self.stt_entry.pack(anchor=tk.W, padx=15, pady=(0, 8))
        self.stt_entry.insert(0, "1")

    def _create_checkboxes(self):
        checkbox_frame = tk.Frame(self, bg=COLORS["panel_bg"])
        checkbox_frame.pack(fill=tk.X, padx=15, pady=(0, 10))

        self.download_video_var = tk.BooleanVar(value=True)
        self.download_thumbnail_var = tk.BooleanVar(value=True)
        self.download_subtitle_var = tk.BooleanVar(value=False)
        self.pot_var = tk.BooleanVar(value=self.config.get("pot_provider_enabled", True))

        tk.Checkbutton(
            checkbox_frame, text="Video", variable=self.download_video_var,
            bg=COLORS["panel_bg"], font=FONTS["default"]
        ).pack(side=tk.LEFT, padx=(0, 12))

        tk.Checkbutton(
            checkbox_frame, text="Thumbnail", variable=self.download_thumbnail_var,
            bg=COLORS["panel_bg"], font=FONTS["default"]
        ).pack(side=tk.LEFT, padx=(0, 12))

        tk.Checkbutton(
            checkbox_frame, text="Phụ đề", variable=self.download_subtitle_var,
            bg=COLORS["panel_bg"], font=FONTS["default"]
        ).pack(side=tk.LEFT, padx=(0, 12))

        # tk.Checkbutton(
        #     checkbox_frame, text="PO Token", variable=self.pot_var,
        #     bg=COLORS["panel_bg"], font=FONTS["bold"], fg=COLORS["primary"]
        # ).pack(side=tk.LEFT, padx=(20, 0))

    def _create_action_buttons(self):
        button_frame = tk.Frame(self, bg=COLORS["panel_bg"])
        button_frame.pack(fill=tk.X, padx=15, pady=(0, 10))

        RoundedButton(
            button_frame,
            text="✎ CHỈNH SỬA",
            command=self._edit_settings,
            bg="#9e9e9e",
            width=120,
            height=SIZES["button_height"],
            radius=SIZES["rounded_radius"]
        ).pack(side=tk.LEFT, padx=(0, 8))

        RoundedButton(
            button_frame,
            text="⬇ DOWNLOAD",
            command=self._on_download,
            bg=COLORS["success"],
            width=120,
            height=SIZES["button_height"],
            radius=SIZES["rounded_radius"]
        ).pack(side=tk.LEFT)

    # ── Các hàm xử lý sự kiện ────────────────────────────────────────────

    def _browse_path(self):
        folder = filedialog.askdirectory()
        if folder:
            self.path_entry.delete(0, tk.END)
            self.path_entry.insert(0, folder)

    def _edit_settings(self):
        """Mở dialog chỉnh sửa cấu hình nâng cao"""
        def on_save(updated_config):
            # Cập nhật config trong panel (nếu cần)
            self.config.update(updated_config)
            # Có thể cập nhật UI nếu cần, ví dụ: checkbox PO Token
            self.pot_var.set(updated_config.get("pot_provider_enabled", False))

        dialog = SettingsDialog(self, self.config, on_save_callback=on_save)
        dialog.show()  # Hiển thị và chờ

    def _on_download(self):
        if self.on_download:
            self.on_download()

    # ── Getter để lấy giá trị cài đặt ───────────────────────────────────

    def get_subtitle_language(self):
        selected_display = self.subtitle_combo.get()
        for code, display in self.subtitle_options:
            if display == selected_display:
                return code
        return "en"  # fallback an toàn

    def get_audio_language(self):
        selected_display = self.audio_combo.get()
        for code, display in self.audio_options:
            if display == selected_display:
                return code
        return None

    def get_format(self):
        return self.format_combo.get()

    def get_start_stt(self):
        try:
            return int(self.stt_entry.get().strip())
        except (ValueError, TypeError):
            return 1

    def get_download_options(self):
        return {
            'path': self.path_entry.get().strip() or "./downloads",
            'format': self.get_format(),
            'subtitle_lang': self.get_subtitle_language(),
            'audio_lang': self.get_audio_language(),
            'start_stt': self.get_start_stt(),
            'video': self.download_video_var.get(),
            'thumbnail': self.download_thumbnail_var.get(),
            'subtitle': self.download_subtitle_var.get(),
            'pot_enabled': self.pot_var.get(),
        }