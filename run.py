# run.py
#!/usr/bin/env python3
"""
Script chạy GUI từ thư mục gốc
"""
import sys
from pathlib import Path

# Thêm thư mục hiện tại vào path
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

try:
    from gui.main_window import main
    print("🚀 Đang khởi động YouTube Downloader GUI...")
    print(f"📁 Thư mục làm việc: {current_dir}")
    main()
except ImportError as e:
    print(f"❌ Lỗi import: {e}")
    print("\n🔍 Kiểm tra cấu trúc thư mục:")
    print(f"  - Thư mục hiện tại: {current_dir}")
    print(f"  - Các thư mục con: {[p.name for p in current_dir.iterdir() if p.is_dir()]}")
    input("\nNhấn Enter để thoát...")