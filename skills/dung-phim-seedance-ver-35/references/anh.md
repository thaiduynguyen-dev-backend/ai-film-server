# Ảnh tham chiếu: quy tắc, prompt mẫu, cách duyệt

Ảnh tạo trên ChatGPT (người dùng tự tạo và tải lên), ảnh video tạo trên Dreamnia. Skill chỉ viết prompt ảnh và duyệt ảnh.

## Mục lục
1. Làm ảnh cho tài sản nào
2. Tên asset
3. Sheet nhân vật
4. Biến thể trang phục và trạng thái cơ thể
5. Đạo cụ
6. Bộ ảnh địa điểm (theo tài liệu location của Seedance)
7. Duyệt ảnh
8. Prompt sửa ảnh

## 1. Làm ảnh cho tài sản nào
- **Nhân vật và đạo cụ xuất hiện từ 2 lần trở lên** thì làm ảnh. Đếm theo **số lần vào khung hình**, không theo số clip (một clip nhiều shot, người đó vào khung ở hai shot khác nhau thì tính 2 lần). Ngoại lệ làm ảnh ngay từ lần đầu: đạo cụ có chữ hoặc họa tiết cần đọc rõ khi cận cảnh (**giấy tờ** làm theo mục 5b), và đạo cụ then chốt của cốt truyện (vũ khí, thư, chìa khóa, nhẫn).
- **Dưới ngưỡng thì không làm ảnh:** chỉ tả một câu trong prompt video, và ghi rõ người đó không nói. Đám đông nền cũng một câu, không ai nói hoặc nhìn vào camera.
- **Nhóm đồng phục** (lính canh, người hầu, dân làng) tính là một đối tượng: cả nhóm xuất hiện từ 2 lần thì làm một sheet cho cả nhóm (ghi số người và đồng phục chung).
- **Ranh giới ảnh nhân vật và đạo cụ (ver 28).** Câu hỏi duy nhất: **trong phim, thứ này có bị tháo, cởi, đưa cho người khác, đặt xuống, nhặt lên, ném hay làm rơi không?**
  - **Không** (gắn cố định suốt phim): mặt, tóc, thân hình, dấu hiệu duy nhất (sẹo, nốt ruồi), quần áo và giày mặc suốt. Chỉ những thứ này nằm trong ảnh nhân vật.
  - **Có** (kể cả khi chỉ một cảnh): **đạo cụ**, có ảnh riêng trên nền xám (một vật, mục 5a), có dòng `@` riêng trong REFERENCES, có dòng trong Sổ đồ vật (loại DI_DONG, ghi tay nào đeo hoặc cầm, trạng thái theo clip). Ví dụ: găng tay sẽ cởi, áo khoác sẽ cởi hay khoác lên người khác, mũ, kính, khăn, giày bị đá ra, nhẫn, vòng cổ, đồng hồ, vương miện, túi, vũ khí, vật cầm.
  - Cùng một món đồ may mặc, kịch bản không cho tháo thì nằm trong ảnh nhân vật; cho tháo thì là đạo cụ. Phim cho cởi mà ảnh nhân vật vẫn có món đó: "Cần tạo lại" ảnh nhân vật (bỏ món đó; tay hay vai để trần), và thêm ảnh đạo cụ.
  - Khi nhân vật đang mặc đồ đạo cụ, prompt video vẫn tả đúng ("black-gloved RIGHT hand") và REFERENCES có dòng `@` của vật; lúc đã tháo, ghi nơi vật nằm trong "In frame" của các shot sau. Quét kịch bản tìm động từ tháo/cởi/đeo/đưa/ném/đặt/nhặt/rơi ở Bước 1.5.
  - Phụ kiện nhỏ không đòi hỏi chi tiết có thể không cần ảnh riêng, nhưng vẫn ghi tên và vị trí đeo trong prompt; nếu cũng bị tháo thì làm ảnh.
- **Màu hàng ảnh trong xlsx (ver 28, luôn áp dụng).** **Xanh** = Đã duyệt; **hồng** = Cần tạo lại hoặc Cần tạo mới (ảnh đổi prompt, ảnh vừa thêm); **xám** = Không dùng. Tô cả hàng để người dùng thấy ngay ảnh nào phải tạo lại. Mỗi lần giao file có ảnh cần tạo, nói rõ tên các ảnh hồng.
- **Địa điểm** làm trọn bộ ảnh theo mục 6, ngay lần đầu địa điểm xuất hiện. Nhân vật và đạo cụ làm ở tập đầu tiên cần đến chúng.
- Mỗi lượt gửi duyệt tối đa 10 ảnh.

