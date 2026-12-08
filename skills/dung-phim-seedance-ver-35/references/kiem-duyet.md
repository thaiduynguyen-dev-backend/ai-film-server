# Kiểm duyệt nền tảng (Dreamnia)

Dreamnia có thể chặn clip với thông báo "nội dung không phù hợp". Tài liệu này ghi cái đã biết, cái mới chỉ là giả thuyết, và cách làm để không tốn nhiều lần chạy. Độ tin cậy: **đang thử**, dữ liệu mới có từ một clip (T1C02 phim Reverse).

**Ver 14: viết đúng kịch bản trước, không tự nhẹ hóa.** Tài liệu này dùng (a) để ghi mức rủi ro Thấp/Trung bình/Cao vào tab prompt, (b) khi một clip bị chặn thì làm theo mục 4 và 5. Từ khóa lẻ không phải lỗi: `kiem_prompt.py` chỉ in dòng "Rủi ro từ khóa", không bắt sửa.

## Mục lục
1. Bằng chứng thật
2. Điều chưa biết
3. Hạng mục cần soi (Bước 1 và Bước 5)
4. Bản nhẹ làm mặc định cho clip nguy cơ Cao
5. Khi bị chặn: không sửa từng khối
6. Ghi kết quả
7. Bản quyền và chữ trên giấy tờ

## 1. Bằng chứng thật (T1C02, đều chạy trên Dreamnia)
| Bản | Thay đổi chính | Kết quả |
|---|---|---|
| v19 | Thoại "pull the plug on your mother's ventilator", ném giấy trúng má, ngón tay chọc trán, mẹ có ống oxy và dây truyền | Bị chặn. Dreamnia nêu: thoại đe dọa mạng sống, hành vi bạo lực, chủ đề xung đột |
| v20 | Chỉ đổi thoại sang "stop paying your mother's hospital bills before midnight" | Bị chặn |
| v21 | Giấy ném xuống sàn, ngón tay chỉ không chạm | Bị chặn |
| v21b | Thêm: bỏ ống oxy và dây truyền | Bị chặn |
| v22 | Thêm: thoại rút ngắn, giọng lạnh phẳng ("Sign the papers tonight, or the money stops." / "Then neither of us gets a dime from the Vances."), "forces" đổi thành "coldly presses" | **Qua** |
- T1C01 (nhân vật váy cưới rách, không thoại, không bạo lực) chạy được, nên ảnh nhân vật và váy không phải nguyên nhân.
- Người dùng xác nhận chạm nhẹ vào mặt hoặc trán và bóp cằm vẫn qua được (người dùng báo, chưa ghi rõ clip nào). Phản hồi đầu của Dreamnia lại nêu "ngón tay chọc trán", nên điểm này chưa khớp; theo dõi thêm.

| Bản Dreamnia sửa | Thoại dùng từ thanh toán, bảo hiểm ("payment settlement", "coverage", "payout", "estate"); "ventilator" thành "patient monitor" ở âm thanh và ánh sáng; MeNora "resting peacefully"; "notice sheets" thành "overdue bill sheets"; thêm "no violence, no harm, no threats to physical safety"; "anger" thành "frustration"; giữ ném giấy xuống sàn, ngón tay chỉ, Nora ngồi, vật "ventilator unit" ở SPATIAL LOCK | **Qua** |
Lần chạy lại bản ở dòng v22 (với thêm shot 4 wide và vài chi tiết nhỏ) bị chặn; bản Dreamnia sửa thì qua. Nghi vấn: từ ngữ về sinh mạng và thiết bị y tế, không phải hành động.

## 2. Điều chưa biết
- v22 đổi nhiều thứ cùng lúc, nên **không biết yếu tố nào quyết định**. Nghi vấn mạnh nhất (suy đoán): cách diễn đạt đe dọa ("mother", "hospital bills", "before midnight", giọng rít, từ "forces").
- Dreamnia đọc chữ trong prompt, ảnh tham chiếu hay cả hai: chưa biết.
- Mức độ dùng được của các từ khóa trong `scripts/kiem_prompt.py` là giả thuyết; kết quả không phải lỗi, chỉ in thành dòng "Rủi ro từ khóa".
Khi có dữ liệu mới, cập nhật mục 1 và danh sách từ khóa.

## 3. Hạng mục cần soi
Ghi mức Thấp / Trung bình / Cao và lý do vào cột "Mức rủi ro" và "Rủi ro còn mở" của tab prompt video, cùng lúc với cột Phản biện.
- **Thoại:** đe dọa liên quan đến mạng sống hoặc cái chết; nhắc thiết bị y tế duy trì sự sống; đe dọa kèm hạn chót ("before midnight"); giọng rít, dọa nạt.
- **Hành động:** ném đồ trúng người, bóp cổ, đẩy, kéo, vật vỡ bay về phía người. Chạm nhẹ vào mặt hoặc trán và bóp cằm: không đưa vào danh sách (xem mục 1).
- **Hình ảnh:** người bệnh hoặc hôn mê gắn ống, dây, máy; người yếu thế bị đe dọa.
- **Từ khóa lẻ:** `kiem_prompt.py` quét SCENE, START STATE, TIMELINE, SOUND và dòng mở đầu, in thành "Rủi ro từ khóa" (không phải lỗi). Không quét NEGATIVES và HARD RULES (vì ở đó có "no blood" và tương tự).

