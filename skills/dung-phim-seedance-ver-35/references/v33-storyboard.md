# Storyboard (ver 33)

**Đã chạy thật** (ValoisHeir tập 3 clip 4–6, tập 4 clip 1–4): line art đen trắng **có nền và đạo cụ** cho video đúng góc máy, cỡ cảnh và hậu cảnh. Thay hoàn toàn phương pháp outline "chỉ người và vật mốc" của ver 31 (đã gỡ vào `legacy/`).

## Luật
1. **Số ô = số shot.** Mỗi ô là ảnh 9:16. Sheet một hàng ngang, tỉ lệ 9N:16 (4 ô = 9:4, 5 ô = 45:16, 6 ô = 27:8). **Tối đa 6 ô một sheet** (ChatGPT ra tối đa khoảng 3.5:1; 9 ô bị ép còn khoảng 0.30 thay vì 0.5625, đánh số sai, nội dung trôi). Clip hơn 6 shot: tách sheet, ô cuối sheet trước lặp lại làm ô đầu sheet sau.
2. **Mỗi ô khớp dòng shot** về vị trí máy (vật mốc, mét, độ cao), ống kính, cỡ cảnh, hướng nhìn, chuyển động và điểm kết.
3. **Chỉ vẽ cái camera nhìn thấy** (hình học tính từ spec). Vật hoặc người ngoài khung không vẽ.
4. **Kế thừa.** Vị trí, trạng thái đạo cụ giữ nguyên giữa các ô cho tới khi có sự kiện gây đổi (ví dụ ví ở bên tay trái Chloe thì mọi ô thấy ví vẫn thấy ví ở đó). Nguồn: ma trận (`v33-ma-tran-ke-thua.md`).
5. **Tay theo thân người** (LEFT/RIGHT) kèm phía màn hình; mỗi tay gắn vào vai trong khung, không mọc từ góc.
6. Đen trắng, mặt trống, không `@`, không la bàn, không tiếng Việt, đánh số `numbered exactly 1 to N`, `no duplicates`.
7. Dòng "Props, identical in every panel where they appear" khi đạo cụ xuất hiện từ 2 ô.
8. Đặt tên `Storyboard<Clip>` (ví dụ `StoryboardT4C02`). Đính kèm: ảnh nhân vật, hai ảnh phòng, đạo cụ có trong clip. Trong prompt video, dòng vai trò: dùng chỉ để lấy góc máy, khung, ai đứng đâu, hướng nhìn, hậu cảnh; không chép nét vẽ, viền, số.

## Quy trình
1. Spec đủ (SHOT, MATRAN, VATMOC, NHANVAT_DAOCU, có cột EN).
2. `python scripts/sinh_storyboard_v33.py SPEC --clip C --out-dir DIR`: ra prompt (bản chính) và bảng kiểm ảnh từng ô.
3. `python scripts/kiem_storyboard.py SPEC --clip C PROMPT.txt`: ĐẠT trước khi đưa người dùng. Prompt Jenova hoặc prompt viết tay chỉ dùng để đối chiếu.
4. Người dùng vẽ và gửi ảnh. `python scripts/cat_panel.py SHEET.png N --spec SPEC --clip C` cắt từng ô, in tỉ lệ (phải gần 0.5625) và bảng kiểm. Claude duyệt từng ô theo bảng nhân quả 11 mục (`v33-ma-tran-ke-thua.md`): ghi rõ ô nào sai, sai gì, bản sửa.
5. Ô sai thì tạo lại **cả sheet** (không sửa từng ô); prompt sửa nêu đúng điều sai (vị trí, tay, hướng nhìn) và đặt dòng "SAME camera, SAME framing, SAME desk layout as panel N" cho các ô dùng chung camera.

## Lỗi hay gặp của generator (đã gặp)
Camera bị vẽ sau lưng người cần thấy mặt; cánh tay mọc từ góc; ví và hồ sơ đổi chỗ giữa các ô; vật bị tô màu (bình xanh); chữ X thay nơ ruy băng; nhân vật cầm vật đã đặt xuống; hai ô trùng số. Từng lỗi đã có dòng chặn trong HEAD của prompt sinh tự động.

## Độ tin cậy
Hiệu quả đã kiểm bằng video (clip tập 4). Giới hạn 6 ô theo thử 9 ô trên ChatGPT; nếu công cụ khác ra được rộng hơn thì ghi ngưỡng mới ở đây.
