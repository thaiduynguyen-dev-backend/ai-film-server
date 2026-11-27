# Phản ứng qua lại giữa các chủ thể

Mọi thứ trong khung phải **phản ứng với nhau** như phim đang diễn ra. Người dùng chỉ ra lỗi thật: ở T1C04, Baker giật túi khỏi Nora mà Nora đứng yên như tượng (prompt chỉ tả hành động của Baker). Cùng dạng lỗi: MeNora ngồi dậy vì không khóa trạng thái (T1C03), Damian bóp cằm Nora mà Nora "không cử động" (T1C07 bản cũ).

Độ tin cậy: các quy tắc và bảng chọn shot dưới đây là **đang thử** (ghép từ ba bảng A.1, A.2, A.3 trong `camera.md`, chưa chạy trên Dreamnia).

## Mục lục
1. Quy tắc
2. Bảng: loại phản ứng, cỡ cảnh, góc máy, chuyển động
3. Ngân sách shot
4. Cách viết trong timeline
5. Kiểu phản ứng của từng nhân vật
6. Kiểm

## 1. Quy tắc
1. **Mỗi hành động tác động lên chủ thể khác phải có phản ứng của chủ thể đó** trong khoảng 0,5 giây, viết thành cặp "hành động, phản ứng" trong cùng khối timeline.
2. **Phản ứng có bốn tầng, chọn ít nhất một:** thân thể (giật mình, lảo đảo, siết tay), nét mặt (mắt, môi, hàm), ánh nhìn (nhìn theo vật, liếc về phía tiếng động), hành vi (lùi, đứng dậy, quay đi, giữ nguyên có chủ ý).
3. **Đúng tính cách.** Mỗi nhân vật một kiểu phản ứng (xem mục 5). Nora nén cảm xúc: mím môi, ngón tay siết, thở rít, không lùi. Elena nhếch miệng. Damian mỉm cười lạnh.
4. **Vật cũng phản ứng vật lý:** tóc và áo đung đưa, giấy rơi, lửa bập bùng, xe lăn rung. Không để vật đứng im sau cú tác động.
5. **"Đứng yên" chỉ dùng khi có chủ ý** và kèm dấu hiệu nén ("her fingers curl", "her breath catches"). Cấm câu "does not move" cho người đang bị tác động.
6. **Khóa nhân vật thụ động** (người nằm giường): "nằm yên, tay trống, không cử động, mắt nhắm". Ghi vào CAST RULES, HARD RULES và dòng In frame của mọi shot có người đó.
7. **Phản ứng trước khi tác động đến:** khi có dấu hiệu báo trước (nhẫn xoay trên găng, tiếng bánh xe), người nghe phản ứng trước (dừng bước, ngẩng đầu).

## 2. Bảng: loại phản ứng, cỡ cảnh, góc máy, chuyển động
Theo đúng ba bảng trong `camera.md`.

| Loại phản ứng | Cỡ cảnh (A.1) | Góc máy (A.2) | Chuyển động (A.3) | Ghi chú |
|---|---|---|---|---|
| Thân thể khi bị tác động (bị giật túi, bóp cằm, đẩy) | Trung cảnh rộng hoặc Two-shot | Ngang hông (Profile) hoặc 3/4 trước | Handheld hoặc Tracking | Người tác động và người bị tác động cùng khung, ghi ai trái ai phải |
| Nét mặt, cảm xúc (sốc, sợ, giận, nhục) | Cận mặt | 3/4 trước (mặc định) | Steady push-in | Giữ 1,5 đến 3 giây |
| Khoảnh khắc nhận ra, sốc đột ngột | Đặc tả (mắt, môi), 1 đến 2 giây | Chính diện (Frontal) | Push-in nhanh hoặc Static | Chỉ dùng ở đỉnh cảm xúc |
| Phản ứng với một vật (điện thoại cháy, ly vỡ) | Insert vật, rồi cắt cận mặt người xem | POV khi "nhân vật thấy điều gây sốc" | Static hoặc push-in | Ghi kích thước vật; cắt trên hành động |
| Quyền lực lệch (kẻ áp đảo, người bị dồn) | Medium hoặc Cận mặt | Low angle cho kẻ áp đảo, High angle cho người bị dồn | Steady push-in | Dùng ít, không đổi góc liên tục |
| Người nghe phản ứng khi người khác nói | Cận mặt người nghe, 1 đến 1,5 giây, không thoại | 3/4 trước hoặc Over the shoulder | Push-in nhẹ | Cắt ở từ khóa của câu thoại |
| Chuyển chú ý giữa hai người | Two-shot hoặc Medium | Ngang hông | Rack focus | Thay cho hai cú cắt khi hết ngân sách shot |
| Phản ứng nhóm (đám đông, người hầu) | Trung cảnh rộng hoặc Toàn thân | Ngang tầm mắt | Static hoặc pan nhỏ | Một người nổi bật làm trọng tâm |
| Phản ứng bằng di chuyển (lùi, đứng dậy, quay đi) | Toàn thân hoặc Trung cảnh rộng | Sau lưng khi rời đi, ngang hông khi lùi | Tracking hoặc Pedestal | Kiểm hướng đi bằng `bo_cuc.py` |
| Phản ứng với tiếng động ngoài khung (cửa đóng) | Trung cận người nghe, 1 đến 1,5 giây | 3/4 trước | Push-in nhẹ | Ghi mốc giây của tiếng động |

Giữ luật một chuyển động máy mỗi khối, không dùng "slow", không orbit trong phòng kín.

## 3. Ngân sách shot
Tối đa 5 shot mỗi clip, mỗi shot tối thiểu khoảng 1 giây; shot phản ứng cận mặt 1 đến 1,5 giây. Hết ngân sách thì đưa cả hành động và phản ứng vào **một** Two-shot hoặc Trung cảnh rộng thay vì thêm shot. Phản ứng thứ yếu có thể nằm trong shot rộng của clip (nhưng nhỏ, mặt dễ sai).

## 4. Cách viết trong timeline
Mẫu: "At {t} s {A làm X}; at {t+0.3} s {B phản ứng Y}." Ví dụ (T1C04, Baker lấy túi): "At 1.4 s Baker's gloved hand closes on the strap and lifts it over Nora's head; at 1.6 s Nora's shoulder jerks, her free hand flies to the bag and then drops as the strap slides free, her eyes following the bag in his hand."
Khi người nghe phản ứng với lời nói, đặt phản ứng ở shot cận của người nghe, không để họ khép môi đứng yên.

## 5. Kiểu phản ứng của từng nhân vật
Ghi ở Thông tin cố định, mỗi nhân vật một dòng (mục "Kiểu phản ứng"): nén hay bùng, nhìn đi hay nhìn thẳng, lùi hay giữ chỗ, dấu hiệu nhỏ (ngón tay, hơi thở, khóe miệng). Đề xuất ví dụ từ dự án Reverse: Nora nén (mím môi, siết tay, thở rít, không lùi); Elena nhếch miệng, nghiêng đầu; Damian mỉm cười lạnh, đồng tử co lại; Baker giữ nguyên nét mặt, chỉ khựng nửa nhịp.

## 6. Kiểm
`kiem_prompt.py` cảnh báo W10 khi một khối timeline có động từ tác động (grab, clamp, pull, hurl, shove...) mà không có từ khóa phản ứng. Kiểm theo từ khóa nên có thể báo thừa, và không bắt được mọi cách diễn đạt. Phản biện có dòng "Phản ứng" (xem `phan-bien.md`).
