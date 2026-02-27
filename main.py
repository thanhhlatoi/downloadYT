 # main.py
from downloaders.txt_downloader import TxtDownloader
from downloaders.base_downloader import BaseDownloader  # để dùng cho channel
from core.yt_dlp_wrapper import build_channel_cmd
from config import YT_DLP_PATH
from pathlib import Path

def main():
    print("YouTube Downloader Pro")
    print("1: Tải từ links.txt (song song)")
    print("2: Tải từ kênh/playlist với range STT")
    mode = input("Chọn chế độ (1/2): ").strip()

    folder = input("Thư mục lưu: ").strip()
    if not folder:
        print("Thư mục không được để trống!")
        return
    Path(folder).mkdir(parents=True, exist_ok=True)

    if not Path(YT_DLP_PATH).exists():
        print("Không tìm thấy yt-dlp.exe!")
        return

    if mode == "1":
        downloader = TxtDownloader()
        downloader.download(folder)
    elif mode == "2":
        channel = input("Link kênh: ").strip()
        start = int(input("STT bắt đầu: "))
        end = int(input("STT kết thúc: "))
        cmd = build_channel_cmd(channel, start, end, folder)
        base = BaseDownloader()
        base.total = end - start + 1
        base.run_command(cmd, "[Channel Batch]")
    else:
        print("Chế độ không hợp lệ!")

    print(f"\nKết quả: Thành công {base.completed or downloader.completed}/{base.total or downloader.total}")
    print("Xem chi tiết trong download.log")

if __name__ == "__main__":
    main()