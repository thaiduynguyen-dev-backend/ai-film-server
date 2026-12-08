# Chống vẻ "nhựa": từ cấm, từ khóa vật liệu, dòng Lighting ba lớp

Nguồn: tài liệu "Hệ thống anti-plastic" do người dùng cung cấp (câu trả lời của một trợ lý AI, không phải tài liệu chính thức; các con số như "loại bỏ 100%" là tuyên bố chưa kiểm chứng). Nguyên tắc chung (thay từ rỗng bằng vật liệu, ánh sáng, kết cấu cụ thể) khớp tài liệu shot-design Seedance. Người dùng đã chốt **dùng đúng như tài liệu**. Mọi chi tiết dưới đây là **đang thử** trên Dreamnia.

## Mục lục
1. Danh sách cấm
2. Dòng `Lighting:` ba lớp (cố định, ở cuối prompt)
3. Dòng vật liệu `Materials and texture:` (ở đầu prompt)
4. Chỗ ta đã lệch nhẹ so với tài liệu, và việc gỡ lỗi
5. Áp dụng cho prompt ảnh

## 1. Danh sách cấm (cả prompt ảnh lẫn prompt video)
Tiếng Anh: `4k`, `8k`, `ultra hd`, `ultra sharp`, `masterpiece`, `best quality`, `extremely detailed`, `extreme detail`, `hyperrealistic`, `high resolution`, `high quality`.
Tiếng Việt (nếu có trong ghi chú): siêu nét, chất lượng cao, cực kỳ chi tiết, chi tiết cực độ, siêu thực, độ phân giải cao.
Cấm thêm (đã chốt từ trước, vì gây cảm giác chậm): `slow` (trừ trong cụm "no slow motion"), `cinematic`, `shallow depth of field`.
Thay tất cả bằng vật liệu thực, ánh sáng ba lớp và kết cấu bề mặt (mục 2 và 3).

`photoreal`: các clip test đều dùng "photoreal" và chuyển động, nhân vật vẫn ổn, nhưng nó gần nghĩa với "hyperrealistic" trong danh sách cấm. Mẫu mới dùng "real live-action look" và bỏ "photoreal". Nếu video ra quá phẳng thì thử thêm lại và ghi vào nhật ký.

## 2. Dòng `Lighting:` ba lớp
Một dòng cố định, đặt **cuối prompt** (dòng cuối cùng). Cấu trúc:

`Lighting: [lớp nguồn sáng] + [lớp ánh sáng tác động lên vật liệu] + [lớp màu tổng thể]`

- **Lớp nguồn sáng:** ánh sáng đến từ đâu, góc nào, ở độ cao nào. Không viết chung chung ("ánh sáng đẹp", "ánh sáng tự nhiên").
  Ví dụ đúng: ánh nắng chiều thấp góc 45 độ từ cửa sổ bên trái cộng đèn hồng nhạt. Sai: ánh sáng đẹp tự nhiên.
- **Lớp tác động lên vật liệu:** ánh sáng phản ứng thế nào với từng loại bề mặt (đá phản chiếu yếu, da có highlight tự nhiên không bóng dầu, vải nhung hấp thụ ánh sáng, hạt bụi lơ lửng khúc xạ ánh sáng, sơn tường cũ hấp thụ ánh sáng). Đây là lớp quyết định ảnh có bị nhựa hay không theo tài liệu. Sai: "ánh sáng mềm mại".
- **Lớp màu tổng thể:** bảng màu chính của cả cảnh, không bão hòa quá mức, không neon. Ví dụ đúng: tông vàng đất ấm chủ đạo, tương phản lạnh xanh ở bóng đổ.

**Mỗi địa điểm có một dòng Lighting cố định**, lưu ở tab "Thông tin cố định". Dòng đó giống hệt từng chữ trong **mọi prompt ảnh địa điểm** và **mọi prompt video** của địa điểm ấy (tài liệu location Seedance cũng yêu cầu ánh sáng các ảnh giống hệt nhau). Cảnh đổi giờ trong ngày thì tạo một địa điểm biến thể có dòng Lighting riêng và bộ ảnh riêng.

