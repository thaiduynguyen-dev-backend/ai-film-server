# Spec cảnh (ver 33)

Một spec duy nhất cho một tập; mọi prompt storyboard, bảng kiểm ảnh và kiểm prompt video đọc từ đây, nên không mâu thuẫn nhau. **Spec là việc của Claude:** Jenova viết gói tham khảo (cùng định dạng bảng), Claude sửa và chốt. Ví dụ đầy đủ chạy được: `assets/spec_mau_tap4.md`. Đọc bằng `python scripts/doc_goi_jenova.py GOI.md --out spec.json`.

## Hệ tọa độ nội bộ (không đưa vào prompt gửi Dreamnia)
Mét. Gốc ở góc giữa tường cửa và tường cửa sổ. `x` từ tường cửa sổ sang tường giá sách; `y` từ tường cửa sang tường lò sưởi; `z` là độ cao. Hướng (bearing) tính độ: 0 nhìn về tường lò sưởi (+y), 90 nhìn +x, 180 nhìn về tường cửa, 270 nhìn tường cửa sổ. Phòng khác: chọn gốc và trục tương tự, ghi ở đầu spec. **Prompt luôn dùng vật mốc, không dùng la bàn hay tọa độ.**

## Các bảng (tiêu đề `## TÊN_BẢNG` rồi bảng pipe markdown)
| Bảng | Cột bắt buộc | Ý nghĩa |
|---|---|---|
| `VATMOC` | id, ten (EN), loai (`cua` hoặc `khac`), x1 y1 x2 y2 z1 z2, mo_ta | Hộp bao của cửa, cửa sổ, lò sưởi, giá sách, bàn, ghế... Tường phẳng: x1=x2 hoặc y1=y2. |
| `PHONG_THUOCTINH` | vat, thuoc_tinh, gia_tri | Ví dụ bàn: `mat_tron_huong_ve = cua` (mặt trơn quay về phía cửa), `mat_ngankeo_huong_ve = lo_suoi`. |
| `NHANVAT_DAOCU` | id, loai (`nhan_vat`/`dao_cu`), ten_asset, cao_dung, cao_ngoi, tu_khoa (EN, ví dụ `clutch`), net_ve_en (nhân vật) | Asset và từ khóa tiếng Anh dùng trong prompt. |
| `SHOT` | clip, shot, giay, nen (1 = shot nền mang trạng thái từ clip trước, không kiểm), cam_x cam_y cam_z, nhin_vao (id vật mốc, `x;y`, hoặc độ), nghieng_do (dương = chúc xuống), ong_kinh_mm (tương đương full-frame, khung dọc), dich_m (dolly: dương = tiến), co_canh, chuyen_dong, diem_ket, co_canh_en, chuyen_dong_en, diem_ket_en, nguoi_noi, nguoi_trong_khung (hậu tố `~` = có thể lọt một phần), thay_duoc, khong_duoc_thay, y_do, su_kien_dau_s, cat_duong (1 = cố ý vượt trục) | Một dòng một shot. |
| `MATRAN` | clip, shot, thuc_the, x y z, huong, nhin, tay_trai, tay_phai, trang_thai, trang_thai_en, tu_the (`dung`/`ngoi`), nguyen_nhan | **Trạng thái cuối shot**; ô trống = giữ nguyên từ shot trước. Ô đổi phải có nguyen_nhan. |
| `DIENXUAT` | clip, shot, nhan_vat, thoai, cam_xuc, nhin, mat, than, tay, chuyen_dong, giong, bat_dau_s, ket_thuc_s, phan_ung_nguoi_nghe | Xem `v33-dien-xuat.md`. Giây là giây trong clip. |
| `KICHTINH` | clip, muc_tieu, tro_ngai, buoc_ngoat, bi_lo, canh_cuoi, am_thanh_moc | Xem `v33-kich-tinh.md`. |
| `PHONG_ANH` | id, cam_x cam_y cam_z, nhin_vao, nghieng_do, ong_kinh_mm, khung (`ngang`), thay_duoc, khong_duoc_thay | Các góc nhìn của ảnh phòng (A, B). |

