# Ảnh đạo cụ và giấy tờ (tách từ anh.md)

## 5. Đạo cụ và giấy tờ
### 5a. Đạo cụ thường (đơn giản)
Đạo cụ **đơn giản**: mỗi vật **một ảnh**, 16:9, vật nằm trọn trong khung ở **một góc nhìn 3/4 hơi từ trên xuống**, nền xám sáng phẳng, ánh sáng studio mềm. Không sheet nhiều ô, không nhiều góc, không ô chi tiết. (Mẫu theo các ảnh người dùng đã chốt: BanhKem, GayKiem, GayKiemRut, TachTra, AmTra, VoanDen, XeLan.)

Prompt mẫu (điền chỗ `{}`):
```
Create ONE image, 16:9 landscape: a clean reference photograph of a single prop on a plain flat light-grey seamless background.
THE PROP: {Name}: {what it is}, {size in centimeters and how it sits in a hand or on a table}, {material}, {shape and parts}, {color and finish}, {condition and wear}.
{If it has lettering: the lettering reads exactly "{verbatim text}" on {where}; draw every letter exactly as written.}
VIEW: a single three-quarter view from slightly above, the whole prop fully inside the frame with empty space around it; a long object lies diagonally across the frame.
Nothing else in the picture: no hand, no person, no other object, no logo, no text except the prop's own lettering; only a soft contact shadow under the prop.
Lighting: soft even studio light from the front-left, glossy surfaces showing gentle reflections and matte surfaces absorbing light, natural wear with no fake gloss, neutral grey background and natural muted colors, no neon.
```
- **Mỗi trạng thái của một vật là một ảnh riêng**, tên có hậu tố trạng thái: `GayKiem` (kiếm trong vỏ) và `GayKiemRut` (kiếm đã rút), hộp đóng và hộp mở, ly nguyên và ly vỡ. Ảnh trạng thái sau tạo từ ảnh đầu để giữ cùng một vật, đính kèm ảnh đầu và dùng:
```
ATTACHED IMAGE: the first state of the same prop ({TenAnhDau}). Keep the prop, its materials, details, scale, the view and the background exactly the same. Show it in this new state: {mô tả trạng thái, ví dụ: the blade drawn out of the scabbard and lying beside it}. Nothing else changes.
```
- Phụ kiện nhân vật mang (nhẫn, vương miện, màn che mặt...) cũng là đạo cụ riêng, đặt trên nền phẳng, không đặt lên người.
- Vật lớn (xe lăn, ghế) hay vật dài (kiếm): vẫn một ảnh, vật nằm trọn trong khung; ghi kích cỡ thật để model giữ tỉ lệ.

