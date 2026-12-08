# Xem video người dùng gửi (Bước 6)

Khi người dùng gửi file video của một clip: kiểm theo thứ tự dưới đây rồi báo đạt, lệch, sai. Độ tin cậy: quy trình đã dùng thật (T1C01 đến T1C04).

## 1. Quy trình
1. **Thời lượng và cỡ khung:** `ffprobe -v error -show_entries format=duration:stream=width,height -of default=nw=1 FILE`. So với thời lượng prompt (T1C01 ra 10 giây thay vì 12 giây).
2. **Ảnh ghép khung hình:** `ffmpeg -v error -y -i FILE -vf "fps=1.5,scale=190:-1,tile=7x4" -frames:v 1 sheet.png`, rồi xem ảnh. Với đoạn nghi ngờ, trích riêng các khung bằng `-ss` và ghép bằng `hstack`.
3. **Đối chiếu từng shot với timeline:** vị trí, tư thế, hướng nhìn, nền (đúng ảnh địa điểm?), đồ cầm, trạng thái đồ vật, phản ứng giữa các nhân vật, mốc cắt.
4. **Khung cuối thật:** mô tả bằng mắt (ai ở đâu, tư thế, tay cầm gì, vật ở đâu). Khung cuối thật có thể khác kế hoạch (T1C04: Baker tay buông thay vì đang chỉ tay). **START STATE của clip sau lấy từ khung cuối thật**, rồi chạy `kiem_noi_clip.py`.
5. **Nhịp thật:** chạy `python scripts/do_video.py FILE` (điểm cắt, độ dài shot, cú cắt mỗi 10 giây, đoạn lặng từ 2 giây; thử `--cut 0.08` nếu nghi sót cú cắt) hoặc đếm bằng `ffmpeg -hide_banner -i FILE -vf "select='gt(scene,0.12)',showinfo" -an -f null - 2>&1 | grep -o "pts_time:[0-9.]*"` (clip AI cần ngưỡng thấp, khoảng 0,12; video mẫu cắt rõ dùng 0,30). So với `nhip.md`.
6. **Thứ tự trái sang phải:** với mỗi shot nhiều người, ghi thứ tự thật từ trái sang phải và so với dòng "Left to right across the frame" và `screen-...` của prompt. Lệch thì phân loại: (a) **prompt mâu thuẫn hoặc thiếu** (hai người cùng ô, vị trí do mình tự thêm, kịch bản không nói mà prompt không chọn): lỗi của prompt, sửa đặc tả và ghi `nguon`; (b) **prompt rõ mà mô hình làm khác**: lỗi mô hình, ghi Nhật ký, đổi một khối. Ca T1C01 shot 6 thuộc loại (a).
7. **Báo:** theo mẫu đạt, lệch, sai kèm mốc giây; nói rõ phần nào là suy đoán.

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


## 4. Phiếu đối chiếu từng dòng kịch bản (ver 18)
Sau bước 1 đến 7 ở trên, lập **Phiếu đối chiếu** (`so_bo_canh.py add --tab doi-chieu`): mỗi dòng kịch bản A, D, C của clip một dòng với Kết quả `Khớp`, `Lệch`, `Thiếu`, `Thừa`, Bằng chứng (khung hình, mốc giây), Phân loại lỗi (`Sổ`, `Ảnh`, `Prompt`, `Mô hình`), Cách sửa. Chi tiết và ví dụ: `truy-vet-kich-ban.md` mục 6.
Kèm **bảng đối chiếu bối cảnh** cho khung cuối và các shot rộng: với mỗi vật quan trọng (Sổ đồ vật), ghi vị trí trong sổ, vị trí trong video, khớp hay không; với mỗi người, đứng ở mặt nào của nội thất (bàn, quầy, cửa); có vật nhân đôi hoặc vật lạ không. Khác sổ thì phân loại: sổ sai ý kịch bản, ảnh sai, prompt mâu thuẫn hay mô hình tự đổi; mô hình tự đổi thì ghi Nhật ký và thử LAYOUT LOCK hoặc ảnh Master kèm theo (`bo-canh.md` mục 4). Cột Nền sau lưng và Bên khung của tab Khung cuối thật ghi kết quả này.

## Ver 22: trích khung từng shot
`python scripts/trich_khung.py VIDEO.mp4 --xlsx FILE.xlsx --clip T1C02 --out khung` (hoặc `--cuts 3.0,6.0`): mỗi shot 3 khung (đầu, giữa, cuối) và tờ `tam_anh.jpg`; in bảng số người Đặc tả khai. Nhìn từng khung đếm người và so với In frame: người thừa, người thiếu, người phản chiếu, người xuất hiện từ sau lưng. Ghi kết quả vào Phiếu đối chiếu (Thừa, Lệch). Công cụ chỉ chuẩn bị khung, không tự đếm.


## Ver 24: giọng và vị trí
- `python scripts/do_giong.py VIDEO --tail 1 [--xlsx F --clip T1C02]`: đoạn có tiếng, độ lệch mốc từng câu, ERROR D02 nếu có tiếng trong đuôi.
- Phiếu vị trí: trích khung cuối của từng shot bằng `trich_khung.py`, so từng người với Spacing của prompt (khoảng cách tới vật neo, cặp xa nhau, trái phải). Lỗi vị trí: ghi Sổ (xy sai), Prompt (Spacing thiếu hoặc mâu thuẫn) hay Mô hình (tự đổi), rồi thử đổi trạm đuôi sang trạm nhìn ngang.


## Ver 31: đối chiếu khung cuối với vật mốc
- Với mỗi shot, trích khung cuối rồi so với **bảng vị trí của Sổ trạng thái** theo **vật mốc** (cái bàn): ai trước hay sau, đầu nào, cách mấy bước, hướng mặt, đích nhìn, vật đang cầm.
- Khác bảng: **người dùng quyết** cập nhật Sổ cho khớp video hoặc chạy lại. Không tự sửa Sổ.
- Không còn khung cuối thật làm ảnh tham chiếu cho clip sau; vị trí đầu clip lấy từ Sổ.
- Kiểm hậu cảnh: shot quay về tường bên có đúng vật cố định (cửa đôi, tủ sách) không (không có ảnh Trái/Phải).
