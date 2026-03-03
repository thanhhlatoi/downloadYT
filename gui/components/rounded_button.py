# gui/components/rounded_button.py
import tkinter as tk
from gui.styles import COLORS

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