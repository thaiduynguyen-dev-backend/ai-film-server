> **LEGACY (ver 30):** không dùng cho ver 31 (không đuôi, không khung cuối). Xem `v31-mau-vang.md`.

# Cách kết clip: đuôi tham chiếu cho mọi clip (ver 14)

Ver 14 bỏ cách chọn kiểu A hoặc B theo ĐIỂM NỐI (skill kịch bản cũ không còn). Quy tắc thay thế, người dùng đã chốt:

## 1. Khi nào có đuôi
- **Mọi clip có clip sau cùng cảnh** kết bằng **đuôi tham chiếu 1 giây**: kể cả clip cuối tập khi tập sau mở liền cùng cảnh. Biết được qua cột **Nối tiếp** của tab Kịch bản tách (LIEN_TIEP hoặc CAT) và bảng "Chuyển tập" của báo cáo đầu vào.
- **Không đuôi:** clip cuối cảnh khi cảnh sau đổi địa điểm hoặc thời điểm (CAT: có thẻ thời gian, đổi nơi), và clip cuối phim. Khi đó chạy `kiem_prompt.py --clip TnC.. --last-clip none` để bỏ lỗi E15 (thiếu đuôi). Cảnh mới không dùng khung cuối clip trước (nó kéo cảnh cũ vào).

## 2. Đuôi là gì
- 1 giây cuối (0,8 đến 1,2 giây), wide, tĩnh, **không thoại, không sự kiện truyện**, cùng trạm với ảnh đầu của chính clip; bạn cắt ở hậu kỳ.
- Đuôi phải cho thấy **đủ mọi người và vật** mà clip sau cần xuất hiện, đúng vị trí, tư thế, đồ đang cầm (tay nào). Khoảnh khắc cuối của tập (dòng △ cuối) nằm ở **shot kể chuyện ngay trước đuôi**, vì đuôi không có sự kiện.
- Khung cuối của đuôi là ảnh đầu (chỉ tham khảo vị trí) cho clip sau. Shot 1 clip sau khác shot kể chuyện cuối của clip trước (ngay trước đuôi) cả trạm lẫn cỡ cảnh, và nên khác cả khung đuôi (`khung-prompt-video.md` mục 4, `kiem_noi_clip.py`).

## 3. Câu treo cuối tập (gợi ý, không phải luật)
Kịch bản của người dùng đã viết khoảnh khắc cuối tập (dòng △ cuối). Mình dựng đúng khoảnh khắc đó ở shot kể chuyện cuối, nên:
- Cận mặt hoặc insert ở đỉnh cảm xúc ngay trước đuôi nếu kịch bản đóng băng ở nét mặt hoặc một vật (ví dụ tay đè lên tờ giấy).
- Không thêm tình tiết, không thêm chữ "to be continued", không fade; cắt cứng ở cuối đuôi (hậu kỳ lo).
- Nhịp co lại về cuối: shot trước ngắn dần, shot cận đỉnh cảm xúc giữ lâu hơn (xem `nhip.md`).

## 4. Độ tin cậy
Đuôi tham chiếu 1 giây đã chạy trong phim Reverse (ver 8 trở đi). Việc dùng đuôi cho **mọi** clip kể cả cuối tập là quy tắc ver 14 `[đang thử]`.
