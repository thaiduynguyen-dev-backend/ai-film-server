# Tab "Yêu cầu kịch bản T{N}" (dựng ghi, skill kich-ban-seedance-ver-9 đọc)

Sau khi dựng và duyệt xong tập N-1, tạo tab này để skill kịch bản viết tập N đúng với **video thật**. Không còn bước sao chép sang AI khác: hai skill đọc cùng file xlsx. Lệnh: `add-next-request`, `set-next-request` (`xlsx-cau-truc.md`).

| Khối | Nội dung | Nguồn |
|---|---|---|
| 1. Diễn biến tập N-1 theo video thật | 6 đến 10 dòng; phần khác kịch bản ghi riêng | Nhật ký, video |
| 2. Trạng thái cuối tập N-1 (khung cuối thật) | mỗi nhân vật: vị trí (mét), tư thế, trang phục, thương tích, đồ cầm (tay nào); đạo cụ ở đâu; ai biết gì | **khung cuối thật**, không lấy từ prompt |
| 3. Đã ổn | nối clip, vị trí, phản ứng, ảnh tham chiếu | phần kiểm của Claude |
| 4. Cần đẩy | cao trào đầu tập và câu treo cuối tập: điểm đang yếu | người dùng và Claude chốt sau khi xem video |
| 5. Yêu cầu riêng | của người dùng | người dùng |
| 6. Tham chiếu | tab nào, tập nào skill kịch bản phải đọc | skill |

Khối 1 đến 4 ở **Nháp** khi giao file cùng tab video (chưa có video thật); chỉ **Đã chốt** sau khi người dùng gửi video, feedback và Claude đã đối chiếu khung cuối thật. Mỗi chỗ video khác kịch bản ghi thêm một dòng **Sổ chuẩn** (`add-canon`), kèm khung cuối thật của clip cuối tập (mục "Khung cuối ..."). Quy tắc: video là chuẩn; kịch bản sửa theo video.
Ba trường cuối tập (`diem_noi`, `cao_trao_dau_tap_sau`, `kieu_mo_tap_sau`) do kịch bản ghi trong META; mình đọc để chọn kiểu kết A hoặc B (`ket-tap.md` mục 0, `giao-thuc-2-skill.md` mục 4). Thiếu thì ghi CẦN XÁC NHẬN, tạm dùng kiểu B.
