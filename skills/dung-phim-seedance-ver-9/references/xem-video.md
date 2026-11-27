# Xem video người dùng gửi (Bước 6)

Khi người dùng gửi file video của một clip: kiểm theo thứ tự dưới đây rồi báo đạt, lệch, sai. Độ tin cậy: quy trình đã dùng thật (T1C01 đến T1C04).

## 1. Quy trình
1. **Thời lượng và cỡ khung:** `ffprobe -v error -show_entries format=duration:stream=width,height -of default=nw=1 FILE`. So với thời lượng prompt (T1C01 ra 10 giây thay vì 12 giây).
2. **Ảnh ghép khung hình:** `ffmpeg -v error -y -i FILE -vf "fps=1.5,scale=190:-1,tile=7x4" -frames:v 1 sheet.png`, rồi xem ảnh. Với đoạn nghi ngờ, trích riêng các khung bằng `-ss` và ghép bằng `hstack`.
3. **Đối chiếu từng shot với timeline:** vị trí, tư thế, hướng nhìn, nền (đúng ảnh địa điểm?), đồ cầm, trạng thái đồ vật, phản ứng giữa các nhân vật, mốc cắt.
4. **Khung cuối thật:** mô tả bằng mắt (ai ở đâu, tư thế, tay cầm gì, vật ở đâu). Khung cuối thật có thể khác kế hoạch (T1C04: Baker tay buông thay vì đang chỉ tay). **START STATE của clip sau lấy từ khung cuối thật**, rồi chạy `kiem_noi_clip.py`.
5. **Nhịp thật:** đếm cú cắt bằng `ffmpeg -hide_banner -i FILE -vf "select='gt(scene,0.12)',showinfo" -an -f null - 2>&1 | grep -o "pts_time:[0-9.]*"` (clip AI cần ngưỡng thấp, khoảng 0,12; video mẫu cắt rõ dùng 0,30). So với `nhip.md`.
6. **Báo:** theo mẫu đạt, lệch, sai kèm mốc giây; nói rõ phần nào là suy đoán.

## 2. Giới hạn
- Video người dùng gửi có thể độ phân giải thấp (ví dụ 480x854): không kiểm được chi tiết nhỏ (dấu bướm, sẹo, chữ trên đạo cụ).
- Không nghe được audio: không duyệt giọng, không kiểm nội dung lời thoại, chỉ kiểm khẩu hình mở đóng khi nhìn được.
- Phát hiện cú cắt bằng ngưỡng có thể bỏ sót cú cắt mượt trong clip AI.


## 3. Danh sách kiểm video theo shot
Với mỗi clip video thật, ghi vào Sổ chuẩn (`add-canon`, `add-presence`) các mục sau, rồi so với `In frame:` của prompt:
1. **Ai trong khung, ai ngoài khung** ở từng shot và ở khung cuối: ghi vào tab **Khung cuối thật** (`add-frame`), mỗi clip mỗi nhân vật một dòng (TRONG hay NGOAI, tay trái, tay phải, vị trí, tư thế). Đây là **nguồn duy nhất**; dòng `Hiện diện <Tên>` trong Sổ chuẩn (`add-presence`) chỉ dùng khi chưa có dòng nào trong bảng này.
2. **Tay:** mỗi tay đang chạm hoặc cầm gì, **trái hay phải theo thân người**, và ở cạnh nào của khung. Khác prompt thì ghi. **Khung cuối thật là frame cuối của đuôi** nếu clip có đuôi (đuôi bị cắt ở hậu kỳ nhưng frame cuối của nó là ảnh đầu clip sau); ghi thêm **bên khung** (left|center|right), **hướng mặt** (trên khung) và **nền sau lưng** (tường hay vật phía sau) cho từng nhân vật trong bảng Khung cuối thật.
3. **Vị trí và tư thế** (mét nếu đo được), hướng mặt, chân, vật trong tay.
4. **Vật lạ hoặc người lạ** xuất hiện không có trong prompt (ghi rõ shot và giây).
5. **Cảnh trí:** lửa, đồng hồ (vị trí kim), đèn, thứ đã thay đổi.
6. **Thời gian chết:** shot nào giữ nguyên quá 3 giây.
7. **Trạm máy thật** (video có đúng ảnh địa điểm đã nêu không).
Mục nào chưa nhìn rõ ghi "Chưa xác nhận ..." (mục bắt đầu bằng "Chưa xác nhận"): skill kịch bản không được dùng làm điều kiện đầu cảnh cho đến khi người dùng xác nhận.
