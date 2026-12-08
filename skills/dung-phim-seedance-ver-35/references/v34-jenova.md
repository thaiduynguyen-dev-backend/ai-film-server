# Hỏi Jenova và audit gói (ver 34)

Gói Jenova là **tham khảo**; Claude là bên chốt cuối. Không ai được viết sơ sài: thiếu bảng, thiếu cột, ô trống, ô quá ngắn đều bị `doc_goi_jenova.py` và `kiem_goi_v34.py` báo lỗi và gói bị trả lại.

## Bước 1. Dựng prompt hỏi Jenova tập N
1. Gói ngữ cảnh (`v34-ngu-canh.md`): 14 bảng, trích từ xlsx bản mới nhất, kiểm `kiem_goi_ngu_canh.py --tap N` ĐẠT.
2. `python scripts/sinh_prompt_jenova.py GOI.md --tap N --out prompt.txt`.
3. Prompt gồm: A toàn bộ series (tinh thần, nhân vật, bible trang phục, địa điểm, đạo cụ, bí mật, luật, quy ước); B mọi tập đã xảy ra và trạng thái cuối tập N-1; C kế hoạch tập N, yêu cầu riêng của người dùng, mâu thuẫn cần giải, lỗi Jenova đã mắc; D các sản phẩm: D1 kịch bản, D2 14 bảng spec với định nghĩa từng cột và giá trị cho phép, D3 prompt storyboard (tham khảo), D4 tự phản biện có bảng kiểm từng clip.
4. Giao người dùng dưới dạng file (khoảng 35.000 ký tự).

## Bước 2. Audit gói Jenova (Claude)
1. Tách bảng: `python scripts/doc_goi_jenova.py GOI_JENOVA.md --out spec.json` (bảng, cột, ô trống).
2. `python scripts/kiem_tong_the.py spec.md --kich-ban kichban.txt --tap-truoc spec_tap_truoc.md` (bảng clip x nhóm kiểm: G, V34, H, T, D, K, P). V34 gồm G03–G06, K10–K13, B01–B03, N01–N03, S01–S03, A01–A03, H07–H13, M01–M05, E01–E04, D07–D09.
3. Đối chiếu tay những thứ script không biết: trang phục đúng tinh thần, tính cách và giọng điệu từng nhân vật, nhịp kịch, cảm xúc hợp lời thoại, thông tin người xem có hợp lý, mâu thuẫn so với tập đã quay (video thật thắng kịch bản).
4. Giao người dùng bảng **lỗi Jenova đã sửa** (dòng, mã lỗi, lỗi, bản sửa). Lỗi mới → thêm vào LOI_JENOVA của gói ngữ cảnh.
5. Spec chốt rồi mới sinh storyboard (`v33-storyboard.md`).

## Bảng của gói (đủ 14) và nơi định nghĩa cột
Xem `v33-spec.md` (mục Ver 34). Bảng mới của ver 34: DIPCHUYEN, DUONGCAMXUC, TRANGPHUC, AMTHANH, BIMAT, NOITAP; cột mới của SHOT (co_canh_loai, goc_may, so_nguoi_trong_khung, chuc_nang_kich_tinh, ly_do_chon), DIENXUAT (vi_dong, hanh_dong_giua_thoai, bien_doi_theo_giay), NHANVAT_DAOCU (phan_biet_en).
