# gui/components/__init__.py (SỬA)
from .header import HeaderFrame
from .url_input_section import UrlInputSection
from .settings_panel import SettingsPanel
from .video_table import VideoTable
from .pagination_bar import PaginationBar  
from .log_panel import LogPanel
from .rounded_button import RoundedButton
from .settings_dialog import SettingsDialog  # ✅ Thêm import dialog

__all__ = [
    'HeaderFrame',
    'UrlInputSection', 
    'SettingsPanel',
    'VideoTable',
    'PaginationBar',  # ✅ Giữ nguyên tên class
    'LogPanel',
    'RoundedButton',
    'SettingsDialog',  # ✅ Export dialog
]