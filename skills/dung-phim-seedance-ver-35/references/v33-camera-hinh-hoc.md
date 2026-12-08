# Camera theo hình học (ver 33)

Bổ sung cho `camera.md`. Mục tiêu: mỗi shot có góc máy, cỡ cảnh, chuyển động **tính được** từ spec và kiểm được bằng `kiem_hinh_hoc.py`.

## Quy tắc
1. **Không dùng la bàn.** Máy và người định vị bằng vật mốc, mét, độ cao, ống kính.
2. **Mỗi shot một chuyển động máy.** Mặc định phòng kín: **slow push-in ending on <điểm kết>** (mặt, tay, vật). Khác: pull-out chậm (kết cảnh, lộ bối cảnh), handheld nhẹ (hoảng loạn, sốc), follow shot (người di chuyển, kèm "ending on"), pan nhỏ, tilt. **Không orbit, không đi quãng dài qua phòng.** Camera tĩnh chỉ khi ghi `held static because <lý do>` (kiểm M15, M19).
3. **Ống kính khung dọc 9:16:** 28 mm ≈ 46°, 35 mm ≈ 38°, 50 mm ≈ 27°, 85 mm ≈ 16°. Rộng khung ở khoảng cách d = 2·d·tan(hfov/2). Hai người đứng khoảng cách > 2 m không vừa 35 mm ở 1.5 m: tách hai shot. Hai người đứng trong 9:16: knee-up hoặc rộng hơn.
4. **Máy nghiêng dốc** chỉ thấy sàn hoặc bàn, không thấy tường: không khai hậu cảnh là tường.
5. **Hậu cảnh theo phía máy.** Hậu cảnh của người là vật mốc nằm phía sau họ theo hướng nhìn của máy, từ trái sang phải; `sinh_storyboard_v33.py` tính ra danh sách.
6. **Loại vật không mong muốn khỏi khung:** khai `khong_duoc_thay` (ví dụ cửa); nếu hình học cho thấy lọt vào khung thì đổi vị trí máy hoặc ống kính. Prompt thêm "no door or door frame in the frame" khi cần. Máy đặt cách cửa dưới 1 m là RỦI RO (đã gặp ở T4C04 shot 1 bản đầu: cửa lọt khung).
7. **Đường nối hai người.** Hai shot liền nhau của cùng một cặp nói chuyện nên ở cùng một phía của đường nối hai người (H06), trừ khi ghi `cat_duong = 1`. Shot qua vai gần như nằm trên đường nối nên không bị tính.
8. **Thời lượng shot tối thiểu** = 1 s + số từ thoại / 3 (H05). Mỗi shot tối đa một người nói. Clip 4 đến 15 s. Clip lẻ (sửa một shot) tối thiểu 4 s.

## Máy trong và ngoài phòng
Máy đặt sát hoặc sau tường (ví dụ "sau vai Martha" khi Martha ngồi sát lò sưởi) mô hình vẫn dựng được, nhưng hậu cảnh sau máy có thể lẫn. Script in RỦI RO; chấp nhận khi có lý do và đã xem được video.

## Cỡ cảnh theo mục đích
Xem bảng "chức năng kịch tính → shot" ở `v33-kich-tinh.md`.

## Ver 34: cỡ cảnh, góc máy, chuyển động, chức năng
- `co_canh_loai` kiểm theo cao khung (H07) và số người (H10): hai người đứng ở khung dọc cần medium hoặc rộng hơn, trừ shot qua vai (`goc_may = qua_vai`, người gần máy đánh dấu `~`, H13).
- `goc_may` kiểm theo `nghieng_do` (H08): ngang_mat ≤ 12°, cao ≥ 12°, top_down ≥ 70°, thap: máy ≤ 1.1 m và không chúc xuống. Góc máy mang ý nghĩa quyền lực: thấp = người đang thắng thế, cao = người bị dồn.
- `chuc_nang_kich_tinh` mỗi shot, shot cuối clip phải đọng lại (H12); không ba shot liền cùng cỡ (H11).
- `ly_do_chon` giải thích vì sao chọn cỡ, góc, chuyển động.
