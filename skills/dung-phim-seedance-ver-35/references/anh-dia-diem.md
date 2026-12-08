# Bộ ảnh địa điểm (tách từ anh.md)

## 6. Bộ ảnh địa điểm (theo tài liệu location của Seedance)
Nguồn: "Quy tắc chuẩn tạo bộ ảnh tham chiếu location đồng bộ tất cả góc máy" do người dùng cung cấp (chưa kiểm chứng trên Dreamnia). Người dùng chốt **dùng toàn bộ**, không chỉnh. Ta chỉ thêm hai điều người dùng yêu cầu: **đính kèm ảnh Master** khi tạo các ảnh còn lại, và **ảnh Master không đính kèm gì**.

### Số ảnh theo loại không gian (mặc định dùng số tối ưu)
| Loại không gian | Tối thiểu | Tối ưu | Bộ ảnh (tối ưu) |
|---|---|---|---|
| Phòng kín nhỏ (phòng ngủ, văn phòng) | 4 | 6 | Master, Trai, Phai, Tren, San, Sau |
| Trong nhà lớn (cung điện, sảnh, nhà máy) | 5 | 7 | Master, Trai, Phai, Tren, San, Sau, Goc |
| Ngoài trời hẹp (phố, hẻm, sân nhỏ) | 5 | 6 | Master, Trai, Phai, Tren, San, Sau |
| Ngoài trời rộng (đồng cỏ, sa mạc, núi, biển) | 3 | 4 | Master, Trai, Phai, Tren |
**Ver 23: bỏ ảnh `Cua`** (ảnh đứng ở cửa nhìn vào gần như trùng Master, đã kiểm trên ValoisHeir). Phần mà Cua phụ trách (tường có cửa và đồ gần cửa) do **Sau** (nhìn ngược từ điểm sâu nhất về phía cửa) gánh, nên Sau là ảnh **bắt buộc** từ mức tối thiểu cho mọi không gian có cửa vào. Sau, Goc, GocDoi và việc chọn ảnh cho số tối thiểu là **đề xuất của skill**. Tối thiểu: phòng nhỏ Master, Trai, Phai, Sau; trong nhà lớn và ngoài trời hẹp Master, Trai, Phai, Tren, Sau; ngoài trời rộng Master, Tren, Sau. Dự án cũ đã có ảnh `Cua` vẫn dùng được (kiểm B01 còn nhận tên Cua).

### Quy tắc chung (tài liệu)
- Mọi ảnh dùng **cùng một prompt gốc**, chỉ đổi dòng góc nhìn camera. Không đổi bất kỳ chữ nào khác.
- Cùng tỉ lệ **16:9**, cùng độ phân giải, cùng model (ChatGPT).
- **Không người, không vật di động** trong mọi ảnh location: chỉ có kiến trúc và vật cố định vĩnh viễn của không gian. (Đồ nội thất thuộc bộ cảnh là vật cố định; đồ nhân vật mang hay cầm là đạo cụ, không có ở đây.)
- Ánh sáng giống hệt: cùng giờ, cùng hướng, cùng độ sáng, bằng cách dùng cùng một dòng Lighting cố định (xem `chong-nhua.md`).
- Khi tạo phim, đính kèm **toàn bộ** ảnh location của địa điểm vào mọi clip tại đó.

### Hướng Master
Hướng Master = nhìn từ giữa không gian về phía **tường đối diện cửa vào chính** (không có cửa thì về phía tường dài nhất; ngoài trời thì về phía hướng chính của cảnh). "Trái" và "phải" ở ảnh Trai và Phai tính theo hướng này. **Master phải thấy cửa vào chính hoặc tường có cửa trong khung khi cửa nằm ở góc nhìn được; nếu cửa nằm sau lưng Master thì tường có cửa do ảnh Sau chụp.** Ghi hướng Master vào Thông tin cố định.

### Dòng góc nhìn (chỗ duy nhất thay đổi giữa các ảnh)
| Ảnh | Tên | Dòng `CAMERA VIEW:` |
|---|---|---|
| 0 | Master | eye level (1.5 m) from the exact center of the space, looking straight ahead in the master direction; a wide shot in which the whole space is visible, every wall, every fixed object and the main architecture in one frame; normal wide-angle lens, straight vertical lines, no fisheye{; a band of ceiling along the top if the space is closed} |
| 1 | Trai | standing at the center of the space, eye level, turned 90 degrees to the left of the master direction, looking straight at the left wall; every detail, window and decoration of that wall is clearly visible |
| 2 | Phai | same as image 2 but turned 90 degrees to the right, looking straight at the right wall |
| 3 | Tren | a camera hovering 3 to 4 m above the floor, looking exactly straight down; the exact position of every column, table, chair, window and fixed object is readable like a floor plan{; the ceiling and roof are removed only in this image, the real space is enclosed} |
| 4 | San | camera 30 cm above the floor looking horizontally straight ahead; the floor pattern, the feet of the objects and the base of the walls are clearly visible |
| 5 | Sau (bắt buộc ver 23) | standing at the deepest point of the space, eye level, looking back toward the entrance; the entrance wall and its fixed objects are clearly visible |
| 6 | Goc (đề xuất) | standing in one corner, 0.8 m from both walls, eye level, looking diagonally toward the opposite corner at 45 degrees to both walls; wide shot |
| 7 | GocDoi (đề xuất) | same as image 6 from the opposite corner, looking back diagonally |
Với không gian ngoài trời, ảnh Tren (ảnh 3) là cảnh nhìn thẳng xuống từ trên cao (nadir) ở độ cao bao quát cả khu, không có phần "ceiling removed".

