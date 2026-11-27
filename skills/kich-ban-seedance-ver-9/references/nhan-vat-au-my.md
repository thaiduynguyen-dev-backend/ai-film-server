# Nhân vật cho khán giả Âu Mỹ

Mặc định của người dùng: thị trường **châu Âu và châu Mỹ**, thoại tiếng Anh Mỹ. Đây là **thiết kế lại**, không phải đổi tên từ phim châu Á. Mọi nhận định về AI hoặc khán giả dưới đây là `[SUY LUẬN]` trừ khi ghi khác.

## 1. Chuyển dịch động lực và xung đột
| Trục | Kiểu cũ (tránh) | Kiểu Âu Mỹ |
|---|---|---|
| Động lực | hiếu, hy sinh vì gia tộc, chịu nhục chờ thời | bảo vệ quyền lợi hợp pháp, người thân, ranh giới cá nhân; phản kháng sớm |
| Cách giải quyết | nhờ người bề trên, nhẫn nhục | hợp đồng, điều khoản, kiểm toán, quyền biểu quyết, bẫy tài chính |
| Quyền lực | mẹ chồng và nàng dâu, thứ bậc dòng họ | quỹ tín thác, ghế hội đồng, quyền thừa kế, cổ phần, bảo hiểm và viện phí |
| Giao tiếp | vòng vo, ẩn ý | trực diện, lạnh, câu ngắn tuyên bố vị thế và hậu quả |
| Nguồn gốc nhân vật | thuần một dòng họ | đa dạng thực tế (gốc Âu, Latino, da đen Mỹ, gốc Á...); chọn **một nét cụ thể** theo gói, ghi vào Thông tin cố định để mọi ảnh giữ cố định |

## 2. Tên
Chọn tên hợp bối cảnh (Mỹ, Anh, Canada...), dễ phát âm, và **chữ cái đầu khác nhau** giữa các nhân vật chính để phân biệt khi chỉ nghe (script B11). Độ dài âm tiết khác nhau càng tốt. Chọn danh xưng một lần (Mr., Mrs., tên riêng) và dùng nhất quán trong thoại cả phim. Tên asset là CamelCase không dấu (Nora, MeNora).

## 3. Dấu hiệu nhận dạng (visual tell) cho AI hình ảnh
Mỗi nhân vật chính có **một dấu hiệu duy nhất**, nhìn thấy mọi góc, gắn vào hình học đơn giản hoặc tương phản.
| Dễ giữ ổn định | Khó giữ ổn định |
|---|---|
| vật kim loại hình học (ghim cài áo, nhẫn gia huy, bật lửa) | sẹo mờ da, hình xăm nhiều chi tiết |
| phụ kiện vải tương phản gắt (băng quấn tay trắng, găng đen, cà vạt đen trơn) | hoa văn vải li ti, ren, sọc nhỏ |
| màu tóc và kiểu tóc rõ (bạc chải ngược, đen dài gợn sóng) | chi tiết nhỏ ở móng tay hoặc kẽ ngón |
Nếu dự án vẫn dùng dấu hiệu "khó giữ" (ví dụ dấu cánh bướm mờ ở cổ tay), coi là **rủi ro đã biết**: đặt thêm một dấu hiệu dễ giữ, làm ảnh góc cận cho dấu đó, và ghi vào Sổ chuẩn mỗi khi video làm sai bên hoặc làm mất.

## 4. Giọng nói (cho skill dựng viết mô tả ElevenLabs)
Kịch bản chỉ cần cho `giong` mỗi nhân vật: giọng vùng (General American, British RP, Mid-Atlantic, working-class...), âm vực (trầm, trung, cao), tốc độ (chậm, vừa, nhanh), tính cách giọng (lạnh, kiềm chế, khúm núm, gằn). Các giọng phải **phân biệt được khi nghe**. Mô tả chi tiết và nhập vào ElevenLabs là việc của skill dựng.

## 5. Thói quen hành vi nhìn thấy được (thay cho tâm lý)
Không dùng tính từ tâm lý trừu tượng ("đau đớn", "tuyệt vọng", "hối hận") làm thông tin chính; thay bằng hành vi cơ học nhìn thấy được và lặp lại cho mỗi nhân vật.
| Trạng thái | Mẫu hành vi |
|---|---|
| nữ chính kiềm chế, tính phản đòn | móng ngón cái bấm vào khớp ngón trỏ; nhìn thẳng không chớp |
| nam chính nghi ngờ hoặc dao động | xoay nhẫn bằng ngón trỏ tay kia; đầu nghiêng một bên |
| phản diện khinh miệt | ngón trỏ gõ ba nhịp lên mặt bàn; cằm hơi hếch |
| tay sai nói dối hoặc bẫy bị lật | hai tay xoa vào nhau; mũi chân hướng ra cửa |
| quản gia | hai tay chắp trước thắt lưng; mắt hạ góc 45 độ |
Ghi thói quen của từng nhân vật trong trạng thái (`thoi_quen`) và dùng nhất quán để người xem nhận ra mà không cần lời.
