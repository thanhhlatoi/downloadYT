# gui/components/url_input_section.py
import tkinter as tk
from tkinter import scrolledtext
from gui.styles import COLORS, FONTS, SIZES
from gui.components.rounded_button import RoundedButton  # giả sử bạn tách RoundedButton ra

class UrlInputSection(tk.Frame):
    def __init__(self, master, on_add_callback=None, **kwargs):
        super().__init__(master, bg=COLORS["panel_bg"], **kwargs)
        
        tk.Label(self, text="Tải xuống video", bg=COLORS["panel_bg"],
                 font=FONTS["bold"], fg=COLORS["text"]).pack(anchor=tk.W, padx=15, pady=(15, 8))
        
        text_container = tk.Frame(self, bg="#f9f9f9")
        text_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 10))
        
        self.url_text = scrolledtext.ScrolledText(
            text_container, height=4, font=FONTS["default"], wrap=tk.WORD,
            relief=tk.FLAT, bg="#f9f9f9", padx=6, pady=6
        )
        self.url_text.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        btn_container = tk.Frame(self, bg=COLORS["panel_bg"])
        btn_container.pack(side=tk.BOTTOM, pady=10)
        
        self.add_button = RoundedButton(
            btn_container, text="+ THÊM VIDEO", command=self._on_add,
            bg=COLORS["success"], width=140, height=SIZES["button_height"], radius=SIZES["rounded_radius"]
        )
        self.add_button.pack()
        
        self.on_add = on_add_callback

    def _on_add(self):
        if self.on_add:
            self.on_add(self.url_text.get("1.0", tk.END).strip())