## 2. Tên asset
Chữ không dấu, không khoảng trắng, CamelCase; tên asset = tên file ảnh khi tải lên; tên file và cột Tên asset không có "@" (chỉ thêm @ khi gọi trong khối REFERENCES của prompt video).
- Nhân vật: `Dante`. Trang phục khác: `DanteLeHoi`. Trạng thái cơ thể: `ElenaMangThai`. Không dùng số tuổi trong tên.
- Đạo cụ: `ChiaKhoa`, `ThuMat`. Trạng thái khác của cùng một vật: `GayKiem`, `GayKiemRut`.
- Địa điểm: `<Dia>Master` (ảnh 0), `<Dia>Trai` (1), `<Dia>Phai` (2), `<Dia>Tren` (3), `<Dia>San` (4), `<Dia>Sau` (5), `<Dia>Goc` (6), `<Dia>GocDoi` (7); ver 23 không còn `Cua`. Ví dụ `PhongNguMaster`.
- Giọng: `<Ten>Voice`. Khung cuối clip dùng làm ảnh đầu: `KhungCuoiT1C03` (cuối clip 3 tập 1).
- Clip: `T1C01` (tập 1, clip 1).

## 3. Sheet nhân vật
> **Ver 35:** nhân vật MỚI từ tập 6 dùng bố cục 3 ô ở `v35-anh-nhan-vat.md`. Mục này chỉ còn cho sheet đã tạo (tập 1 đến 5) và biến thể của chúng.

**Ver 25 (người dùng chốt lại): ba toàn thân PHẢI CÓ ĐẦU** (bản cắt ở cổ làm video ra người mất đầu), nền xám sáng (pale light grey) thay cho xanh xám. Mọi chỗ dưới đây nói "không có đầu", "cắt ở cổ" đã bỏ hiệu lực; dòng RIGHT mới ở prompt mẫu là bản đúng. Bố cục còn lại như ver 15:
Ver 15, theo ảnh mẫu người dùng chốt: một ảnh 16:9 nền phẳng xanh xám nhạt (pale blue-grey), phong cách ảnh studio chân thực. **Trái (khoảng 32% chiều ngang): cận mặt lớn** (đầu và vai, cao gần hết khung, tràn mép trái và mép dưới, **cả đầu nằm trong khung**, chừa một ít nền trên tóc). **Phải (khoảng 68%): ba toàn thân từ cổ xuống giày** (chính diện, nghiêng, lưng), cùng tỉ lệ, đặt đều, chân cùng một đường nền, tay buông tự nhiên. **Ba toàn thân không có đầu, nhưng "cắt" này là vết cắt ngang ở cổ, không phải mép ảnh**: phía trên cổ có nền trống (khoảng 7% chiều cao ảnh), phía dưới giày cũng có nền trống; không người nào chạm hoặc tràn ra mép trên hay mép dưới. Lỗi đã gặp (bản trước): ba toàn thân bị đẩy lên sát mép trên khiến đầu và cổ **ra khỏi khung hình** thay vì cắt gọn ở cổ giữa khoảng nền trống.
**Biến thể đủ đầu** (chỉ khi người dùng muốn ba toàn thân có đầu): thay đoạn RIGHT của prompt mẫu bằng "three full-length standing views, each showing the whole person from the top of the head to the shoes, with clear empty background above the head and below the shoes", giữ nguyên các dòng còn lại.

**Ngoại hình theo thị trường (mặc định châu Âu và châu Mỹ).** Mọi sheet nhân vật có nét người châu Âu hoặc châu Mỹ trừ khi gói sản xuất ghi khác và người dùng đã xác nhận. Cách viết trong dòng `THE PERSON`:
- Ghi **gốc cụ thể** (ví dụ "of Northern European descent", "of Southern European descent", "of Eastern European descent", "of Latino descent", "of African American descent") và các nét cụ thể: màu da, màu mắt (blue, grey, green, hazel, brown), loại tóc và màu (straight, wavy, curly, coily; blond, brown, black, red, grey), cấu trúc mặt (gò má, sống mũi, đường hàm, lông mày). Lấy từ gói sản xuất; thiếu thì chọn một bộ nét cụ thể và ghi vào Thông tin cố định.
- Mô tả như một **người thật cụ thể**, không phải hình mẫu chung chung: có nét riêng, không đối xứng hoàn hảo.
- Nếu ảnh vẫn ra nét khác gốc đã ghi, thêm một câu: "The face and hair must clearly read as a real person of {gốc đã ghi}." Chỉ đổi đúng câu này khi tạo lại.
- Dùng cùng một gốc và cùng các nét đó ở mọi bộ trang phục và trạng thái của nhân vật.