Tay: `tay_trai`/`tay_phai` là tay LEFT/RIGHT **theo thân người**. Giá trị: id đạo cụ đang cầm hoặc chống lên; `ban` (chống lên bàn); `co` (đưa lên cổ). Hai tay cùng một vật là hợp lệ.

## Ống kính và khung dọc 9:16
Cảm biến full-frame, khung dọc: cạnh ngắn 24 mm nằm ngang. Hfov = 2·atan(12/f): 28 mm ≈ 46°, 35 mm ≈ 38°, 50 mm ≈ 27°, 85 mm ≈ 16° (rộng khoảng 0.28 m ở 1 m). Ảnh phòng khung ngang dùng cạnh 36 mm.

## Chạy
- `kiem_v33.py SPEC --clip C ...` là cổng 10 dòng; từng kiểm chạy riêng khi cần (xem `SKILL.md`).
- `add-spec` ghi spec vào tab `Spec T{N}` của xlsx.

## Ver 34: bảng và cột mới (bắt buộc)
**SHOT** thêm: `co_canh_loai` (wide, medium_wide, medium, mcu, cu, ecu, insert), `goc_may` (ngang_mat, thap, cao, top_down, qua_vai, profile, pov), `so_nguoi_trong_khung` (= số tên trong nguoi_trong_khung), `chuc_nang_kich_tinh` (thiet_lap, doi_dau, lo_yeu, vat_chung, hoang_loan, dao_chieu, ket_treo, phan_ung, chuyen_canh), `ly_do_chon` (≥ 15 ký tự: vì sao chọn cỡ cảnh, góc, chuyển động này). Cỡ cảnh kiểm bằng cao khung = khoảng cách tới chủ thể × 36 / ống kính: ecu ≤ 0.9 m, cu và insert ≤ 1.6 m, mcu ≤ 2.4 m, medium 1.0–3.2 m, medium_wide 1.8–4.8 m, wide ≥ 3.0 m (H07).
**DIENXUAT** thêm: `vi_dong` (cử động nhỏ), `hanh_dong_giua_thoai`, `bien_doi_theo_giay` (≥ 2 mốc giây).
**NHANVAT_DAOCU** thêm: `phan_biet_en` (mỗi đạo cụ một cụm phân biệt; hai đạo cụ cùng loại phải có cả hai).
**DIPCHUYEN** (clip, shot, nhan_vat, tu_x, tu_y, den_x, den_y, bat_dau_s, ket_thuc_s, kieu, duong_di_en, ly_do). kieu: di, chay, lui, dung_day, ngoi_xuong, xoay, buoc_nua, cui, voi_tay. Tốc độ: đi ≤ 1.8 m/s, lùi ≤ 1.0, chạy ≤ 5. Đường thẳng không xuyên vật. Đổi vị trí > 0.3 m trong MATRAN phải có dòng ở đây.
**DUONGCAMXUC** (clip, giay_tu, giay_den, nhan_vat, cam_xuc, cuong_do 1–5): phủ 0 đến hết clip cho từng nhân vật, đoạn liền khác nhau, mỗi clip có biến chuyển ≥ 2 bậc.
**TRANGPHUC** (clip, nhan_vat, bo_trang_phuc, mo_ta_en) khớp **NV_BIBLE** (nhan_vat, bo, tap_tu, tap_den, mo_ta_en, dau_hieu) của gói ngữ cảnh.
**AMTHANH** (clip, shot, am_thanh_en, nguon, giay): mỗi shot ≥ 1, mỗi clip ≥ 2, không nhạc.
**BIMAT** (clip, thong_tin_id, nguoi_biet_moi, kenh) với **BIMAT_SERIES** (id, thong_tin, tap_som_nhat, tap_muon_nhat, ai_biet_cuoi): không lộ sớm hoặc muộn; người biết thêm phải có mặt trừ khi kênh là vat hoặc am_thanh.
**NOITAP** (thuc_the, vi_tri_x, vi_tri_y, tay_trai, tay_phai, trang_thai, cung_dia_diem co/khong, ly_do_cat): khớp trạng thái cuối tập trước và MATRAN đầu tập.
Kiểm các bảng này: `kiem_goi_v34.py`, `kiem_tong_the.py`; ô bắt buộc không trống và độ dài tối thiểu: `doc_goi_jenova.py` (G03, G04).