Ví dụ (phòng ngủ ánh nến, khoảng 420 ký tự, do ta soạn từ gợi ý của tài liệu):
```
Lighting: warm candlelight from the gold sconces and candelabra at head height, plus cool blue dusk light through the tall windows; candle glow falls off softly on dark wood and damask, the polished parquet shows faint soft reflections, red velvet absorbs light with no sheen, skin keeps natural highlights without oily shine; warm amber and gold palette with deep crimson accents and cool blue shadows, no neon, no oversaturation.
```

Ghi chú: "hạt bụi lơ lửng" có thể gây cảm giác trôi chậm trong cảnh đánh nhau (chưa kiểm chứng); dùng ở cảnh tĩnh hoặc mở đầu.

## 3. Dòng vật liệu `Materials and texture:`
Tài liệu: thêm vào **đầu** prompt, chọn theo loại cảnh. Đặt ngay sau dòng mở đầu. Chọn các cụm phù hợp, ghép thành một dòng tiếng Anh.

| Loại cảnh | Từ khóa vật liệu chuẩn (tiếng Anh để dán) |
|---|---|
| Điện ảnh live-action | 35mm film texture, soft light film grain, small lens scratches, no fake gloss on surfaces, natural skin pores |
| Kiến trúc, địa điểm | stone with weathering from age, floors with scuffs from use, a thin layer of dust on walls, wood with natural aged grain |
| Trang phục nhân vật | fabric with natural creases following the pose, rough matte cloth with no sheen, faintly visible seams, small specks of dirt on the hem |
| VFX | dust particles floating in the air, shockwave slightly disturbing the air, fire with heavy natural black smoke and no plastic transparency |

Cách dùng:
- Luôn có cụm "live-action". Thêm cụm kiến trúc theo **độ cũ thực của địa điểm** (trường "Vật liệu bề mặt" của địa điểm trong Thông tin cố định). Phòng xa hoa vốn sạch và bóng thì bỏ "thin layer of dust" và các cụm làm cũ.
- Cụm trang phục chỉ dùng khi kịch bản nói trang phục cũ, bẩn, rách. Nhân vật có sheet ảnh đã khóa trang phục thì không thêm chữ có thể mâu thuẫn với ảnh.
- Cụm VFX chỉ khi cảnh có phép thuật, nổ, lửa (theo trường "Cách phép thuật trông ra sao" của Luật thế giới).
- Dòng này góp thêm khoảng 300 đến 500 ký tự; nhớ ngân sách 14.500.

## 4. Chỗ lệch với quy tắc ta đã chốt, và gỡ lỗi
- "35mm film texture" nằm trong tài liệu, nên dùng; từng bị cấm vì sợ gây chậm. Nếu video bị chậm hoặc mất nhịp: **bỏ "35mm film texture" trước tiên**, mỗi lần chỉ đổi một thứ.
- Dòng Lighting ở cuối prompt trái với nguyên tắc "ý quan trọng đặt đầu, phần phụ đặt cuối", nhưng dòng cố định này ngắn và theo đúng tài liệu. Nếu prompt bị cắt ở 15.000 ký tự thì mất dòng này đầu tiên: giữ prompt ≤14.500.
- Bộ ảnh địa điểm tạo trước khi có các dòng này là "bộ cũ"; địa điểm mới tạo trọn bộ có dòng Lighting từ đầu.

## 5. Áp dụng cho prompt ảnh
- Prompt ảnh địa điểm: khối mô tả chung có vật liệu bề mặt thật và dòng Lighting cố định ở cuối; không dùng từ cấm.
- Sheet nhân vật: ánh sáng studio mềm đều; da có lỗ chân lông và highlight tự nhiên không bóng dầu; vải có nếp nhăn tự nhiên; mắt có điểm sáng.
- Bảng kiểm khi duyệt ảnh: da không bóng nhựa, mắt có điểm sáng, đồ vật có hao mòn đúng mức, không neon.
