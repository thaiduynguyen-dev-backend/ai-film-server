# Từ ver 17 sang ver 18

Nguyên nhân: clip T1C01 của bản v11 sai bối cảnh dù ver 17 báo đạt. Bàn tách khỏi tường và người đứng hai bên bàn (ảnh duyệt: bàn sát tường); váy mẫu nhân đôi (câu mở đầu prompt đặt váy ở bàn, kịch bản để trên ma-nơ-canh); hành động chặn tay không có trong shot; vật và tư thế không có nguồn (ống chỉ trong tay Elaine, khoanh tay của Vivian). Mục tiêu: **video đúng kịch bản**, nên ver 18 thêm một chuỗi truy vết từ dòng kịch bản đến sổ, prompt và video.

## Điều đã chốt (người dùng duyệt)
1. Làm ver 18 từ ver 17 (không sửa ver 15, 16, 17).
2. **Biến thể bối cảnh:** giờ và nguồn sáng, hiện trạng, cách xếp đồ, cửa và rèm, dàn dựng, chữ cố định; mỗi biến thể một bộ ảnh và một dòng Lighting.
3. Hai tab mới **Sổ bối cảnh** và **Sổ đồ vật** (mặt tiếp cận, vật duy nhất, trạng thái theo clip, nguồn).
4. **Bước 1.5 Dò bối cảnh từ kịch bản** (cổng duyệt) và danh sách **Điểm mơ hồ** (cách hiểu tối thiểu, người dùng duyệt).
5. Duyệt ảnh có đối chiếu chéo các góc và "Bố cục khóa"; prompt có khối **LAYOUT LOCK** (quan hệ, không tọa độ); Master kèm theo khi cần.
6. Kiểm mới **B01 đến B07** (bối cảnh) và **T01 đến T07** (truy vết).
7. **Phiếu đối chiếu** từng dòng kịch bản với video (Khớp, Lệch, Thiếu, Thừa; phân loại Sổ, Ảnh, Prompt, Mô hình).
8. Thứ tự ưu tiên khi mâu thuẫn: sự kiện theo kịch bản; hình dáng và bố cục theo ảnh đã duyệt; hai bên mâu thuẫn thì hỏi.

## Thay đổi chính
- **Tài liệu mới:** `bo-canh.md`, `truy-vet-kich-ban.md`; cập nhật `luat-hien-hanh.md`, `xlsx-cau-truc.md`, `anh-dia-diem.md`, `khung-hinh.md` mục 14, `phan-bien.md` mục 6, `xem-video.md` mục 4, `nhat-ky-thu-nghiem.md`.
- **Script mới:** `bo_canh_lib.py` (định nghĩa tab), `so_bo_canh.py` (ghi và sửa tab), `kiem_bo_canh.py` (B01 đến B07), `kiem_truy_vet.py` (T01 đến T07), `layout_lock.py` (dựng LAYOUT LOCK).
- **Script đổi:** `sinh_prompt.py` nhận `bien_the` (bắt buộc khi file có Sổ bối cảnh: lỗi B01), chép Lighting biến thể, thêm LAYOUT LOCK và câu NEGATIVES, `world.spatial_relation_only`; quy tắc mặc định `v18`. `xlsx_tools.py`: cột Quy tắc `v18`, `apply-visibility` hiện thêm Sổ bối cảnh, Sổ đồ vật, Điểm mơ hồ, Phiếu đối chiếu.
- **Test mới:** `tests/chay_thu_bo_canh.py` (có ca hồi quy thật T1C01 v11: B04 và T05 phải bắt).

## Hạn chế
- Công cụ kiểm khớp với **sổ**; sổ có đúng ý kịch bản hay không do Claude (Phản biện) và người dùng duyệt; mô hình video làm đúng prompt hay không chỉ biết khi xem video.
- B03 dùng tọa độ của đặc tả: bắt đặc tả tự mâu thuẫn, **không bắt được** việc mô hình tự kéo bàn ra. Hiệu lực LAYOUT LOCK và ảnh Master kèm theo là [CHƯA KIỂM CHỨNG]: thử hai bản T1C01 lại.
- Prompt dài thêm vài trăm ký tự (LAYOUT LOCK): bật `spatial_relation_only` hoặc rút khối lặp nếu quá 14.500.
- Bản v11 T1 vẫn phải dựng lại (chia clip bằng `plan`) và cần Sổ bối cảnh, Sổ đồ vật trước khi tạo prompt.

## Điều chỉnh sau
- **Mật độ thoại tối thiểu nâng từ 1,8 lên 2,5 từ/giây** (người dùng yêu cầu; gần mức đo từ hai phim mẫu 2,5 đến 2,6). Hệ quả: trên phim thử (53 clip) có 41 clip dưới ngưỡng. Cách xử lý đã chốt: clip hành động ít lời được miễn bằng `mien_mat_do_clip` kèm lý do ở cột Phản biện; không kéo dài clip hay cắt chuỗi nhân quả để đủ mật độ.

## Điều chỉnh khi dựng thật T1 (phim 剪掉他的名字)
- `layout_lock.py`: gom các vật cùng mặt tiếp cận thành một câu, câu "đúng một X" gộp một dòng (tiết kiệm khoảng 700 ký tự mỗi clip); `vi_tri_dung` viết kèm giới từ ("on the worktable").
- `sinh_prompt.py`: dòng `@KhungCuoi...` chỉ ghi khi clip có ảnh đầu (clip đầu phim, clip đổi địa điểm không có).
- Kiểm T01 chỉ so từ khóa beat với dòng "Shot n" (mô tả cỡ cảnh và In frame), không so khối TIMELINE: từ khóa beat phải khớp chữ trong In frame (dùng gốc từ: "reach", "walk").
- Ngữ nghĩa K14/K18: `In frame` là trạng thái đầu shot; sự kiện `moves` khai ở shot đang di chuyển; trạng thái cuối đuôi lấy từ `tail.people`.
