# core/pot_provider.py
import subprocess
import time
import requests
import logging
import platform
import sys
import os
from pathlib import Path
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class POTProviderManager:
    """Quản lý PO Token provider - Hỗ trợ đóng gói PyInstaller"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.provider_process: Optional[subprocess.Popen] = None
        self.provider_url = config.get("pot_server_url", "http://127.0.0.1:4416")
        self.provider_port = int(self.provider_url.split(":")[-1])
        self.is_windows = platform.system() == "Windows"
        
        # Xác định đường dẫn cơ sở (quan trọng khi đóng gói)
        if getattr(sys, 'frozen', False):
            # Đang chạy từ file .exe đóng gói
            self.base_dir = Path(sys._MEIPASS)
            logger.info(f"📦 Chạy từ bản đóng gói, base_dir = {self.base_dir}")
        else:
            # Đang chạy từ source code
            self.base_dir = Path(__file__).parent.parent
            logger.info(f"💻 Chạy từ source code, base_dir = {self.base_dir}")
        
        self.provider_dir = self.base_dir / "bgutil-ytdlp-pot-provider"
        self.batch_file = self.base_dir / "start_provider.bat"
        
        # Kiểm tra Node.js khi khởi tạo
        self.node_available = self._check_node()
        
    def _check_node(self) -> bool:
        """Kiểm tra Node.js có sẵn không"""
        try:
            result = subprocess.run(
                ["node", "--version"],
                check=True,
                capture_output=True,
                text=True,
                timeout=5
            )
            node_version = result.stdout.strip()
            logger.info(f"✅ Node.js {node_version}")
            return True
        except (subprocess.CalledProcessError, FileNotFoundError, subprocess.TimeoutExpired):
            logger.warning("⚠️ Node.js không được cài đặt")
            return False
    
    def check_health(self) -> bool:
        """Kiểm tra provider có hoạt động không"""
        try:
            response = requests.get(f"{self.provider_url}/health", timeout=2)
            return response.status_code == 200
        except Exception:
            return False
    
    def _ensure_provider_files(self) -> bool:
        """Đảm bảo các file provider tồn tại"""
        if not self.provider_dir.exists():
            logger.error(f"❌ Không tìm thấy thư mục provider tại {self.provider_dir}")
            logger.info("📥 Vui lòng tải provider từ: https://github.com/Brainicism/bgutil-ytdlp-pot-provider")
            return False
        return True
    
    def start_with_node(self) -> bool:
        """Khởi động provider bằng Node.js"""
        if not self.node_available:
            logger.error("❌ Không thể khởi động provider: Node.js chưa được cài đặt")
            return False
        
        if not self._ensure_provider_files():
            return False
        
        logger.info("🚀 Đang khởi động POT provider bằng Node.js...")
        
        server_dir = self.provider_dir / "server"
        main_file = server_dir / "build" / "main.js"
        
        # Kiểm tra xem đã build chưa
        if not main_file.exists():
            logger.info("🔨 Chưa có file build, cần build provider trước...")
            
            # Nếu đang ở chế độ đóng gói, không thể build (vì thiếu npm)
            if getattr(sys, 'frozen', False):
                logger.error("❌ Trong bản đóng gói, provider phải được build sẵn từ trước.")
                logger.info("💡 Vui lòng tải bản provider đã được build sẵn hoặc chạy từ source.")
                return False
            
            # Nếu đang ở chế độ phát triển, thử build
            try:
                logger.info("📦 Đang cài đặt dependencies (npm install)...")
                subprocess.run(["npm", "install"], cwd=str(server_dir), check=True, capture_output=True, timeout=60)
                logger.info("⚙️ Đang build (tsc)...")
                subprocess.run(["npx", "tsc"], cwd=str(server_dir), check=True, capture_output=True, timeout=60)
                logger.info("✅ Build thành công!")
            except Exception as e:
                logger.error(f"❌ Lỗi build: {e}")
                return False
        
        # Tạo file batch (chỉ trên Windows)
        if self.is_windows:
            with open(self.batch_file, "w", encoding='utf-8') as f:
                f.write(f'''@echo off
title PO Token Provider
echo === PO TOKEN PROVIDER ===
echo.
cd /d "{server_dir}"
echo Dang chay provider tai {self.provider_url}
echo.
echo NHAN CTRL+C DE DUNG PROVIDER
echo.
node build/main.js --port {self.provider_port}
pause
''')
            
            # Chạy provider trong cửa sổ mới
            logger.info(f"🪟 Mở cửa sổ mới cho provider...")
            self.provider_process = subprocess.Popen(
                [str(self.batch_file)],
                shell=True,
                creationflags=subprocess.CREATE_NEW_CONSOLE
            )
        else:
            # Trên Linux/Mac, chạy trong background
            cmd = ["node", str(main_file), "--port", str(self.provider_port)]
            self.provider_process = subprocess.Popen(
                cmd,
                cwd=str(server_dir),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            logger.info(f"🐧 Đã khởi động provider với PID {self.provider_process.pid}")
        
        # Đợi khởi động
        logger.info("⏳ Đợi provider khởi động (tối đa 15 giây)...")
        for i in range(15):
            time.sleep(1)
            if self.check_health():
                logger.info(f"✅ POT provider đã sẵn sàng!")
                return True
        
        logger.error("❌ Provider không phản hồi sau 15 giây")
        return False
    
    def start(self) -> bool:
        """Khởi động provider (phiên bản đóng gói-friendly)"""
        # Nếu đã chạy, return True
        if self.check_health():
            logger.info("✅ POT provider đang chạy")
            return True
        
        # Nếu đang trong môi trường đóng gói và chưa có provider, thông báo lỗi thân thiện
        if getattr(sys, 'frozen', False):
            if not self._ensure_provider_files():
                logger.warning("⚠️ POT provider không khả dụng trong bản này")
                logger.info("💡 Để sử dụng PO Token, hãy:")
                logger.info("   1. Cài đặt Node.js (https://nodejs.org)")
                logger.info("   2. Tải provider từ: https://github.com/Brainicism/bgutil-ytdlp-pot-provider")
                logger.info("   3. Giải nén vào thư mục: bgutil-ytdlp-pot-provider/")
                logger.info("   4. Chạy file start_provider.bat trước khi dùng tool")
                return False
        
        # Thử khởi động bằng Node.js
        return self.start_with_node()
    
    def stop(self):
        """Dừng provider nếu đang chạy"""
        if self.provider_process:
            logger.info("🛑 Đang dừng provider...")
            if self.is_windows:
                self.provider_process.terminate()
            else:
                self.provider_process.terminate()
            self.provider_process.wait(timeout=5)
            self.provider_process = None
            logger.info("✅ Đã dừng provider")