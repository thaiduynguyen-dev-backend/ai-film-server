# Xem video và sửa một shot (ver 33)

Bổ sung cho `xem-video.md`. Không script nào đọc ảnh/video: Claude xem khung theo bảng.

## Quy trình
1. Trích 5 khung: đầu, giữa và cuối mỗi shot (`scripts/trich_khung.py` hoặc ffmpeg `-ss`). Với shot ngắn dưới 2 s lấy giữa.
2. Bảng xem mỗi shot: **ai thấy trong khung / đúng ma trận không / tay trái, tay phải / hướng nhìn / biểu cảm so DIENXUAT / máy chuyển động đúng không / hậu cảnh (có cửa, cửa sổ lọt không) / voice đúng người / ai nói**. Ghi mốc giây khi lỗi.
3. Phân loại lỗi: Prompt, Spec, Ảnh, Mô hình. Lỗi mới → vòng phản hồi (`v33-kich-tinh.md`).
4. Sửa **một shot**: dựng clip lẻ ≥ 4 s (Dreamina tối thiểu 4 s), chỉ khai hình, trạng thái đầu từ ma trận shot trước, máy mới nếu lỗi do góc; mẫu `assets/mau_vang_t4c04_clip_le_4s.txt`. Chỉ gắn giọng cho người **nói trong khung** (lỗi cũ: gắn cả hai giọng nên người im bị gán giọng). Cắt đoạn thừa khi ghép, ghi vào tab Ghép phim.
5. Xong ghi `add-log`, cập nhật xlsx (clip mới, đoạn cắt).

## Lỗi hay gặp (đã gặp)
Cửa lọt khung khi máy sát cửa → "no door or door frame in the frame" + đổi vị trí; mặt cười hoặc ngạc nhiên sai cảm xúc → mô tả mắt, hàm, môi trực tiếp; giọng nhầm người → voice chỉ cho người nói.

## Ver 34: xem cả tập
Sau khi từng clip đạt, lập bảng cả tập theo thứ tự ghép: (1) trạng thái cuối clip thật so với NOITAP/MATRAN của clip sau, (2) trang phục từng clip so với NV_BIBLE, (3) đạo cụ có xuất hiện đúng chỗ, (4) bí mật lộ đúng chỗ (BIMAT), (5) đường cảm xúc có biến chuyển và không lặp giữa các clip, (6) tiếng động có nguồn, không nhạc. Video thật khác kịch bản → ghi `ghi_chu_video` trong TAP_TOMTAT của gói ngữ cảnh.
