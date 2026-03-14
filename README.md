# YouTube Downloader Pro

Công cụ tải video YouTube hàng loạt với yt-dlp, hỗ trợ 2 chế độ chính:
- Tải từ file `links.txt` (song song, nhanh)
- Tải từ kênh/playlist với khoảng số thứ tự (range STT)

Tích hợp retry khi lỗi, skip tự động nếu fail, log chi tiết, và cấu trúc code module hóa để dễ bảo trì/fix bug.

**Tác giả**: Thanh (Hà Nội)  
**Ngày tạo**: Tháng 2/2026  
**Mục đích**: Tải video chất lượng 480p (H.264), phụ đề tiếng Anh (.srt), thumbnail, tương thích Premiere Pro/CapCut.

## Tính năng chính

- **Chế độ 1**: Đọc danh sách link từ `links.txt` → tải song song (4 video cùng lúc)
- **Chế độ 2**: Nhập link kênh + STT bắt đầu/kết thúc → tải theo thứ tự playlist
- Tự động retry 3 lần khi lỗi mạng/video bị chặn
- Skip và ghi log nếu vẫn fail sau retry
- Hỗ trợ cookies (đăng nhập YouTube nếu cần)
- Tạo tên file theo số thứ tự + tiêu đề (tùy chỉnh output template)
- Log đầy đủ: `download.log` (thành công) + `error.log` (lỗi chi tiết)

## Yêu cầu hệ thống

- Windows (đã test trên Win 10/11)
- Python 3.8+ (khuyến nghị 3.10+)
- yt-dlp.exe (đã có sẵn trong dự án)
- ffmpeg.exe (để merge video + audio + sub)
- File `cookies.txt` (nếu tải video giới hạn độ tuổi hoặc private)

## Cài đặt & Chuẩn bị

1. **Cài Python** (nếu chưa có): Tải từ https://www.python.org (chọn Add to PATH khi cài)
2. **Kiểm tra đường dẫn** trong file `config.py`:
   - `YT_DLP_PATH`
   - `FFMPEG_PATH`
3. **Chuẩn bị file `cookies.txt`** (tùy chọn):
   - Export từ trình duyệt (extension Get cookies.txt LOCALLY hoặc EditThisCookie)
   - Đặt cùng thư mục với script
4. **Tạo file `links.txt`** (cho chế độ 1):
   - Mỗi dòng 1 link YouTube
   - Có thể comment bằng `#`

## Cấu trúc thư mục
# Cách 1: Gõ python main.py (không tham số)
python main.py

# Cách 2: Gõ python main.py --gui
python main.py --gui