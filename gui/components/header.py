# gui/components/header.py
import tkinter as tk
from gui.styles import COLORS, FONTS, SIZES

class HeaderFrame(tk.Frame):
    def __init__(self, master, pot_status_callback=None, **kwargs):
        super().__init__(master, bg=COLORS["primary"], height=SIZES["header_height"], **kwargs)
        self.pack_propagate(False)
        
        # Icon + Title
        tk.Label(self, text="⌂", bg=COLORS["primary"], fg="white",
                 font=FONTS["title"]).pack(side=tk.LEFT, padx=(15, 5))
        
        tk.Label(self, text="Youtube Downloader", bg=COLORS["primary"], fg="white",
                 font=FONTS["header"]).pack(side=tk.LEFT, padx=(0, 15))
        
        # PO Token status
        self.pot_status_label = tk.Label(
            self,
            text="⏳ Đang kiểm tra PO Token...",
            bg=COLORS["primary"],
            fg="white",
            font=FONTS["bold"]
        )
        self.pot_status_label.pack(side=tk.RIGHT, padx=15, pady=8)
        
        self.pot_callback = pot_status_callback

    def update_pot_status(self, online: bool):
        if online:
            text = "✅ PO Token: ONLINE"
            color = "lightgreen"
        else:
            text = "⚠️ PO Token: OFFLINE"
            color = "yellow"
        self.pot_status_label.config(text=text, fg=color)