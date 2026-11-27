# Kiểm tra kịch bản và cột "Phản biện"

Skill **kiểm tra** kịch bản, không viết lại. Chỗ nào mơ hồ thì hỏi người dùng, không tự bịa, không tự sửa thoại hay tình tiết. Kịch bản đến từ AI kịch bản kèm gói sản xuất, nên lỗi thường là: thiếu trường, mâu thuẫn giữa kịch bản và luật thế giới, nhân vật biết điều chưa được biết, đồ vật đổi chỗ không có lý do.

## Mục lục
1. Khi nào kiểm tra
2. Kiểm gói sản xuất (đủ trường chưa)
3. Kiểm kịch bản (vật lý, logic, nhân quả, luật thế giới)
4. Cột "Phản biện" ở tab prompt video
5. Cách báo lỗi

## 1. Khi nào kiểm tra
- **Bước 1** (nhận đầu vào): kiểm gói sản xuất và kịch bản tập trước khi lập danh sách tài sản.
- **Bước viết prompt video:** với từng clip, viết cột "Phản biện" (mục 4) trước khi viết prompt. Nếu phản biện phát hiện vấn đề thì hỏi trước khi viết.

## 2. Kiểm gói sản xuất
Mỗi nhân vật cần: tên, vai trò, nhóm tuổi chung (không số tuổi), ngoại hình cố định **kèm gốc và nét mặt** (thị trường mặc định châu Âu và châu Mỹ; thiếu thì đề xuất một bộ nét cụ thể và nói rõ đó là đề xuất; gói ghi nét khác thì hỏi người dùng một lần), trang phục (chỉ đồ may mặc), dấu hiệu duy nhất, giọng nói (nếu thoại), số lần xuất hiện ước tính. Đạo cụ: tên, kích cỡ, chất liệu, chữ nguyên văn (nếu có), ai mang, số lần xuất hiện. Địa điểm: tên, loại không gian (một trong bốn loại), kích thước, trần hoặc bầu trời, bố cục theo hướng với số lượng đồ rõ ràng, cửa thông sang đâu, giờ và thời tiết, ba lớp ánh sáng, vật liệu bề mặt, âm thanh nền. Luật thế giới: ngoại lệ nào kèm giới hạn và cái giá, hoặc "Không có ngoại lệ".
Thiếu gì thì liệt kê, bảo người dùng hỏi lại AI kịch bản. Chỉ tự điền khi người dùng cho phép, và ghi rõ chỗ nào là mình đề xuất.

## 3. Kiểm kịch bản
**Vật lý (mặc định là thế giới thật)**
- Tầm với và tốc độ: người đi quãng đó trong thời gian đó được không; cú đấm, cú ném có tầm với đủ không.
- Trọng lực, khối lượng: người nhấc, ném, kéo thứ nặng quá khả năng; ngã từ độ cao.
- Không xuyên vật rắn; vật không tự dịch chuyển (đồ cầm trên tay phải được đặt xuống hoặc chuyền đi trước khi xuất hiện chỗ khác).
- Va chạm có hướng: ai ở phía nào khi bị đẩy, ngã về đâu.
**Logic**
- Ai biết gì ở thời điểm đó (nhân vật hành động theo điều chưa được biết là lỗi).
- Đồ vật ở đâu: vị trí nhất quán giữa các cảnh và các clip (chìa khóa trong túi cảnh trước thì cảnh sau phải lấy từ túi).
- Nhân vật có mặt ở đó hợp lý không, đến bằng cách nào; thời gian và địa điểm nối liền.
- Đối chiếu với trạng thái cuối của clip trước.
**Nhân quả**
- Chuỗi: nguyên nhân, tiếp xúc, phản ứng, với độ trễ hợp lý và kết quả khớp nguyên nhân. Không ai bị đánh nếu chưa có nắm đấm hay cánh tay chạm tới.
- Cú đánh mạnh có hậu quả nhìn thấy (loạng choạng, ngã); hậu quả có ở người có mặt.
**Luật thế giới**
- Hành động có nằm trong luật không (người bay chỉ hợp lệ nếu luật nói thế giới này có phép bay, với giới hạn và cái giá).
- Hành động ngoài vật lý thật và ngoài luật: **hỏi người dùng**, không tự cho là hợp lệ, không tự bịa luật.
- Phép thuật phải trông ra sao đúng như luật tả (màu, chuyển động, âm thanh).

