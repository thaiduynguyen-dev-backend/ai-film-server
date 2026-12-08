# Bộ kiểm bối cảnh (ver 18): biến thể, Sổ bối cảnh, Sổ đồ vật, LAYOUT LOCK

**Mục đích:** bối cảnh trong video đúng với kịch bản: đúng đồ vật, đúng chỗ, đúng ánh sáng, đúng hiện trạng. Độ tin cậy: *đang thử* (ver 18). Công cụ chỉ kiểm khớp với sổ; sổ đúng ý kịch bản hay không do Claude (Phản biện) và người dùng duyệt; mô hình video làm đúng prompt hay không chỉ biết khi xem video (`truy-vet-kich-ban.md`).

## 0. Bài học làm ra ver 18 (T1C01 bản v11, video thật)
- Ảnh duyệt và đặc tả: bàn sát tường tây, cả ba người ở phía phòng. Khung cuối video: bàn tách khỏi tường, hai người đứng ở khe giữa bàn và tường, người thứ ba ở phía kia (người đứng hai bên bàn).
- Clip chỉ đính kèm hai ảnh góc (Trai, Phai), không có ảnh nào cho thấy quan hệ bàn với cả phòng; tọa độ chữ trong SPATIAL LOCK không ràng buộc mô hình.
- Váy mẫu xuất hiện hai chiếc (một trên bàn, một trên ma-nơ-canh): câu mở đầu prompt đặt váy "at the worktable" trong khi kịch bản (T1-1.A3) để váy trên ma-nơ-canh. Lỗi này **do prompt tự mâu thuẫn**, `kiem_bo_canh.py` B04 bắt được.
- Điều công cụ KHÔNG bắt được: mô hình tự kéo bàn ra khi prompt và đặc tả đều đúng. Với lỗi này chỉ có LAYOUT LOCK (chưa kiểm chứng), ảnh Master/Tren kèm theo (chưa kiểm chứng) và xem video.

## 1. Biến thể bối cảnh
Một "bối cảnh" trong skill là **biến thể** = địa điểm x giờ và nguồn sáng x hiện trạng x cách xếp đồ. Mỗi biến thể có **bộ ảnh riêng** (đủ số ảnh theo `anh-dia-diem.md`), **dòng Lighting riêng** và một dòng trong tab **Sổ bối cảnh**.

**Quy tắc tách:** nếu một yếu tố **nhìn thấy được trong khung** đổi giữa hai cảnh, hoặc đổi trong một cảnh (trước và sau một sự kiện), thì thành biến thể mới. Đổi mà không nhìn thấy thì không tách.

Các trục phải dò ở Bước 1.5 (đây là danh sách kiểm, không phải toàn bộ; kịch bản có trục lạ thì thêm):
| Trục | Ví dụ | Tách khi |
|---|---|---|
| Giờ và nguồn sáng | sáng, tối, hoàng hôn, đèn bật hay tắt, lửa, đèn bàn | ánh sáng khác nhau nhìn thấy |
| Hiện trạng | nguyên vẹn, bị đập phá, lộn xộn, dọn dẹp, sau cháy, sau ẩu đả | đồ vật hư hại hoặc đổi chỗ nhìn thấy |
| Cách xếp đồ | bàn sát tường hay kéo ra giữa phòng, ghế dời, bàn tiệc | kịch bản cần chỗ đứng mà cách xếp cũ không cho (B02) |
| Cửa, rèm, cửa sổ | cửa đóng hay mở, rèm kéo | nhìn thấy trong khung |
| Thời tiết, mùa | nhìn qua cửa sổ, ngoài trời | nhìn thấy |
| Dàn dựng sự kiện | sảnh trước show, sau show, có khách, có ghế | khác bố cục hoặc đồ vật |
| Chữ và biển cố định | bảng thương hiệu trống hay có chữ | chữ nhìn thấy |
| Đồ vật di động của bối cảnh | váy trên ma-nơ-canh, giấy trên bàn | không tách biến thể; ghi ở Sổ đồ vật (Trạng thái theo clip) |

- Biến thể chỉ khác ánh sáng hoặc một vài vật: tạo ảnh bằng cách **đính kèm Master của biến thể gốc** và đổi đúng một câu (giữ bố cục).
- Trong một cảnh đổi biến thể (nguyên vẹn sang đập phá): biến thể sau khai **Chuyển từ** và **Từ khóa sự kiện chuyển**; clip diễn sự kiện đó phải chứa từ khóa (B06); clip sau dùng ảnh biến thể sau.
- Tên: `<Địa điểm>_<Giờ>_<Hiện trạng>` (ví dụ `PreviewBackstage_Night_Intact`). **Tiền tố ảnh** của biến thể phải là tiền tố riêng, không trùng đầu tên biến thể khác ở cùng địa điểm khi kèm hậu tố góc (ví dụ `PreviewBackstage` và `PreviewBackstageWrecked`); ảnh = Tiền tố + (Master, Trai, Phai, Tren, San, Sau, (Cua chỉ còn nhận cho dự án cũ), Goc, GocDoi).

## 2. Sổ bối cảnh (tab)
Một dòng một biến thể. Cột: Mã biến thể, Địa điểm, Tiền tố ảnh, Cảnh dùng (cách nhau `;`), Giờ, Hiện trạng, Lighting (EN, nguyên văn dòng Lighting của bộ ảnh), Khác biến thể trước, Chuyển từ, Từ khóa sự kiện chuyển (EN, cách nhau `|`), Vùng cấm đứng (JSON `[[x0,y0,x1,y1,"tên"]]`), Lối vào ra, Ảnh đã duyệt (`Đã duyệt` khi toàn bộ ảnh của biến thể đã duyệt), Ghi chú. Lệnh: `so_bo_canh.py add --tab bien-the`; mẫu: `so_bo_canh.py mau --tab bien-the`.

