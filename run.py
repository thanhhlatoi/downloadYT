# run.py
#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
YouTube Downloader Pro
Main entry point
"""

import sys
import os
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

if __name__ == "__main__":
    # Check for required files
    if not os.path.exists("yt-dlp.exe"):
        print("⚠️  yt-dlp.exe not found in current directory")
        print("📥 Download from: https://github.com/yt-dlp/yt-dlp/releases")
    
    # Run the application
    from gui.main_window import main
    main()