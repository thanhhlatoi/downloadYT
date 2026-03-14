#!/usr/bin/env python3
"""
YouTube Downloader với PO Token
"""

import argparse
import logging
import sys
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('downloader.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

def setup_argparse():
    parser = argparse.ArgumentParser(description="YouTube Downloader")
    parser.add_argument("--gui", action="store_true", help="Chạy giao diện đồ họa")
    
    subparsers = parser.add_subparsers(dest="command")
    
    # Txt parser
    txt_parser = subparsers.add_parser("txt", help="Tải từ links.txt")
    txt_parser.add_argument("--folder", "-o", default="./downloads")
    
    # Channel parser
    channel_parser = subparsers.add_parser("channel", help="Tải từ kênh")
    channel_parser.add_argument("--url", "-u", required=True)
    channel_parser.add_argument("--start", "-s", type=int, default=1)
    channel_parser.add_argument("--end", "-e", type=int, required=True)
    channel_parser.add_argument("--folder", "-o", default="./downloads")
    
    # Config parser
    config_parser = subparsers.add_parser("config", help="Cấu hình")
    config_parser.add_argument("--pot", choices=["on", "off"])
    
    # Check parser
    subparsers.add_parser("check-pot", help="Kiểm tra POT")
    
    return parser

def run_gui():
    """Chạy GUI"""
    try:
        gui_path = Path(__file__).parent / "GUI"
        if gui_path.exists():
            sys.path.insert(0, str(gui_path))
        
        from gui_integrated import main as gui_main
        logger.info("🖥️ Đang khởi động GUI...")
        gui_main()
    except ImportError as e:
        logger.error(f"❌ Không tìm thấy GUI: {e}")
        logger.error("Vui lòng đảm bảo file gui_integrated.py trong thư mục GUI/")

def main():
    parser = setup_argparse()
    args = parser.parse_args()
    
    if args.gui or not args.command:
        run_gui()
        return
    
    # Xử lý CLI commands
    if args.command == "check-pot":
        from core.pot_provider import POTProviderManager
        from config import load_config
        manager = POTProviderManager(load_config())
        if manager.check_health():
            logger.info("✅ POT provider đang chạy")
        else:
            logger.warning("❌ POT provider không hoạt động")
    
    elif args.command == "config" and args.pot:
        from config import load_config, save_config
        config = load_config()
        config["pot_provider_enabled"] = (args.pot == "on")
        save_config(config)
        logger.info(f"Đã {'bật' if args.pot=='on' else 'tắt'} PO Token")
    
    elif args.command == "txt":
        from downloaders.smart_downloader import SmartDownloader
        SmartDownloader().download_from_txt(args.folder)
    
    elif args.command == "channel":
        from downloaders.smart_downloader import SmartDownloader
        SmartDownloader().download_from_channel(args.folder, args.url, args.start, args.end)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("\n👋 Tạm biệt!")
    except Exception as e:
        logger.exception(f"Lỗi: {e}")