### 5b. Giấy tờ và vật có chữ (một ảnh, nhưng chi tiết hơn nhiều)
Giấy tờ, thư, hợp đồng, giấy chứng nhận, thẻ, bản đồ, tờ báo, tấm biển: những vật mà **chữ và họa tiết phải đọc được** khi cận cảnh. Vẫn là **một ảnh, một vật, một góc 3/4 hơi từ trên xuống, nền xám phẳng, 16:9**, giống đạo cụ thường (không sheet nhiều ô). Khác ở **độ chi tiết**: giấy tờ không được trông phẳng và "đồ họa" như một mẫu in (lỗi đã gặp: tờ giấy chứng nhận trông quá đơn giản). Nó phải trông như **một vật thật có chất liệu, tuổi và dấu vết sử dụng**. Prompt phải có đủ các lớp sau:
- **Chất liệu giấy:** loại giấy (cotton, giấy da, giấy báo, giấy bồi), sợi giấy nhìn thấy, độ dày, màu và độ ngả, kiểu mép (cắt thẳng, mép viền tay, xé, sờn).
- **Dấu vết sử dụng:** nếp gấp (chỗ nào, mấy nếp), vết ố, vết nước hay cà phê, góc quăn, mép sờn, lỗ ghim, mực loang. Độ cũ đúng với thế giới phim; mới thì ghi "crisp and new".
- **Chữ:** in hay viết tay, kiểu chữ, độ đậm không đều, mực loang; từng dòng cần đọc được **chép nguyên văn** kèm vị trí. Đoạn thân dài không cần đọc được thì tả là "small lines of text, not legible" (đề xuất, chưa kiểm chứng: model vẽ chữ dài hay sai chữ).
- **Lớp chồng nhau:** con dấu mực hoặc dấu nổi đè lên chữ (vị trí, đường kính, màu, độ đậm không đều, chữ trong dấu nếu cần đọc), chữ ký (nét mực, độ nghiêng), chữ viết tay bên lề.
- **Chi tiết vật lý:** viền hoa văn, hình chìm (watermark), ruy băng, sáp niêm phong, ghim, kẹp, giấy bồi, góc bo.
- **Cách đặt:** nằm phẳng, hơi quăn, gập ba, mở nửa chừng, cuộn có ruy băng; cả vật nằm trọn trong khung, có bóng đổ nhẹ.
- **Ver 14: chữ có trong bảng Chữ trên hình thì chép nguyên văn vào prompt ảnh của vật đó** (người dùng chốt vẽ chữ đúng kịch bản; chữ dài có nguy cơ méo, giả thuyết). **Khi giấy chỉ là đạo cụ không có nội dung trong kịch bản** (người xem không cần đọc chữ): tạo ảnh với "all text rendered as small unreadable lines, no legible words, a plain colored band instead of a header" và giữ hình dạng, viền, màu, nếp. Lý do: Dreamnia từng báo kiểm tra bản quyền vì chữ in trên giấy tờ trong ảnh tham chiếu (`kiem-duyet.md` mục 7, đang thử). Mặc định ver 14: vật có chữ trong kịch bản thì chữ đọc được, nguyên văn.

Prompt mẫu (điền chỗ `{}`):
```
Create ONE image, 16:9 landscape: a clean reference photograph of a single document on a plain flat light-grey seamless background.
THE DOCUMENT: {Name}: {what it is}, {size in centimeters}, {paper: material, visible fibers, weight, color and tone, edges}, {condition: folds (where, how many), creases, stains, foxing, curled or frayed corners, pin holes, ink bleed, or "crisp and new"}.
LAYOUT, top to bottom: {each block of the document with its position}.
TEXT, {printed / handwritten} as stated, the wording exactly as written, every letter drawn exactly: "{TEXT}" at {position} in {typeface style, relative size, color}; {repeat for every line that must be readable}. The remaining body lines are small and not legible.
LAYERS: {seal or stamp: position, diameter, color, uneven ink or embossed, overlapping which text}, {signature: where, ink stroke and slant}, {margin notes}, {border design, watermark, ribbon, wax, clip or pin}.
HOW IT LIES: {flat / slightly curled / folded in thirds / half unfolded / rolled with a ribbon}, the whole document inside the frame with empty space around it, a soft contact shadow under it.
VIEW: a single three-quarter view from slightly above.
Nothing else in the picture: no hand, no person, no other object, no logo, no text except the document's own text.
Lighting: soft even studio light from the front-left, paper absorbing light with a natural matte finish and visible fibers, ink slightly uneven, wax or embossing showing a gentle sheen, warm paper tones with one accent color, no neon.
```
- **Trạng thái và mặt khác là ảnh riêng, mỗi ảnh một vật một góc:** giấy gập và giấy mở (`ThuMatGap`, `ThuMatMo`), chưa ký và đã ký (`GiayKetHon`, `GiayKetHonDaKy`), mặt sau khi clip cần thấy (`GiayKetHonMatSau`), hai trang mở của sổ hay hộ chiếu (`HoChieuMo`). Ảnh sau tạo từ ảnh đầu, đính kèm ảnh đầu và dùng mẫu `ATTACHED IMAGE` của mục 5a.
- Tên asset: `GiayKetHon`, `ThuMat`, `HopDong`, `BanDo`.
