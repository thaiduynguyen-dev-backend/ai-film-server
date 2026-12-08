# Ảnh tham chiếu nhân vật, bố cục ver 35

**Phạm vi (người dùng chốt):** bố cục mới chỉ cho **nhân vật MỚI từ tập 6 trở đi**. Ảnh nhân vật đã tạo (tập 1 đến 5) giữ nguyên, không tạo lại; tập 5 vẫn theo bố cục cũ. Trang phục mới hoặc trạng thái cơ thể mới của nhân vật cũ: mặc định tạo từ sheet gốc và giữ **bố cục của sheet gốc** (xem mục 4) trừ khi người dùng bảo khác. Ảnh mẫu của người dùng: `assets/mau_bo_cuc_anh_nhan_vat_v35.png`. Mục 3 của `anh.md` (bố cục ver 15/25) chỉ còn áp dụng cho sheet cũ và biến thể của chúng.

## 1. Bố cục (một ảnh 16:9, nền xám trung tính phẳng, ba ô cạnh nhau, hai vạch dọc xám nhạt mảnh)
| Ô | Chiều ngang | Nội dung |
|---|---|---|
| 1 (trái) | khoảng 50% | Cận mặt lớn: đầu và vai, góc **ba phần tư**, mặt hơi quay trái, mắt hơi ngước, vẻ mặt trung tính; cao hết ô, tràn mép trái và mép dưới; cả đầu nằm trong ô; thấy cổ áo và đỉnh vai |
| 2 (giữa) | khoảng 25% | Toàn thân **chính diện, KHÔNG có đầu và cổ** (kiểu ma-nơ-canh vô hình): cổ áo mở trên nền trống, thân từ cổ áo đến giày, hai tay buông, thấy cả hai bàn tay, chân đứng phẳng |
| 3 (phải) | khoảng 25% | Toàn thân **sau lưng, CÓ đầu** (thấy tóc, tai, gáy), từ đỉnh đầu đến giày, nền trống trên đầu và dưới giày |
Ô 2 và ô 3 cùng tỉ lệ, cùng chiều cao, cùng đường sàn; không ai chạm mép ô. Không chữ, không nhãn, không đạo cụ, chỉ có bóng tiếp xúc rất nhẹ dưới giày.

## 2. Quy trình
1. Nhân vật mới lấy dữ liệu từ bảng **NV_MOI** trong gói Jenova (prompt hỏi Jenova đã yêu cầu; cột: nhan_vat, ten_asset, tuoi_nhom, goc_net_mat, chieu_cao_build, dau_hieu, kinh_mat, bo_trang_phuc, mo_ta_en, anh_sang). Mẫu: `assets/mau_nv_moi.md`. Thiếu hồ sơ thì script từ chối sinh prompt.
2. `python scripts/sinh_anh_nhan_vat_v35.py --nguon GOI.md --nhan-vat TÊN --out prompt.txt --json anh.json` (`--bo` để chọn bộ trang phục).
3. `python scripts/kiem_anh_nhan_vat_v35.py prompt.txt --goi goi_ngu_canh.md` phải ĐẠT (I01–I09): đủ ba ô, ô 2 vắng đầu, ô 3 có đầu, ô 1 ba phần tư, nền xám, không chữ, **đồ tháo được không nằm trong ảnh nhân vật** (từ khóa đạo cụ lấy từ bảng DAOCU), kính chỉ có khi `kinh_mat = fixed`, tiếng Anh.
4. Đưa prompt trong khối code (một lần copy). Xlsx: `add-images --json anh.json` (hàng hồng cho tới khi duyệt).
5. Bộ trang phục khác của cùng nhân vật: đính kèm sheet gốc, giữ mặt, tóc, thân và bố cục của sheet đó; chỉ đổi trang phục (prompt ở `anh.md` mục 4, nếu sheet gốc là bố cục ver 35 thì thay mô tả bố cục bằng "three panels: three-quarter face close-up on the left, headless front full body in the middle, back full body with head on the right").
6. Nhóm đồng phục: một sheet cho một người đại diện; prompt video ghi số người và đồng phục chung.

## 3. Duyệt ảnh (bảng một dòng mỗi tiêu chí, Đã duyệt hoặc Cần tạo lại kèm prompt sửa một thứ)
1. Đúng ba ô, tỉ lệ khoảng 2:1:1, nền xám phẳng, không chữ/nhãn/viền lạ.
2. Ô 1: cận mặt ba phần tư, nét mặt đúng hồ sơ (gốc, da, mắt, lông mày, mũi, hàm, tóc), dấu hiệu cố định đúng phía (sẹo bên trái hay phải theo thân người).
3. Ô 2: thật sự không có đầu và cổ (không có mảnh cổ lơ lửng), thấy hai bàn tay, giày, không cầm gì.
4. Ô 3: có đầu từ phía sau, kiểu tóc khớp ô 1.
5. Trang phục ô 2 và ô 3 khớp nhau và khớp mô tả (cổ áo, cúc, túi, nếp quần, giày); không có đồ tháo được.
6. Tỉ lệ cơ thể ô 2 và ô 3 như nhau, cùng đường sàn.
7. Kính: có ở cả ba ô nếu `fixed`, không có nếu không.
Duyệt xong tô xanh (`update-image`, `recolor-images`) và ghi `du_lieu` (dữ liệu thực tế đọc từ ảnh).

## 4. Rủi ro đã biết (theo dõi ở video đầu tiên có nhân vật này, ghi `nhat-ky-thu-nghiem.md`)
- Ô 2 không có đầu: ver 25 từng ghi ba toàn thân cắt cổ khiến video ra người mất đầu (clip 2 tập 1). Bố cục ver 35 giữ đầu ở ô 1 và ô 3 để giảm rủi ro, nhưng **chưa kiểm chứng bằng video**. Nếu video ra người mất đầu hoặc sai đầu: quay lại bố cục có đầu ở cả ba (biến thể đủ đầu trong `anh.md` mục 3) và ghi vào Nhật ký.
- Kiểm tra bằng script chỉ đọc prompt, không đọc ảnh: duyệt ảnh là việc của Claude theo bảng ở mục 3.
