 # downloaders/channel_downloader.py
from .base_downloader import BaseDownloader
from core.yt_dlp_wrapper import build_channel_cmd
import logging

class ChannelDownloader(BaseDownloader):
    """
    Chế độ tải từ kênh/playlist với range STT (playlist-start đến playlist-end).
    Chỉ chạy một lệnh yt-dlp lớn cho toàn bộ range, không parallel nhiều batch.
    """
    def __init__(self):
        super().__init__()
        self.logger = logging.getLogger(__name__)

    def download(self, folder, channel_link, start_num, end_num):
        """
        Tải video từ kênh theo khoảng số thứ tự.
        
        Args:
            folder (str): Thư mục lưu video
            channel_link (str): Link kênh YouTube (ví dụ: https://www.youtube.com/@tenkenh)
            start_num (int): Số thứ tự video bắt đầu
            end_num (int): Số thứ tự video kết thúc
        """
        if start_num > end_num or start_num < 1:
            self.logger.error("Range STT không hợp lệ (start phải <= end và > 0)")
            return

        self.total = end_num - start_num + 1
        self.logger.info(f"Bắt đầu tải {self.total} video từ kênh: {channel_link}")
        self.logger.info(f"Range: STT {start_num} → {end_num} | Lưu vào: {folder}")

        # Xây dựng lệnh yt-dlp từ wrapper
        cmd = build_channel_cmd(channel_link, start_num, end_num, folder)

        # Chạy lệnh với retry logic từ base class
        label = f"[Channel {start_num}-{end_num}]"
        success = self.run_command(cmd, label)

        if success:
            self.logger.info(f"Hoàn tất batch kênh: {self.completed}/{self.total} thành công")
        else:
            self.logger.warning(f"Batch kênh có một số lỗi, xem error.log để biết chi tiết")