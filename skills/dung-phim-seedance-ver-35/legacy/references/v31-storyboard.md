# Storyboard outline (ver 31)

**Độ tin cậy: [GIẢ THUYẾT].** Mới thử với clip 7 (hai bản vẽ đầu có thêm tường, tranh, cửa; kết quả video không theo bản vẽ về hướng quay và hậu cảnh). Bản đơn giản (chỉ người và vật mốc) **chưa chạy**. Không bật làm mặc định cho đến khi có clip dùng tốt; khi chưa dùng, bỏ dòng storyboard trong khối tham chiếu và không đính kèm ảnh.

## Nguồn ý tưởng
Video "Cập nhật phương pháp tạo video Seedance 2.5" (từ khoảng 3:08): ảnh storyboard vẽ chì chi tiết làm Seedance bị nhiễm style vẽ chì; dùng **outline cực đơn giản** (nét đen mảnh, nền trắng, không bóng, không chi tiết mặt) và **khai báo kỹ vai trò** ("chỉ dùng cho góc máy, bố cục, vị trí nhân vật; không copy style vẽ").

## Quy tắc của skill
1. **Vẽ chỉ người và vật mốc.** Vật mốc là **một vật cố định** của cảnh (cái bàn, quầy, giường) để định vị nhân vật: trước hay sau, đầu nào, cách mấy bước, hướng quay. Không vẽ tường, tranh, cửa, ghế, thảm.
2. **Một ô dọc 9:16 cho mỗi shot**, xếp thành **một hàng ngang** trong một ảnh; tỉ lệ ảnh theo số shot: 2 ô 6:5; 3 ô 16:9; 4 ô 9:4; 5 ô 14:5; 6 ô 7:2; 7 ô 4:1; 8 ô 9:2. ChatGPT không tạo được tỉ lệ quá dài thì chọn tỉ lệ ngang gần nhất, ô giữ 9:16.
3. **Mỗi ô là bố cục mở đầu của shot** (nói "opening composition", **không** nói "first frame" hay "starting frame": Dreamina sẽ hiểu là ảnh đầu của video).
4. **Vai trò trong prompt video:** chỉ góc máy và vị trí tương đối của nhân vật. Vì bản vẽ có thể sai, vị trí quan trọng vẫn có chữ trong shot (câu ngắn theo vật mốc).
5. **Storyboard thay `KhungViTri` và `KhungTrangThai`** (ảnh trích từ video). Lý do: mô hình chép ảnh khung cuối rất mạnh, kể cả góc quay và các lỗi trong ảnh, nên đuôi và shot đầu bị kéo về trạng thái sai (clip 5, 6). Vị trí đầu clip lấy từ **Sổ trạng thái** (kết quả cuối clip trước), không từ khung video.
6. **Trạng thái mang sang** (cầm tay, vật trong tay) storyboard tối giản không vẽ nổi: dùng một câu chữ ở shot 1.

## Làm thế nào
1. Chọn vật mốc của cảnh (ghi trong Sổ bối cảnh, cột Ghi chú, hoặc đầu tab Storyboard).
2. Lập đặc tả `assets/storyboard_spec_mau.json`: `people` (nét hình dáng), `anchor`, `panels` (mỗi shot một câu: cỡ cảnh, máy ở đâu, ai đứng đâu so với vật mốc và nhau, hướng quay, độ cao máy).
3. `python scripts/sinh_storyboard.py --spec sb.json --out sb_prompt.txt` ra prompt tiếng Anh để dán vào ChatGPT, kèm ảnh nhân vật và ảnh bối cảnh có vật mốc (chỉ để nhận ra ai là ai).
4. Người dùng gửi ảnh về: Claude kiểm theo danh sách: đúng số ô; không màu, không bóng, không chi tiết mặt; không có tường, tranh, cửa, ghế, thảm; vị trí từng người so với vật mốc đúng với ô; hướng quay đúng.
5. Đặt tên `Storyboard<Clip>` (ví dụ `StoryboardT2C07`), đính kèm cùng ảnh nhân vật và ảnh bối cảnh.

## Rủi ro đã biết
- Ô trắng (số ô lẻ, hàng thừa) bị đọc thành "cảnh trắng": chỉ vẽ đúng số ô.
- Mô hình có thể copy lưới, khung ô hoặc nét vẽ: nếu thấy, lùi về từng ảnh riêng cho mỗi shot (như video hướng dẫn).
- ChatGPT hay thêm chi tiết (tường, đồ vật, mặt). Nói rõ "Draw ONLY the people and the <vật mốc> and nothing else".
