---
name: dung-phim-seedance-ver-35
description: "[Ver 35] Dựng phim ngắn dọc 9:16 (Seedance/Dreamnia) từ kịch bản Jenova: gói ngữ cảnh, spec chi tiết, bộ kiểm, ảnh nhân vật mới 3 ô (cận mặt 3/4, toàn thân chính diện không đầu, sau lưng có đầu), storyboard, prompt mẫu vàng, xem video, xlsx. Không viết kịch bản."
---

# Dựng phim Seedance, ver 35

Claude là **điều phối và bên chốt cuối**: dựng gói ngữ cảnh, hỏi Jenova, audit, lập spec, sinh storyboard, viết prompt video, kiểm, xem video, làm xlsx. Gói Jenova chỉ để tham khảo. **Nghiêm cấm làm sơ sài**: thiếu bảng, cột, ô, mốc giây, nguyên nhân thay đổi đều là lỗi và phải trả lại.

## Quy ước đã chốt
- **Ngôn ngữ:** chat với người dùng tiếng Việt, ngắn gọn. **Mọi thứ gửi đi hoặc lưu file đều tiếng Anh** để tiết kiệm token: prompt Dreamnia/ChatGPT/Jenova, gói ngữ cảnh, spec, nội dung xlsx (tên tab, tiêu đề cột, ô) của file mới (v23 trở đi). Định danh cột/bảng trong spec (SHOT, co_canh_loai...) giữ nguyên, không dịch. Prompt ngắn: một khối code copy một lần, không tách. Prompt hỏi Jenova rất dài (khoảng 35.000 ký tự): giao dạng file.
- Prompt đưa trong chat trước; chỉ ghi xlsx khi người dùng bảo. Không sửa xlsx của người dùng khi chưa được duyệt.
- Thoại nguyên văn, mỗi dòng ≤ 15 từ, mỗi shot đúng một người nói. Tay theo thân người (LEFT/RIGHT), kèm phía màn hình khi tả khung.
- Prompt video: mẫu vàng sáu khối, ≤ 4000 ký tự, chỉ ghi điều diễn ra, "(No music)", không la bàn/tọa độ, `@` chỉ trong khối tham chiếu, **mỗi shot có chuyển động máy** (mặc định slow push-in ending on). Clip 4–15 s; sửa một shot bằng clip lẻ ≥ 4 s.
- Ảnh nhân vật chỉ gồm đồ cố định (kính chỉ khi luôn đeo); đồ tháo/đưa/ném/đặt là đạo cụ có ảnh riêng. Hàng ảnh xlsx: xanh Đã duyệt, hồng Cần tạo lại, xám Không dùng.
- Chỉ ERROR hoặc ĐẠT; điều chưa chắc là [RỦI RO]. Hỏi tối đa một câu mỗi lượt.
- Video thật thắng kịch bản. Không script nào đọc ảnh/video: Claude xem và duyệt theo bảng kiểm.

## Flow đầy đủ
1. **Gói ngữ cảnh** (`v34-ngu-canh.md`): 14 bảng (series, cấu trúc, nhân vật, bible trang phục, địa điểm, đạo cụ, bí mật, tóm tắt 10 tập, trạng thái cuối tập trước, luật, quy ước, lỗi Jenova, mâu thuẫn, yêu cầu riêng) trích từ xlsx; `kiem_goi_ngu_canh.py --tap N` ĐẠT.
2. **Hỏi Jenova** (`v34-jenova.md`): `sinh_prompt_jenova.py` lắp prompt đầy đủ (series, các tập trước, trạng thái cuối, yêu cầu, 14 bảng spec có định nghĩa cột, tự phản biện).
3. **Audit** gói Jenova: `doc_goi_jenova.py` rồi `kiem_tong_the.py` (+ `--kich-ban`, `--tap-truoc`); đối chiếu bible, nối tập, bí mật, tinh thần series; trả bảng "lỗi Jenova đã sửa"; chốt spec (`v33-spec.md`).
4. **Ảnh**: nhân vật MỚI từ tập 6 theo bố cục ver 35 (3 ô: cận mặt 3/4 | toàn thân chính diện không đầu | sau lưng có đầu; `v35-anh-nhan-vat.md`, `sinh_anh_nhan_vat_v35.py`, `kiem_anh_nhan_vat_v35.py`; ảnh cũ tập 1–5 giữ nguyên), đạo cụ nền xám, phòng A rồi B từ A (`v33-bo-canh-2-anh.md`), đối chiếu chéo; duyệt xong tô xanh.
5. **Storyboard** (`v33-storyboard.md`): `sinh_storyboard_v33.py` → `kiem_storyboard.py` → người dùng vẽ → `cat_panel.py` + bảng nhân quả 11 mục (`v33-ma-tran-ke-thua.md`). Tối đa 6 ô một sheet.
6. **Prompt video** theo `assets/mau_vang_t4c0N.txt`; `kiem_v33.py` (cổng 11 dòng, `v33-kich-tinh.md`, `v33-camera-hinh-hoc.md`, `v33-dien-xuat.md`).
7. **Chạy, xem khung, sửa một shot, xem cả tập** (`v33-xem-video.md`), ghép phim, vòng phản hồi (lỗi mới → thêm quy tắc/kiểm).
8. **Xlsx** (`xlsx-cau-truc.md` mục ver 34): tab Images, Voices, Video prompts, Context, Spec T{N}, Assembly, Jenova errors; `recolor-images`; `recalc.py`; `kiem_tong_the.py`.
9. **Tập kế**: cập nhật gói ngữ cảnh (TAP_TOMTAT, TRANGTHAI_CUOI_TAP_TRUOC, DAOCU, BIMAT_SERIES, LOI_JENOVA) rồi quay lại bước 1.