### Mẫu prompt (khối mô tả dùng chung cho mọi ảnh)
Ảnh 0 (Master) không đính kèm gì. Các ảnh 1 trở đi (mọi ảnh sau Master) đính kèm ảnh Master và thêm đoạn `ATTACHED IMAGE`.
```
{Chỉ ảnh 1 trở đi:} ATTACHED IMAGE: the master image of this same location. It is the source of truth for the architecture, layout, materials, colors, light and every fixed object. Show the same location from the new camera view below; do not copy the master's framing, and do not add, remove, move or duplicate any object.

LOCATION (identical in every image of this set):
{Name}: {one sentence: what this place is}. {Size in meters.} {Closed: fully enclosed, ceiling kiểu, vật liệu, độ cao, đèn treo. Open: sky, weather, horizon.}
{Floor, walls and ceiling materials with their real wear, taken from the location's "Vật liệu bề mặt" field; no empty adjectives.}
Fixed layout, using compass directions (the master direction is looking {direction}, so the left wall is {compass} and the right wall is {compass}):
- {Compass} wall: {each fixed object with an exact count and position; windows and doors with their number and the distance between them}.
- {repeat for each wall or each area}
{Time of day and weather.}
No people, no animals, no characters, no movable props; only the architecture and the permanent fixed objects of the location. No text, no logo, no watermark.
Every fixed object exists exactly once, and the same objects stand in the same places in every image of this set.

CAMERA VIEW: {dòng góc nhìn của ảnh này}.
Real live-action look, 16:9 landscape.
Lighting: {dòng Lighting cố định của địa điểm}
```
Đưa **cả khối mô tả** ra tab Thông tin cố định một lần; mọi prompt ảnh chép nguyên văn khối đó.

### Ghi chú về Master
Tài liệu yêu cầu ảnh Master thấy "tất cả các bức tường" trong một khung. Một ảnh phối cảnh thường không làm được hết. Nếu Master không thấy hết tường, **ghi vào Nhật ký** và vẫn duyệt theo các ảnh còn lại; không tự đổi quy tắc.

### Phòng kín: trần
Dreamnia từng tạo video không có trần khi ảnh tham chiếu bỏ mái (mô hình 3D, ảnh trên xuống). Vì vậy: (1) ảnh Master và mọi ảnh trừ ảnh Tren phải có dải trần ở mép trên khung; (2) trong prompt video, dòng tham chiếu ảnh `<Dia>Tren` ghi rõ trần bị bỏ chỉ trong ảnh đó; (3) quy tắc cứng "the room is enclosed; ceiling visible whenever the upper wall is in frame; no sky".


## 7. Biến thể bối cảnh (ver 18)
Địa điểm nay là một hoặc nhiều **biến thể** (giờ và nguồn sáng, hiện trạng, cách xếp đồ, cửa và rèm, dàn dựng sự kiện, chữ cố định): mỗi biến thể một bộ ảnh đầy đủ theo bảng ở mục 6, một dòng Lighting riêng, một dòng trong Sổ bối cảnh. Quy tắc tách, các trục dò và cách tạo ảnh biến thể từ Master gốc: `bo-canh.md`. Mọi mục ở trên (số ảnh, dòng góc nhìn, khối mô tả) áp dụng cho từng biến thể; tiền tố tên ảnh là Tiền tố ảnh của biến thể. Khi duyệt ảnh, đối chiếu chéo các góc của cùng biến thể (đếm vật cố định, vị trí tương đối, quan hệ với tường) rồi ghi "Bố cục khóa" (sửa sổ theo ảnh).


## Ảnh phía sau cửa (ver 24)
Cảnh có người đi qua cửa hoặc cửa mở cần một ảnh địa điểm riêng `{ĐịaĐiểm}Ngoai{TênCửa}`: nhìn từ trong phòng, lùi khoảng 1,5 m, qua cửa mở, chỉ thấy phần phía sau (hành lang, sảnh), không người; khung cửa là viền ảnh. Cửa mở **vào trong**: ảnh nhìn ra ngoài từ trong phòng. Cửa mở **ra ngoài**: cánh cửa che phần phía sau, nên ảnh cũng nhìn từ trong phòng nhưng thấy cánh cửa mở ra xa. Ghi tên ảnh vào cột 'Ảnh phía sau cửa' và 'Chiều mở cửa' của Sổ đồ vật; ảnh phải được duyệt (B08). Nội dung phía sau cửa không có trong kịch bản là [ĐỀ XUẤT], hỏi người dùng ở Bước 1.5.

## Ver 33
Bộ ba ảnh Trái/Phải/Sau và các bảng số ảnh thay bằng cặp A/B (`v33-bo-canh-2-anh.md`) cho phòng kín.