**Vùng cấm đứng**: khoảng mà bố cục không cho ai đứng (khe giữa bàn và tường, bên trong quầy). Tọa độ chỉ để tính (B03), không vào prompt.

## 3. Sổ đồ vật (tab)
Một dòng một vật quan trọng của bối cảnh (không cần liệt kê từng cái ghim). Cột: ID, Biến thể (để trống nếu dùng cho mọi biến thể), Loại (`CO_DINH`, `DI_DONG`, `DAO_CU`, `NGUOI_NEN`), Từ khóa EN (cách nhau `|`, từ khóa đầu là tên gọi trong prompt), Số lượng, **Duy nhất** (`Có` khi đúng một chiếc trong cả phim hoặc cả cảnh), Hộp `x0,y0,x1,y1` (mét, để tính), **Mặt tiếp cận** (tập con của `W,E,N,S`: phía người đứng được; bàn sát tường tây chỉ có `E`), Vị trí đúng và Vị trí cấm (từ khóa EN, cho vật Duy nhất), Trạng thái theo clip (JSON `{"T1C01":{"start":"...","end":"..."}}`), **Nguồn** (mã dòng kịch bản, `HO_SO`, `ANH_DA_DUYET`, hoặc `DE-XUAT`), Duyệt đề xuất (`Đã duyệt` khi nguồn là `DE-XUAT` và người dùng đã duyệt).
- Phân loại: **vật cố định** (không đổi chỗ, ghi hộp và mặt tiếp cận), **vật di động** (ghi Trạng thái theo clip), **đạo cụ** (có ảnh riêng, xem `anh-dao-cu.md`), **người nền** (số lượng, vị trí, hành vi; ví dụ khách giơ điện thoại).
- Vật chưa có nguồn là lỗi (T02). Chi tiết do Claude đề xuất (ví dụ ống chỉ trong tay Elaine, tư thế khoanh tay) phải khai `DE-XUAT` và được duyệt, nếu không thì **không được vào prompt**.
- Vị trí và mặt tiếp cận suy từ △ kịch bản và ảnh duyệt (**ảnh là chuẩn cho hình dáng và bố cục**; sổ sai so với ảnh thì sửa sổ). Kịch bản cần người ở mặt mà sổ không cho: B02 báo; chọn giữa (a) tách biến thể bố cục mới có ảnh riêng, (b) ghi Điểm mơ hồ hỏi người dùng.

## 4. Khối LAYOUT LOCK trong prompt video
`sinh_prompt.py` dựng khối này khi spec có `bien_the` (bắt buộc nếu file có Sổ bối cảnh): trong mục SPATIAL LOCK, một đoạn quan hệ bằng chữ từ Sổ đồ vật, không có tọa độ, ví dụ:
> The worktable stays in its fixed place exactly as in the references; people stand only on its east side; nobody stands on its west side. There is exactly one sample gown in the whole video, at the mannequin; it is never duplicated and never moves unless the action says so. Nobody stands or walks between the worktable and the west wall.

Cộng thêm câu vào NEGATIVES ("No second sample gown, no one between the worktable and the west wall."), và dòng Lighting cuối prompt lấy từ biến thể. `world.spatial_relation_only = true` bỏ bản đồ tọa độ cũ để dành ký tự (ngân sách 15.000, mục tiêu 14.500). Xem trước: `layout_lock.py --xlsx F --variant MA`.

**[CHƯA KIỂM CHỨNG]** LAYOUT LOCK có giữ được bố cục hay không. Thử hai bản cùng một clip (có và không có LAYOUT LOCK; có và không đính kèm Master hoặc Tren), ghi kết quả vào Nhật ký. Ảnh Tren bỏ trần: từng làm Dreamnia tạo video không có trần (`anh-dia-diem.md`), nên đính kèm Tren chỉ khi thử nghiệm và ghi rõ.

## 5. Ảnh đính kèm theo biến thể
- Chỉ đính kèm ảnh của **một** biến thể trong một clip (B01). Ngoại lệ: không có.
- Clip có nhiều người quanh một nội thất lớn (bàn, quầy, giường) hoặc cảnh mà quan hệ giữa nội thất và phòng quan trọng: đính kèm thêm **Master** của biến thể ngoài các ảnh trạm đang dùng (`khung-hinh.md` mục 6b vẫn giữ: không đính kèm thừa; Master ở đây được tính là ảnh dùng). Mỗi ảnh thêm làm dòng REFERENCES dài hơn, chú ý ngân sách ký tự.

## 6. Các mã kiểm (`kiem_bo_canh.py`; chỉ ERROR hoặc ĐẠT; bảng đầy đủ ở `luat-hien-hanh.md`)
B01 biến thể gán cảnh và ảnh; B02 hành động cần hình học so với mặt tiếp cận; B03 chỗ đứng so với vùng cấm và mặt tiếp cận (dùng tọa độ đặc tả); B04 vật duy nhất bị đặt sai chỗ hoặc nhân đôi; B05 Lighting nguyên văn; B06 đổi biến thể có sự kiện; B07 trạng thái vật liền clip.

## 7. Thứ tự làm
Bước 1.5 (dò bối cảnh, cổng duyệt) tạo Sổ bối cảnh và Sổ đồ vật bản nháp trước khi tạo ảnh; Bước 3 đối chiếu chéo các ảnh rồi chốt "Bố cục khóa" (sửa sổ theo ảnh); Bước 5 viết đặc tả có `bien_the`, chạy `kiem_bo_canh.py` cùng các kiểm khác; Bước 6 đối chiếu video với sổ.
