# Diễn xuất toàn thân cho shot wide và trung cảnh

Người dùng chốt: cảnh wide đang đơn điệu vì nhân vật chỉ đứng và nhìn, thiếu body language. Quy tắc (ver 17: do Claude kiểm trong Phản biện, script không còn báo): trong shot wide hoặc trung cảnh dài hơn 2,0 giây, **mỗi người trong khung** có ít nhất một hành động toàn thân **có mốc giây** (`At 6.3 s ...`); ánh nhìn và nét mặt không đủ. Người chỉ lộ một phần (chỉ tay, chỉ bàn chân) được miễn.

## Kênh diễn xuất (chọn 2 đến 3 kênh mỗi người mỗi shot)
| Kênh | Ví dụ viết trong prompt |
|---|---|
| Trọng tâm | dồn trọng lượng lên chân trước, ngả ra sau, đổi chân trụ |
| Tư thế thân | thẳng lưng nâng cằm, cúi vai, nghiêng thân sang trái |
| Tay làm việc với đồ | gõ ngón cái găng lên tay vịn, kéo găng, xoay nhẫn, siết gấu váy, lau lòng bàn tay vào váy |
| Di chuyển trong khung | nhích một bước, nghiêng xe lăn vài phân, đổi chỗ đứng nửa bước |
| Nhịp và thở | hít chậm rồi giữ, thở ra khi buông vai |
| Vai và cổ | hạ vai, nghiêng cổ, nuốt |
| Tương tác môi trường | chạm mép bàn, dẫm chân lên mảnh vỡ sát gót, vén tà váy |

## Ba lớp trong một shot wide
Tiền cảnh (người hoặc vật gần máy làm một việc nhỏ), hậu cảnh (người thứ ba đứng tĩnh nhưng có vi chuyển động: chỉnh cổ tay áo, đổi chân) và môi trường (lửa, con lắc, bóng). Mỗi lớp có ít nhất một chuyển động để khung không chết.

## Theo thế thượng và thế hạ
Bảng `dien_xuat` của kịch bản (tư thế, trọng tâm, nhịp, hành động quen tay, thế thượng, thế hạ) cho dựng biết nhân vật diễn gì khi quyền lực lên hoặc xuống (`gia_tri: quyen_luc`). Ví dụ Nora: thế thượng bước tới một nhịp và hạ vai; thế hạ lùi nửa bước nhưng không cúi đầu. Damian: thế thượng hạ cằm nhìn xuống; thế hạ siết quai hàm im lặng. Baker: thế thượng và thế hạ đều chỉ chắp tay chặt hơn.

## Cách viết
- Mỗi người một câu hành động có mốc giây, động từ cơ thể: "At 4.2 s Nora shifts her weight onto her front foot and squeezes the torn hem with her left hand."
- Không dùng hành động độn không mang nghĩa (hít sâu, ngực phập phồng); hành động phải gắn với thế của nhân vật hoặc với việc đang diễn ra.
- Giới hạn "tối đa 2 nhân vật chủ động mỗi beat" chỉ tính đổi vị trí hoặc đổi vật; body language nhỏ không tính, và nhân vật thứ ba vẫn phải có body language.
- Dòng `dien:` của beat trong kịch bản là gợi ý gốc; dựng có thể bổ sung nhưng không trái thế của nhân vật.
- Đuôi tham chiếu (1 giây, bị cắt ở hậu kỳ) được miễn body language và mốc giây; chỉ giữ vị trí và tay trái phải (K15).
