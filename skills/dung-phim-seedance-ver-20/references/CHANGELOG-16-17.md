# Từ ver 16 sang ver 17

Nguyên nhân: clip T1C01 của bản v11 sinh ra sai chỗ đứng ở shot 6; ver 16 báo 0 lỗi cho cả 6 clip T1. Nhịp T1 cũng chậm so với phim mẫu.

## Điều đã chốt
1. Làm bản mới ver 17 từ ver 16 (không sửa ver 15, 16).
2. Bỏ xoay trạm G01 (xóa `kiem_goc_may.py`).
3. Tab ẩn **Đặc tả** bắt buộc: `sinh_prompt.py` ghi đặc tả mỗi clip, `kiem_noi_clip.py` so vị trí theo đó.
4. Bỏ mã cũ (chế độ legacy theo cột Quy tắc); cột "Cảnh báo" đổi thành **"Rủi ro còn mở"** (file cũ vẫn đọc được).
5. Chỉ có ERROR hoặc ĐẠT: bỏ WARN và INFO ở mọi script.

## Thay đổi chính
- **Vị trí bám kịch bản:** K17 (cùng ô), K18 (đuôi chỉ kế thừa), K19 (không tọa độ trong prompt), K20 (mọi vị trí có nguồn); K14 lên ERROR; thêm "Left to right across the frame" tự động.
- **Nhịp:** `kiem_nhip.py` có mã N01 đến N04, ngưỡng ở `assets/nguong.json` (thoại ít nhất 1,8 từ/giây truyện ở ver 17; nâng lên 2,5 ở ver 18); `do_video.py` đo video thật.
- **Chia thời lượng tập:** `doc_kich_ban.py plan N` và bước 5.0 trong SKILL.md (cổng duyệt).
- **Gọn:** bỏ K11, K12, K16 và các W; mã E15 đến E25 thay cho W cũ; `so_thoai.py` thiếu hoặc sai thứ tự thoại thành ERROR; `xlsx_tools.py add-video` mặc định quy tắc v17.
- **Hồi quy:** `tests/data/T1C01_v11.txt` (ca thật) phải bị K17, K19, N01 bắt.

## Hạn chế
- Ngưỡng nhịp và mô hình thời gian rút từ **hai** video mẫu: là giả thuyết, cần thêm mẫu.
- Công cụ kiểm chỗ trùng ô và nguồn, **không kiểm được ý nghĩa**: vị trí có đúng ý kịch bản hay không vẫn do Claude (Phản biện) và xem khung thật của video.
- Bản v11 T1 (6 clip, 75 giây) sẽ không qua N01, K17, K19; cần chia lại bằng `plan` khi làm lại.
