# Luồng làm việc, cổng duyệt, cách hỏi

## Mục lục
1. Câu hỏi khởi động dự án
2. Quyết định của AI và của người dùng
3. Bốn cổng duyệt
4. Cách trình bày lựa chọn A và B
5. Trạng thái và tệp: cái gì nằm ở đâu

## 1. Câu hỏi khởi động dự án
Hỏi **một câu mỗi lượt**, mỗi câu có mặc định; người dùng nói "mặc định" là đủ. Điều sẽ sai nếu không hỏi ghi ở cuối mỗi dòng. Bỏ qua câu nào người dùng đã trả lời.

| # | Câu hỏi | Mặc định | Sai nếu không hỏi |
|---|---|---|---|
| 1 | Số tập và chế độ: phim dài (khối 1 của N tập, kết treo) hay mini-series kết đóng? | phim dài, mỗi khối kết ở ngưỡng paywall | viết nhầm cấu trúc, mất động lực mở khóa tập sau |
| 2 | Thị trường và ngôn ngữ thoại | **châu Âu và châu Mỹ, thoại tiếng Anh Mỹ** (mặc định của người dùng) | sai tên, bối cảnh, độ dài thoại |
| 3 | Mức nhạy cảm: NHE hay VUA? Nếu VUA: những cách chạm nào đã có tiền lệ qua nền tảng? | NHE | clip bị chặn khi dựng |
| 4 | Kết cục: thắng trọn, thắng có giá, hay bi kịch? | thắng có giá | tuyến cuối lệch |
| 5 | Phản diện cuối cùng là ai, có đổi chiều không? | không đổi chiều | loãng đòn trừng phạt ở khối 5 |
| 6 | Tuyến tình cảm chiếm bao nhiêu? | phụ trợ, nảy sinh từ hợp tác | phim thành ngôn tình hoặc thiếu hơi ấm |
| 7 | Nhịp leo thang | gắt, 1 đến 2 tập một biến chuyển quyền lực | cảnh chết, đệm nội tâm |
| 8 | Điều cấm tuyệt đối của dự án | không người lạ cứu nguy, không chữ trên hình, không bạo lực lên người yếu | giải quyết bằng deus ex machina |
| 9 | Ý tưởng, nhân vật, bối cảnh đã có (dán gì có) | không có | phát minh thứ người dùng đã có |

Thị trường và thoại là mặc định của người dùng nên **không hỏi lại** trừ khi dự án nói khác.

## 2. Quyết định của AI và của người dùng
**AI tự quyết:** cách chia câu thoại cho đúng trần; thứ tự thao tác hai tay; gán loại tập và loại câu treo trong khối; chọn dời điểm gieo mầm khi video lệch (cấp 1 đến 3 của phiếu thay đổi); mã chức năng lời thoại; chi tiết vi mô (đồ vật nhỏ, vị trí đứng) không đổi tuyến truyện.

**Phải hỏi người dùng (hai phương án A và B):** sinh tử bất kỳ nhân vật có tên; tiết lộ bí mật sớm hơn điểm nổ đã duyệt; thêm nhân vật có thoại hoặc địa điểm mới ngoài danh mục; đổi quan hệ gia đình hoặc liên minh lớn; chọn nhánh ở tập ngưỡng paywall; mọi thay đổi cấp 4; thêm kiểu chạm người chưa có tiền lệ; đổi kết cục.

## 3. Bốn cổng duyệt
| Cổng | AI giao | Người dùng duyệt | Chuyển cấp khi |
|---|---|---|---|
| 1. Premise | tờ premise một trang, 5 bài kiểm | logline, xung đột, đồng hồ đếm ngược, kết cục | `kiem_ban_do.py` không còn B09 |
| 2. Bản đồ cả phim | khối, bí mật, bản đồ từng tập, sổ mầm | nhịp, đòn đảo, tuyến | `kiem_ban_do.py` 0 mục B01 đến B03, B06, B07, B12 |
| 3. Gói sản xuất | danh sách tài sản, trang phục theo tập, địa điểm | số lượng ảnh và giọng cần làm | skill dựng nhập vào Thông tin cố định |
| 4. Kịch bản tập | tóm tắt tập, câu treo, ĐIỂM NỐI, các CẦN XÁC NHẬN; tệp .md đã nhúng xlsx | nhân quả, nhịp, thoại, rủi ro kiểm duyệt | `kiem_tap.py` 0 lỗi E |

## 4. Cách trình bày lựa chọn A và B
Không hỏi chung chung ("bạn muốn tiếp tục thế nào?"). Mẫu:

> Điểm cần quyết: <một câu>.
> **Phương án A** (<tên>): <việc xảy ra> → ưu: <...>; rủi ro: <...>.
> **Phương án B** [KHUYẾN NGHỊ MẶC ĐỊNH] (<tên>): <...> → ưu: <...>; rủi ro: <...>.
> Mặc định chọn B nếu bạn không nói gì khác.

Câu hỏi tốt: một câu, có mặc định, nêu hậu quả của từng lựa chọn lên các tập sau.

## 5. Trạng thái và tệp
- `Trạng thái kịch bản` (tab xlsx, JSON): premise, nhân vật, bí mật, mầm, sự kiện, khối, bản đồ tập, lịch trang phục. **Nguồn duy nhất** cho script. Sửa bằng `state_tool.py`, không sửa tay.
- `Kịch bản tổng`, `Chỉ mục kịch bản`, `Kịch bản T{N}`: tab đọc được, ghi từ trạng thái và từ tệp tập.
- `Sổ chuẩn`: do skill dựng ghi (video thật). Skill này **chỉ đọc**.
- `Yêu cầu kịch bản T{N}`: do skill dựng điền sau khi dựng xong tập N-1 (diễn biến thật, khung cuối thật, phần đã ổn, cần đẩy gì). Đọc trước khi viết tập N.
- Tệp `.md` từng tập: bản dễ đọc, cùng nội dung với tab `Kịch bản T{N}`; mã băm trong chỉ mục để phát hiện sửa tay.