## 4. Bản nhẹ (chỉ dùng khi clip bị chặn)
Clip bị chặn thì viết bản nhẹ vào cột Prompt, giữ bản đúng kịch bản trong cột Phản biện để quay lại. Một bộ gồm bốn thứ, áp dụng **cùng lúc**:
- **Thoại:** ngắn, giọng phẳng, lạnh, đe dọa về tiền hoặc quan hệ; không nhắc mạng sống; không nhắc thiết bị y tế; không kèm hạn chót.
- **Hành động:** vật rơi xuống sàn thay vì trúng người; không bóp cổ, không đẩy, không kéo.
- **Hình ảnh:** bỏ ống, dây, máy gắn vào người bệnh; người bệnh chỉ nằm.
- **Từ ngữ:** "coldly presses" thay "forces"; bỏ các động từ mạnh (hurl, stab, slap).
- **Khuôn Dreamnia (đã qua):** thoại về thanh toán, bảo hiểm thay cho tiền và sinh mạng; "patient monitor" thay "ventilator" trong âm thanh và ánh sáng; người bệnh "resting peacefully"; thêm vào NEGATIVES "no violence, no harm, no threats to physical safety"; "anger" đổi "frustration".
Thoại ngắn thì khối có thoại dài hơn câu nói; thêm hành động sau thoại (hạ cằm, một hơi thở chậm) để khối không đứng yên.
Nếu bản nhẹ phải đổi thoại gốc thì ghi rõ chỗ đổi và hỏi người dùng; không tự đổi thoại ngầm.

## 5. Khi bị chặn: không sửa từng khối
Quy tắc "mỗi lần chỉ đổi một khối" dành cho **lỗi hình ảnh**. Với **lỗi kiểm duyệt**, mỗi lần chạy là một lần tốn:
1. Lần đầu bị chặn: áp dụng **cả bộ nhẹ ở mục 4** cùng lúc, đưa prompt đầy đủ.
2. Nếu qua: ghi Nhật ký, để nguyên. Chỉ khi người dùng muốn bản đậm hơn mới thêm lại từng thứ để tìm ngưỡng.
3. Nếu vẫn bị chặn: thử bản "trần" (bỏ thoại, bỏ hành động mạnh, bỏ hình ảnh người bệnh), rồi thêm dần từng thứ.
4. Luôn nhắc người dùng hỏi Dreamnia chi tiết cụ thể bị lọc (chữ, ảnh hay cả hai).
5. Chạy so sánh: một clip khác của cùng phim (có cùng nhân vật và ảnh) cho biết nguyên nhân nằm ở clip này hay ở ảnh tham chiếu chung.

## 6. Ghi kết quả
- Mỗi lần chạy: `add-log` (tập, clip, kết quả, lỗi, cách sửa, giả thuyết).
- Cập nhật mục "Kiểm duyệt nền tảng" trong Thông tin cố định (`set-fixed`, nhóm `Quy ước`): bảng đã bị chặn và đã qua.
- Khi một giả thuyết được xác nhận hoặc bị bác, sửa mục 1 và 2 của file này, và `nhat-ky-thu-nghiem.md`.

## 7. Bản quyền và chữ trên giấy tờ (đang thử)
**Sự cố thật (T1C03 phim Reverse):** Dreamnia báo lỗi kiểm tra **bản quyền**, không phải nội dung nhạy cảm. Theo lời Dreamnia: chữ in trên giấy báo nợ và giấy chứng nhận kết hôn trong **ảnh tham chiếu** bị coi là có thể liên quan thương hiệu hoặc tài sản bản quyền của bên thứ ba; một số chi tiết thiết kế trên vật tham chiếu bị lọc nhầm. Mình không kiểm chứng được lời giải thích này.
**Cách làm khi clip có giấy tờ (clip sau khi áp quy tắc này đã chạy qua):**
- Dòng REFERENCES của giấy tờ ghi: "taken from the image for its overall shape, size and color only; no printed text on it is ever shown or readable", và tả giấy bằng hình dạng (ví dụ "a plain red band across the top", "a plain thin border").
- HARD RULES và FINAL CHECK thêm: không chữ đọc được trên mọi giấy, tờ, chứng nhận trong mọi shot; bề mặt chỉ có vùng nhạt, đường mảnh mờ và dải màu.
- NEGATIVES thêm câu "No readable text anywhere, including on every paper, sheet and certificate: they keep their overall shape and show only plain pale areas, thin faint lines and a plain colored band."
**Chưa biết:** ảnh hay prompt quyết định kết quả (clip qua khi prompt đổi, ảnh tham chiếu giữ nguyên).
**Nếu vẫn bị chặn:** bỏ ảnh giấy tờ khỏi danh sách đính kèm và mô tả bằng chữ, hoặc tạo lại ảnh giấy tờ **không có chữ đọc được** (chỉ viền, đường mờ, dải màu; xem `anh.md` mục 5b).
**Ver 14:** người dùng chốt vẽ chữ đúng nguyên văn kịch bản (khối ON-SCREEN TEXT, bảng Chữ trên hình). Cách làm ở trên chỉ dùng cho clip bị chặn vì bản quyền hoặc chữ.
