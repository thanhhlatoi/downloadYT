# core/pot_provider.py
import subprocess
import time
import requests
import logging
import platform
from pathlib import Path
from typing import Dict, Any

logger = logging.getLogger(__name__)

class POTProviderManager:
    """Quản lý PO Token provider"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.provider_process = None
        self.provider_url = config.get("pot_server_url", "http://127.0.0.1:4416")
        self.provider_port = int(self.provider_url.split(":")[-1])
        self.is_windows = platform.system() == "Windows"
        self.use_docker = config.get("pot_use_docker", False)
        self.base_dir = Path(__file__).parent.parent
        self.provider_dir = self.base_dir / "bgutil-ytdlp-pot-provider"
        
    def check_health(self) -> bool:
        """Kiểm tra provider có hoạt động không"""
        try:
            response = requests.get(f"{self.provider_url}/health", timeout=2)
            return response.status_code == 200
        except Exception:
            return False
    
    def start_with_node(self) -> bool:
        """Khởi động provider bằng Node.js"""
        logger.info("🚀 Đang khởi động POT provider bằng Node.js...")
        
        # Kiểm tra Node.js
        try:
            result = subprocess.run(["node", "--version"], check=True, capture_output=True, text=True)
            node_version = result.stdout.strip()
            logger.info(f"✅ Node.js {node_version}")
        except (subprocess.CalledProcessError, FileNotFoundError):
            logger.error("❌ Node.js chưa được cài đặt")
            return False
        
        server_dir = self.provider_dir / "server"
        main_file = server_dir / "build" / "main.js"
        
        # Build nếu chưa có
        if not main_file.exists():
            logger.info("🔨 Đang build provider...")
            try:
                subprocess.run(["npm", "install"], cwd=str(server_dir), check=True, capture_output=True)
                subprocess.run(["npx", "tsc"], cwd=str(server_dir), check=True, capture_output=True)
                logger.info("✅ Build thành công!")
            except Exception as e:
                logger.error(f"❌ Lỗi build: {e}")
                return False
        
        # Tạo file batch
        batch_file = self.base_dir / "start_provider.bat"
        with open(batch_file, "w", encoding='utf-8') as f:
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
        
        # Chạy provider
        logger.info(f"🪟 Mở cửa sổ mới cho provider...")
        subprocess.Popen(
            [str(batch_file)],
            shell=True,
            creationflags=subprocess.CREATE_NEW_CONSOLE if self.is_windows else 0
        )
        
        # Đợi khởi động
        logger.info("⏳ Đợi provider khởi động (10 giây)...")
        for i in range(10):
            time.sleep(1)
            if self.check_health():
                logger.info(f"✅ POT provider đã sẵn sàng!")
                return True
        
        logger.error("❌ Provider không phản hồi")
        return False
    
    def start(self) -> bool:
        """Khởi động provider"""
        if self.check_health():
            logger.info("✅ POT provider đang chạy")
            return True
        
        return self.start_with_node()