## 4. Cột "Phản biện" ở tab prompt video
Mỗi clip một ô, các dòng ngắn sau (dòng "Kết tập" chỉ cho clip cuối tập):
```
Vật lý: {ok / vấn đề + cách xử lý}
Logic: {ok / vấn đề}
Nhân quả: {chuỗi: nguyên nhân > tiếp xúc > phản ứng}
Luật thế giới: {ok / vấn đề}
Cầu nối và tầm với: {nhân vật tới chỗ mới có cử chỉ báo hiệu (mở cửa đón vào, xoay người bước đi); đồ lấy ra từ vật chứa có thao tác mở trước, không có vật lộ to ngoài túi; tiếp xúc cơ thể trong tầm với khoảng 0,7 m, xa hơn thì có bước tiến lại có lý do}
Phản ứng: {mỗi hành động tác động > chủ thể bị tác động > phản ứng > shot dùng (theo phan-ung.md); không ai đứng yên như tượng; nhân vật thụ động đã khóa}
Khung hình: {mỗi shot: người, đồ cầm, đồ vật, cảnh trí, nguồn sáng trong khung đều có trong In frame; thấy được cả hành động lẫn hệ quả; đồ cầm được nhắc lại ở mọi shot}
Nối clip: {End state clip trước và START STATE cùng một chuỗi (kiem_noi_clip.py khớp); clip có clip sau kết bằng đuôi tham chiếu 1 giây (wide, không sự kiện truyện, bị cắt ở hậu kỳ); shot 1 clip sau khác khung cuối cả trạm lẫn cỡ cảnh, không shot 0; clip đã chạy thì START STATE lấy từ khung cuối thật}
Nhịp: {số shot, shot dài nhất, thoại tối đa khoảng 12 từ mỗi lượt, có khối quick, thay đổi mới khoảng mỗi 3 giây (nhip.md)}
Kết tập: {kiểu A hoặc B và lý do theo ĐIỂM NỐI; bậc leo thang, hành động không đảo ngược, cận mặt đỉnh cảm xúc (kiểu B: cận mặt ngay trước shot rộng cuối), thay đổi ở 1 đến 1,5 giây cuối, cắt cứng (ket-tap.md)}
Kiểm duyệt: {Thấp / Trung bình / Cao + lý do (kiem-duyet.md mục 3)}
```
Mỗi clip nguy cơ **Cao** về kiểm duyệt thì viết bản nhẹ làm mặc định (`kiem-duyet.md` mục 4).
Ví dụ: "Vật lý: Dante bẻ cổ tay Luca, Luca quỵ một gối, hợp lý. Logic: Luca bị buông cổ tay ở 0,3 s, nối với clip trước. Nhân quả: bẻ cổ tay > đầu gối khuỵu > chống tay xuống sàn. Phản ứng: Luca nghiến răng, ngón tay còn lại siết; Elena ở rìa khung lùi nửa bước. Luật thế giới: không có ngoại lệ."
Có vấn đề chưa giải quyết: ghi vào cột "Cảnh báo" và đặt "Mức rủi ro" cao.

## 5. Cách báo lỗi
- Trong chat: liệt kê "CẦN XÁC NHẬN" thành danh sách có đánh số, mỗi mục ghi cảnh, vấn đề và câu hỏi cụ thể (hoặc cách sửa đề xuất, để người dùng chọn).
- Không sửa kịch bản ngầm. Nếu người dùng đồng ý một cách sửa, ghi vào Nhật ký ("Kịch bản T1-C3 đổi: ...").
- Lỗi do gói sản xuất thiếu thì nói thẳng: "Gói sản xuất thiếu trường X của nhân vật Y".
