# Gói ngữ cảnh cho Jenova (ver 34)

Jenova viết tập mới **chỉ đúng khi biết cả bộ phim**. Gói ngữ cảnh là một file markdown nhiều bảng, Claude dựng từ xlsx và các tập đã quay, người dùng xác nhận chỗ đánh dấu [XÁC NHẬN]. Mẫu thật (ValoisHeir đến hết tập 4): `assets/goi_ngu_canh_valoisheir_den_tap4.md`.

## 14 bảng bắt buộc
| Bảng | Nội dung | Nguồn trích |
|---|---|---|
| SERIES | tên, logline, thể loại, giọng điệu, chủ đề, phong cách hình, thị trường, thế giới, ngôn ngữ thoại, số tập, thời lượng, điều cấm, mức nhạy cảm, chuẩn thoại, kết cục dự kiến, quy ước sản xuất | tab Nguồn - Thông tin chung, Thông tin cố định |
| CAU_TRUC | các khối và tập, mỗi khối một tóm tắt | Nguồn - Thông tin chung (Overall Storyline) |
| NV_PROFILE | vai trò, tuổi, nét mặt, ngoại hình cố định, giọng, thói quen, trạng thái cơ thể theo tập, cung thay đổi, tập xuất hiện | Nguồn - Hồ sơ nhân vật |
| NV_BIBLE | bộ trang phục theo khoảng tập (mô tả EN, dấu hiệu nhận dạng) | Hồ sơ nhân vật, ảnh đã duyệt |
| DIADIEM | địa điểm, tập dùng, góc ảnh có sẵn, vật mốc, ánh sáng | Sổ bối cảnh, Thông tin cố định |
| DAOCU | đạo cụ, từ khóa EN, vai trò, **phan_biet_en**, trạng thái hiện tại | Sổ đồ vật, Ảnh tham chiếu |
| BIMAT_SERIES | thông tin bí mật, tập sớm nhất/muộn nhất được lộ, ai biết cuối cùng | Bản đồ bí mật trong Thông tin chung + sự kiện đã quay |
| TAP_TOMTAT | 10 tập: tên, diễn biến, địa điểm, nhân vật mới, bí mật mới, đảo chiều, thoại mở, câu treo, trạng thái (da_quay/chua_viet), ghi_chu_video | Nguồn - Tóm tắt tập, Nhật ký, video đã xem |
| TRANGTHAI_CUOI_TAP_TRUOC | vị trí (x,y), tay trái/phải, trạng thái của mọi người và đạo cụ ở cuối clip cuối tập N-1 | MATRAN của tập N-1 (video thật thắng kịch bản) |
| LUAT_THE_GIOI | luật vật lý, bí mật, cái không bao giờ xảy ra | Thông tin cố định |
| QUY_UOC_QUAY | luật dựng đã chốt (mỗi shot một người nói, có chuyển động máy, A/B, không nhạc ...) | SKILL.md |
| LOI_JENOVA | lỗi Jenova đã mắc + cách phòng tránh | bảng "lỗi Jenova đã sửa" các tập trước |
| MAU_THUAN_CAN_GIAI_QUYET | chỗ các nguồn mâu thuẫn hoặc thiếu, kèm đề xuất | Claude rà soát |
| YEU_CAU_RIENG_TAP | yêu cầu của người dùng cho tập N | người dùng |

## Quy trình
1. Trích từ xlsx bản mới nhất (`xlsx_tools.py show`, đọc tab nguồn và sổ). Đọc trực tiếp các tab Nguồn, không tóm tắt lại bằng trí nhớ.
2. Điền bảng, ghi `[XÁC NHẬN]` ở mọi chỗ suy đoán; video thật thắng kịch bản (ghi vào `ghi_chu_video`).
3. Rà mâu thuẫn giữa nguồn (bản đồ toàn phim vs tóm tắt tập, bio vs tập đã quay, thời lượng thật vs chuẩn) và ghi vào MAU_THUAN_CAN_GIAI_QUYET với đề xuất.
4. `python scripts/kiem_goi_ngu_canh.py GOI.md --tap N` phải ĐẠT (C01 đến C12).
5. `python scripts/sinh_prompt_jenova.py GOI.md --tap N --out prompt.txt`: lắp prompt đầy đủ (mẫu `assets/prompt_jenova_mau.md`). Prompt rất dài (khoảng 35.000 ký tự): đưa người dùng dưới dạng file, không dán vào khối code của chat.
6. Sau mỗi tập: cập nhật TAP_TOMTAT (trạng thái, ghi_chu_video), TRANGTHAI_CUOI_TAP_TRUOC (đổi sang tập mới), DAOCU, BIMAT_SERIES, LOI_JENOVA (thêm lỗi mới), MAU_THUAN (xóa chỗ đã giải).

## Ngôn ngữ
Gói ngữ cảnh và mọi thứ gửi Jenova viết hoàn toàn tiếng Anh (dịch khi trích từ tab nguồn tiếng Việt). Chỉ chat với người dùng dùng tiếng Việt.