Prompt mẫu (điền chỗ `{}`):
```
Create ONE image, 16:9 landscape: a photorealistic studio character reference sheet on a plain flat pale blue-grey seamless background, with no props, no text, no logo, no frame lines and no panel borders; only a faint soft contact shadow under the shoes.
LEFT (about 32 percent of the width): a large close-up portrait of the person, head and shoulders, filling almost the full height of the image and running off the left and bottom edges of the image; the whole head is inside the frame with a little empty background above the hair; the collar or neckline and the tops of the shoulders are visible; face frontal, neutral expression, looking straight into the camera.
RIGHT (about 68 percent of the width): three full-length standing views of the SAME person, evenly spaced, same scale and same height, feet on the same baseline: front view, side view facing right, back view. Each figure shows the WHOLE person from the top of the head to the shoes, head included, with clear empty background above the head (about 6 percent of the image height) and below the shoes; no figure touches or runs off any edge. Arms relaxed at the sides, feet flat on the floor.
THE PERSON: {Name}, a real person of {specific European or American heritage}, {tuổi hoặc nhóm tuổi: child / teenager / young adult / middle-aged / older adult}, {height and build}, {skin tone}, {face: shape, eye color and shape, brows, nose, mouth, any fixed marks}, {hair: length, texture, color, style}.
COSTUME "{costume name}": {each garment and its accessories that go with the outfit: color, material, cut, trim, how it fastens}. Nothing else is worn or held: no ring, no earring, no necklace, no watch, no crown, no hat, no glasses, no bag, no weapon.
Skin with natural pores and soft highlights, not oily or plastic; eyes with a natural catchlight; fabric with natural creases following the pose, matte where the material is matte.
Lighting: soft even studio light from the front-left and a gentle fill from the right, skin keeping natural highlights without oily shine, fabric absorbing light by its material, neutral pale blue-grey background and natural muted colors, no neon.
```
Tuổi lấy theo hồ sơ nhân vật (ghi số tuổi được); không có thì dùng nhóm tuổi chung ("young adult" v.v.).

## 4. Biến thể trang phục và trạng thái cơ thể
Mỗi bộ trang phục khác, mỗi trạng thái cơ thể (mang thai, thương tích, đổi diện mạo) là một sheet riêng, tạo từ sheet gốc để giữ gương mặt. Đính kèm sheet gốc và dùng prompt:
```
ATTACHED IMAGE: the base character sheet of {Name}. Keep the face (and its heritage and features), hair, body and the sheet layout exactly as they are (large close-up on the left, three full-length views cut cleanly at the neck inside the frame on the right with empty background above and below, plain flat pale blue-grey background). Change ONLY the costume to "{costume name}": {garments and accessories that go with the outfit}. Nothing else is worn or held.
Lighting: {same line as the base sheet}
```
Với trạng thái cơ thể, thay câu "Change only..." bằng đúng thay đổi đó.

## 5. Đạo cụ và giấy tờ
Đã chuyển sang `references/anh-dao-cu.md`.

## 6. Bộ ảnh địa điểm
Đã chuyển sang `references/anh-dia-diem.md` (kèm bảng trạm máy: `set-stations`).

## 7. Duyệt ảnh
Người dùng gửi tối đa 10 ảnh mỗi lượt. Trả lời bằng **một bảng**, mỗi ảnh một dòng, đúng thứ tự gửi:

| Ảnh | Kết quả | Lý do | Việc cần làm |
|---|---|---|---|

Kết quả chỉ có hai: **Đã duyệt** hoặc **Cần tạo lại** (kèm prompt sửa theo mục 8). Sau mỗi lượt, cập nhật file xlsx (phiên bản mới): trạng thái, cột "Dữ liệu ghi từ ảnh", cột ghi chú. Duyệt hết ảnh mới sang bước viết prompt video.

**Quy tắc "ảnh là chuẩn".** Ảnh khác mô tả ở chi tiết không ảnh hưởng cấu trúc (kiểu phào chỉ, màu khung tranh nhạt hơn): **sửa mô tả theo ảnh**, không bắt tạo lại. Khác về cấu trúc (số cửa sổ, vị trí tường, thiếu trần, đồ vật lặp) thì tạo lại.

