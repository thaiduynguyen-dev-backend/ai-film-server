# Giao thức giữa `kich-ban-seedance-ver-9` và `dung-phim-seedance-ver-9` (GT-5)

Hai skill dùng **một file xlsx**. Tài liệu này nằm ở cả hai skill và **chỉ mô tả giao diện** (tab, trường, quy ước tên); luật nội bộ của mỗi skill nằm ở tài liệu của skill đó. `dung-phim-seedance-ver-9/tests/dong_bo.py` kiểm hai bản giống nhau.

## 1. Ai ghi tab nào
| Tab | Người ghi | Người đọc |
|---|---|---|
| `Trạng thái kịch bản` (JSON chia dòng), `Kịch bản tổng`, `Chỉ mục kịch bản`, `Kịch bản T{N}` | kịch bản | kịch bản; dựng đọc `Kịch bản T{N}` và `Kịch bản tổng` |
| `Thông tin cố định` (kể cả bảng `Trạm máy <Địa điểm>`), `Ảnh tham chiếu`, `Voice tham chiếu`, `Prompt video T{N}`, `Nhật ký` | dựng | kịch bản đọc `Thông tin cố định` |
| **`Khung cuối thật`** (mỗi clip, mỗi nhân vật: Trong/Ngoài khung, Tay trái, Tay phải, Vị trí, Tư thế) | dựng (từ video) | kịch bản và dựng: **nguồn trạng thái cuối clip duy nhất** |
| `Sổ chuẩn` (Tập, Mục, Nội dung chuẩn, Khác kịch bản gốc, Kịch bản đã biết) | dựng | kịch bản (đọc); mục `Hiện diện <Tên>` chỉ dùng khi chưa có dòng trong `Khung cuối thật` |
| `Yêu cầu kịch bản T{N}` | dựng (sau khi dựng và duyệt xong tập N-1) | kịch bản |
Tab hiện: Ảnh tham chiếu, Voice tham chiếu, Kịch bản tổng, các tab Prompt video; tab khác ẩn (`xlsx_tools.py apply-visibility`).

## 2. Một vòng làm việc (tập N)
1. Kịch bản viết tập N (`state_injection.py`), qua `kiem_tap.py` không còn lỗi E, nhúng vào xlsx (`add-script`). Người dùng duyệt.
2. Dựng đọc `Kịch bản T{N}` (`nhap_kich_ban.py`), làm tài sản mới nếu có, viết prompt, người dùng chạy và gửi video.
3. Dựng ghi `Khung cuối thật`, `Sổ chuẩn` (chỗ khác kịch bản, điều chưa xác nhận), điền `Yêu cầu kịch bản T{N+1}`.
4. Kịch bản đọc các tab đó, xử lý thay đổi theo phiếu 4 cấp, cập nhật trạng thái rồi viết tập N+1.

## 3. Trường kịch bản mà dựng dùng
META: `kieu_mo_tap_sau` (LIEN_MACH, CUT, HET), `tham_chieu_khung_cuoi` (CO, KHONG), `diem_noi`, `cao_trao_dau_tap_sau`, `tai_san_moi`, `cho_phep_cham`, `chu_ngoai_le`, `gia_dinh`. Cảnh: `gia_tri: quyen_luc=TANG|GIAM`. Khối khởi tạo và khối thoát: `xy`, `tay_trai`, `tay_phai`, `hien_dien`. Beat: `tay:`, `vi_tri:`, `vao:`, `ra:`, `dien:`.

## 4. ĐIỂM NỐI quyết định kiểu kết clip cuối tập (A hoặc B)
| `kieu_mo_tap_sau` | `tham_chieu_khung_cuoi` (mặc định) | Clip cuối tập kết |
|---|---|---|
| `LIEN_MACH` | `CO` | **kiểu B**: clip cuối tập kết bằng **đuôi tham chiếu 1 giây** (wide, cho thấy đủ người, vị trí, đạo cụ tập sau cần; bị cắt ở hậu kỳ) |
| `CUT` | `KHONG` | **kiểu A**: kết cận mặt, không đuôi |
| `CUT` | `CO` | **kiểu B** |
| `HET` | | kiểu A |
Chưa biết: mặc định kiểu B. Trong tập, mọi clip có clip sau đều kết bằng đuôi; kịch bản không ghi đuôi, chỉ ghi `diem_noi` (khung cuối phải cho thấy gì) và khối thoát.

## 5. Khối thoát thành START STATE
- Tập N mở `LIEN_MACH` vào tập N+1: khối thoát tập N = khối khởi tạo tập N+1 từng ký tự (kịch bản kiểm).
- Nếu tập N đã dựng: START STATE clip đầu tập N+1 và khối khởi tạo tập N+1 lấy từ **Khung cuối thật** của clip cuối tập N, không từ kịch bản (video là chuẩn); lệch tay hoặc vị trí là lỗi (kịch bản E24, dựng ERROR).

## 6. Hiện diện, giả định, nguồn xuất hiện
- Nhân vật có `hien_dien: TRONG | NGOAI`; vào hoặc ra khỏi phòng có beat `vao:` hoặc `ra:`. Muốn xuất hiện lại phải có cảnh vào qua cửa đã ra. Nguồn hiện diện: `Khung cuối thật`.
- META `gia_dinh` liệt kê điều khối khởi tạo dựa vào mà chưa xác nhận từ video; khác `khong` thì chặn (kịch bản E23, dựng ERROR). Mục Sổ chuẩn `Chưa xác nhận ...` hỏi người dùng trước khi dùng làm điều kiện đầu cảnh.

## 7. Quy ước tên
Nhân vật, đạo cụ, địa điểm, trang phục: CamelCase không dấu. Tập `T2`; cảnh `T2-C1`; clip `T2C01`; bí mật `S-01`; mầm `P-01`; sự kiện `T2-E1`. Ảnh khung cuối: `KhungCuoiT2C03`. Tọa độ mét theo hệ của địa điểm trong `Thông tin cố định`. Trái, phải theo thân người (kịch bản T, P; prompt LEFT, RIGHT).

## 8. Thay đổi so với GT-4 và GT-3
`Khung cuối thật` là nguồn duy nhất trạng thái cuối clip; kịch bản đọc nó; luật mở clip và luật nội bộ khác của dựng không nằm ở tài liệu này. GT-5: bảng Khung cuối thật thêm cột Bên khung, Hướng mặt, Nền sau lưng (đọc theo tên cột); khung cuối thật của clip có đuôi là frame cuối của đuôi; thời lượng truyện không gồm đuôi.
