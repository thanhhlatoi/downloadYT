# gui/components/log_panel.py
import tkinter as tk
from tkinter import scrolledtext
from gui.styles import COLORS, FONTS, SIZES

class LogPanel(tk.Frame):
    def __init__(self, master, log_queue=None, **kwargs):
        super().__init__(master, bg=COLORS["panel_bg"], height=SIZES["log_height"], **kwargs)
        self.pack_propagate(False)
        
        self.log_queue = log_queue
        
        # Label
        tk.Label(self, text="Log hoạt động:", bg=COLORS["panel_bg"], 
                font=FONTS["bold"], fg=COLORS["text"]).pack(anchor=tk.W, padx=10, pady=(5, 2))
        
        # Text area
        self.log_text = scrolledtext.ScrolledText(
            self, height=4, font=FONTS["log"], wrap=tk.WORD,
            bg=COLORS["input_bg"], relief=tk.FLAT
        )
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
    
    def add_log(self, message: str):
        """Thêm log mới"""
        self.log_text.insert(tk.END, message + '\n')
        self.log_text.see(tk.END)
    
    def clear(self):
        """Xóa toàn bộ log"""
        self.log_text.delete('1.0', tk.END)