### Bảng kiểm theo loại ảnh
**Sheet nhân vật**
- **Ver 25:** cả bốn hình đều thấy trọn đầu; ba toàn thân có đầu, nền trống phía trên đầu và dưới giày. Bố cục theo ảnh mẫu: cận mặt lớn bên trái (cả đầu trong khung); ba toàn thân (bản cũ cắt ngang cổ, đã bỏ) bên phải (chính diện, nghiêng, lưng), **có nền trống phía trên cổ và phía dưới giày, không ai chạm hoặc tràn mép trên hoặc mép dưới (đầu không "ra khỏi khung" bằng mép ảnh)**, cùng tỉ lệ, chân cùng một đường; nền phẳng xanh xám nhạt; 16:9. Sai bố cục thì "Cần tạo lại" kèm câu: "Each full-length figure is cut cleanly across the neck with clear empty background above it; none touches the top or bottom edge."
- **Nét mặt, tóc, màu da, màu mắt đúng gốc đã ghi** (mặc định châu Âu hoặc châu Mỹ); sai thì "Cần tạo lại" với câu "must clearly read as...".
- Mặt trung tính, mắt có điểm sáng, da có lỗ chân lông và highlight tự nhiên, không bóng nhựa.
- Trang phục đúng mô tả; **không có đạo cụ trên người**: mọi thứ kịch bản cho tháo, cởi, đưa, đặt hoặc làm rơi (găng, áo khoác, nhẫn, hoa tai, vòng cổ, đồng hồ, vương miện, mũ, kính, túi, vũ khí) thì không có trong ảnh nhân vật (tay bị găng thì tay trần); không đồ thừa.
- Dấu hiệu duy nhất có mặt và đúng bên. Cùng một người ở cả bốn góc.
- Ghi lại từ ảnh: dấu hiệu duy nhất thực tế, chi tiết trang phục thực tế.

**Đạo cụ:** một ảnh, một vật nằm trọn trong khung, góc 3/4 hơi từ trên xuống, nền xám phẳng; chất liệu và chi tiết đúng mô tả (chữ đúng nguyên văn nếu có); không tay, không người, không đồ thừa; kích cỡ hợp lý. Vật có nhiều trạng thái thì có đủ ảnh từng trạng thái, cùng một vật.

**Giấy tờ (một ảnh, chi tiết)**
- Một ảnh, một vật, góc 3/4 hơi từ trên xuống, nền xám phẳng; không tay, không người, không đồ thừa.
- **Trông như vật thật, không phẳng, không đồ họa:** thấy sợi giấy, độ dày, mép, nếp gấp, vết ố đúng mô tả; con dấu, chữ ký, lớp chồng nhau đúng chỗ. Trông như mẫu in vector hoặc quá đơn giản thì "Cần tạo lại".
- **Từng dòng chữ cần đọc được đúng nguyên văn, đúng chính tả, đúng vị trí và màu.**
- Giấy đúng chất liệu, màu, độ cũ. Ghi lại từ ảnh: nội dung chữ thực tế, vị trí con dấu, kích cỡ, độ cũ.

**Ảnh địa điểm**
- Cùng một căn phòng ở mọi ảnh của bộ: cùng giấy dán tường, ốp gỗ, sàn, trần, đèn, kiểu đồ vật.
- **Mỗi vật cố định chỉ một lần**, đúng số lượng trên từng tường (lỗi đã gặp: thừa khung tranh, nhân đôi bàn trang điểm, hai cửa sổ dính nhau).
- Không người, không chữ, không logo.
- Phòng kín: có dải trần ở mép trên (trừ ảnh Tren), không thấy trời. Ảnh Tren nhìn thẳng xuống, đồ vật đúng chỗ so với Master.
- Ánh sáng và màu giống hệt giữa các ảnh. Tỉ lệ 16:9.
- Ghi lại từ bộ ảnh đã duyệt: bố cục từng tường, số lượng đồ, vị trí đồ theo tọa độ (cho SPATIAL LOCK), tên tường theo đồ vật.

## 8. Prompt sửa ảnh
Mỗi lần sửa chỉ đổi **một thứ**:
```
Edit the attached image. CHANGE: {exactly one thing}. PRESERVE: everything else exactly as it is, including {layout, identity, costume, light, framing}. Do not add anything.
```
Nếu sửa không được sau hai lần, tạo lại từ prompt gốc và ghi vào Nhật ký.

## Ver 33
Ảnh phòng: cặp A/B theo `v33-bo-canh-2-anh.md`. Hàng ảnh xlsx: xanh Đã duyệt, hồng Cần tạo lại, xám Không dùng.