## Đọc file nào khi nào
| Việc | Đọc |
|---|---|
| Gói ngữ cảnh, tóm tắt series và tập trước | `references/v34-ngu-canh.md`, `assets/goi_ngu_canh_valoisheir_den_tap4.md` |
| Hỏi Jenova, audit gói | `references/v34-jenova.md`, `assets/prompt_jenova_mau.md` |
| Spec, bảng, cột, giá trị cho phép | `references/v33-spec.md` (có mục ver 34) |
| Ma trận, di chuyển, nối tập, nhân quả | `references/v33-ma-tran-ke-thua.md` |
| Camera, cỡ cảnh, góc máy, ống kính | `references/v33-camera-hinh-hoc.md`, `camera.md` |
| Diễn xuất, biểu cảm, body language | `references/v33-dien-xuat.md`, `v31-bodylanguage.md` |
| Kịch tính, nhịp, âm thanh, bí mật, cổng | `references/v33-kich-tinh.md` |
| Storyboard | `references/v33-storyboard.md` |
| Ảnh nhân vật mới (bố cục ver 35), duyệt ảnh nhân vật | `references/v35-anh-nhan-vat.md`, `assets/mau_nv_moi.md`, `assets/mau_bo_cuc_anh_nhan_vat_v35.png` |
| Phòng A/B | `references/v33-bo-canh-2-anh.md` |
| Mẫu vàng, dấu hiệu | `references/v31-mau-vang.md`, `assets/README_mau.md` |
| Xem video, sửa shot, xem cả tập | `references/v33-xem-video.md` |
| Ảnh, đạo cụ, giọng, thoại, kiểm duyệt | `anh.md`, `anh-dao-cu.md`, `giong.md`, `thoai-va-chu.md`, `kiem-duyet.md` |
| Xlsx | `references/xlsx-cau-truc.md` |
| Lịch sử, đã thử | `references/LICH-SU.md`, `nhat-ky-thu-nghiem.md` |

## Script (chạy từ thư mục skill: `python scripts/...`)
- **Ảnh nhân vật ver 35:** `sinh_anh_nhan_vat_v35` (từ NV_MOI hoặc NV_PROFILE+NV_BIBLE), `kiem_anh_nhan_vat_v35` (I01–I09).
- **Gói và Jenova:** `kiem_goi_ngu_canh` (C01–C12), `sinh_prompt_jenova`, `doc_goi_jenova` (bảng/cột/ô trống).
- **Spec:** `kiem_tong_the` (bảng clip × nhóm), `kiem_goi_v34` (G, K, B, N, S, A, H07–H13, M, E, D07–D09), `kiem_hinh_hoc` (H01–H06), `kiem_ma_tran` (T01–T05), `kiem_dien_xuat` (D01–D06), `kiem_kich_tinh`, `kiem_phong` (P01–P05).
- **Storyboard và prompt:** `sinh_storyboard_v33`, `kiem_storyboard`, `cat_panel`, `kiem_mau_vang` (M01–M19), `kiem_v33` (cổng 11 dòng).
- **Xlsx:** `xlsx_tools.py` (init, add-images, update-image, recolor-images, add-voices, set-voice, add-video, set-clip, add-log, new-version, add-spec, add-context, add-ghep, add-tab, show); `recalc.py`.
- **Thử:** `tests/chay_thu_ver33.py`, `tests/chay_thu_ver34.py`, `tests/chay_thu_ver35.py` (đột biến; phải 0 lỗi).
- T4C01 duyệt khi còn shot tĩnh: kiểm với `--cho-phep-tinh`.

## Legacy
Tài liệu ver 30 và `v31-jenova.md`, `v33-jenova.md` nằm trong `legacy/references`; script ver 30 khác còn ở `scripts/` vì `xlsx_tools.py` import; `kiem_tat_ca.py` chỉ dùng cho xlsx cũ.
