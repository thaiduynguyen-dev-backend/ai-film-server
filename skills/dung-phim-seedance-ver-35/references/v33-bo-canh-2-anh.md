# Bối cảnh bằng hai ảnh góc phòng (ver 33)

**Đã chạy thật** (Phongnghi tập 3, Bietthu tập 4). Thay bộ ba ảnh Trái/Phải/Sau của ver 31 và mọi thử nghiệm ảnh plate, ảnh 360 (đều bị bỏ: méo, thiếu độ phân giải, vật biến dạng khi nhét cả phòng vào một khung).

## Bộ ảnh
- **Ảnh A:** một góc phòng (ví dụ góc cửa/cửa sổ nhìn chéo về lò sưởi và tường giá sách). Tạo trước, không đính kèm.
- **Ảnh B:** góc đối diện (nhìn chéo về cửa và tường cửa sổ). **Tạo từ A** (đính kèm A, nói "same room, same objects") và ghi rõ **mặt bàn nào quay về máy**: mặt trơn hay mặt ngăn kéo. Không dùng la bàn: dùng vật mốc (door wall, window wall, fireplace wall, bookshelf wall).
- Cặp A/B phải khớp ở bàn (mặt trơn/mặt ngăn kéo, đầu bàn), ghế (cùng phía ngăn kéo), đèn (cùng góc bàn), cửa sổ, giá sách, thảm. Hình học thực tế là: mặt thấy ở A là mặt đối diện với mặt thấy ở B.

## Kiểm
1. Spec (`VATMOC`, `PHONG_THUOCTINH`, `PHONG_ANH`): `python scripts/kiem_phong.py SPEC --prompt A=fileA --prompt B=fileB` (P01 la bàn; P02 mọi vật mốc được ít nhất một góc thấy; P03 vật thấy được phải nhắc; P04 mặt bàn quay về máy; P05 khai báo khớp hình học).
2. Ảnh: đối chiếu chéo A và B bằng mắt: đếm vật cố định, vị trí tương đối, mặt bàn, hướng ghế, ánh sáng. Sai thì tạo lại B từ A với câu hoán đổi cụ thể; **không sửa A khi B chưa duyệt xong** vì A là gốc. Nếu A sai và B đúng, tạo lại A từ B.
3. Duyệt xong mới tạo storyboard. Đặt `Đã duyệt` cả hai ảnh (hàng xanh).

## Prompt ảnh phòng
Khối LOCATION (mô tả từ vật mốc, mỗi vật cố định đúng một lần, không có người, không chữ), CAMERA VIEW (eye level 1.5 m, góc phòng nào, nhìn chéo về đâu, các tường nào thấy được), Lighting (nguồn sáng theo vật). Ảnh B có dòng "ATTACHED IMAGE: ... same room" trước.

## Vẫn dùng ảnh bối cảnh trong prompt video
Cả hai ảnh nằm trong khối tham chiếu (`@BietthuGocA`, `@BietthuGocB`); shot gọi tên ảnh nào mô tả đúng phòng nhìn từ góc đó. Hậu cảnh từng shot lấy từ storyboard, không để mô hình tự chọn.
