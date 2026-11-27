# Kiểm duyệt nền tảng và ràng buộc sản xuất AI (cho biên kịch)

## Mục lục
1. Mười một dữ kiện thực tế đã có
2. Hai mức nhạy cảm: NHE và VUA
3. Cách script bắt: từ cấm theo cụm, ngoại lệ, danh sách
4. Chữ trên hình
5. Ràng buộc sản xuất AI (cứng và khuyến nghị)
6. Khi clip bị chặn

## 1. Dữ kiện thực tế đã có (nhãn `[TỪ THỰC TẾ NỀN TẢNG]`)
Chỉ những điều dưới đây có nhãn này. Mọi thứ khác là `[SUY LUẬN]` cho đến khi người dùng chạy thử.
**Đã bị chặn:** (1) thoại đe dọa mạng sống hoặc cái chết ("rút ống thở", "đền mạng"); (2) nhắc thiết bị duy trì sự sống như máy thở, ống thở; (3) hành động tác động lên người (tát, giẫm lên tay, chọc trán, giấy ném trúng mặt); (4) chữ in đọc được trên giấy tờ (rủi ro bản quyền).
**Đã qua:** (5) thoại ngắn lạnh về thanh toán, bảo hiểm ("payment settlement", "coverage", "payout", "estate"); (6) thiết bị phòng bệnh gọi là "patient monitor"; (7) người bệnh nằm yên; (8) giấy rơi xuống sàn thay vì ném trúng người; (9) giấy tờ chỉ có hình dạng, không chữ; (10) một hạn chót mềm kiểu "tonight"; (11) **giữ cằm** bằng tay găng (clip T1C09 của Reverse đã dựng thành video).
Ghi chú: bản T1C02 đã qua kiểm duyệt dùng "overdue bill sheets", "MeNora resting peacefully", "no violence, no harm, no threats to physical safety" trong NEGATIVES, "frustration" thay cho "anger".

## 2. Hai mức nhạy cảm
**NHE (mặc định):** đe dọa bằng tiền, tài sản, bảo hiểm, quan hệ, danh tiếng; tác động lên **đồ vật và mặt sàn**, không lên người (kể cả chạm quần áo đang mặc, giữ, kéo, nắm, đẩy); không vũ khí; không máu (tổn thương tối đa là vệt xước ửng đỏ ẩm ướt nếu dự án cho phép); người bệnh chỉ nằm yên; thiết bị y tế chỉ gọi là patient monitor.
**VUA:** như NHE nhưng cho phép **đúng các cách chạm đã có tiền lệ qua nền tảng**, liệt kê trong `cho_phep_cham` của META (ví dụ "giữ cằm"; "ngón cái trên gò má"). Mỗi chỗ chạm: (a) gắn nhãn `[RỦI RO KIỂM DUYỆT]` khi bàn giao; (b) có sẵn **bản thay thế không chạm** để người dùng đổi nếu clip bị chặn; (c) chạm trong tầm với (khoảng cách ≤ 0,7 m). Không tự thêm kiểu chạm mới (tát, xô, ghì, ôm siết): hỏi người dùng, nói rõ chưa có tiền lệ. Script báo W07 cho chỗ chạm được phép (để người đọc không bỏ sót), E07 cho chỗ chạm không được phép.

## 3. Cách script bắt
- **Theo cụm có ranh giới từ**, không khớp chuỗi con ("đá" không bắt "sàn đá cẩm thạch").
- **Chạm người:** động từ (tát, đấm, đá, đạp, xô, đẩy, giằng, giật, kéo, nắm, giữ, siết, bóp, ôm, chạm, vuốt, ném, chọc, ghì, quẹt, gạt, kẹp, dí...) đi liền với bộ phận cơ thể hoặc đại từ người (tay, cằm, má, vai, người, cô, anh, bà, ông, hắn...). Loại trừ: tự chạm ("nắm chặt bàn tay mình"), vật ("chạm vào mặt bàn", "sàn đá"). Chỉ chạy trên **dòng hành động**, không chạy trên lời thoại.
- **Máy quay và hậu kỳ** (E06): close-up, wide shot, pan, tilt, zoom, dolly, fade, flash cut, camera, lens; cận cảnh, toàn cảnh, lia máy, máy quay, ống kính, góc máy, góc rộng, chuyển cảnh.
- **Thoại đe dọa (E09):** kill, die, dead, murder, suffocate, strangle, choke, pull the plug, ventilator, life support, shoot, stab; giết, chết, đền mạng, tử vong, máy thở, ống thở, bóp cổ, thủ tiêu, diệt khẩu, rút ống. Thiết bị y tế trong hành động: máy thở, ống thở, truyền dịch (E09) trừ khi `thiet_bi_y_te: cho phep`.
- **Ngoại lệ** nằm trong META của tập (`cho_phep_cham`, `chu_ngoai_le`, `thiet_bi_y_te`), do **người dùng** quyết, AI không tự thêm.
- Script có thể báo thừa hoặc bỏ sót; nó không thay cho đọc.

## 4. Chữ trên hình
Mặc định 0 chữ. "Chữ" gồm: nhãn có chữ, dây đeo thẻ in chữ, số tiền ghi trên giấy, chữ ký đọc được, tên thương hiệu có thật, biển hiệu. Nhận diện bằng **hình dạng, màu, ký hiệu hình** (con dấu hình kéo gãy cán, hoa văn bìa, màu viền). Số tiền và danh tính nói qua thoại. Đạo cụ được phép có chữ (ngoại lệ do người dùng chốt) ghi trong `chu_ngoai_le` và vẫn **không yêu cầu video đọc rõ** chữ nhỏ. Đồng hồ: tả bằng vị trí kim, không tả số.

## 5. Ràng buộc sản xuất AI
Nguồn: mô tả dây chuyền của người dùng (ảnh tham chiếu bằng AI hình ảnh, giọng ElevenLabs, video Seedance trên Dreamnia 9:16, clip 4 đến 15 giây, tối đa 5 shot mỗi clip, Sổ chuẩn là tối cao) và nhật ký thử nghiệm Reverse.
| Ràng buộc | Loại | Nhãn | Script |
|---|---|---|---|
| Không chữ đọc được trên hình | cứng | đã chạy được | E08 |
| Không chạm người ngoài tiền lệ | cứng | thực tế nền tảng | E07 |
| Thoại ≤ 12 từ (EN) hoặc ≤ 14 âm tiết (VI) | cứng | quy tắc của dự án | E04 |
| Không từ máy quay và hậu kỳ | cứng | quy tắc của dự án | E06 |
| Một tay một vật; muốn cầm vật mới phải buông vật cũ | cứng | suy luận, nhật ký dựng (tay cầm hai vật dễ sai) | E10 |
| Liền mạch: cùng địa điểm, cùng giờ, khối khởi tạo = khối thoát | cứng | đã chạy được (START STATE từ khung cuối thật) | E13, B03 |
| Tối đa 2 nhân vật cử động chủ động mỗi beat; người thứ ba đứng tĩnh | khuyến nghị | `[SUY LUẬN]` (nhật ký: cảnh nhiều người dễ lẫn nhân vật) | W (kiểm bằng đọc) |
| Tối đa 2 cảnh và 2 địa điểm mỗi tập | khuyến nghị | `[SUY LUẬN]` | đọc |
| Tài sản mới mỗi khối (≤ 2 nhân vật có thoại, ≤ 2 địa điểm) | khuyến nghị | `[SUY LUẬN]` | đọc |
| Đổi trang phục: tối đa 2 bộ mỗi nhân vật chính mỗi khối; không đổi giữa hai tập LIEN_MACH; đạo cụ cá nhân không gộp vào trang phục | khuyến nghị | `[SUY LUẬN]` | E17 (lịch) |
| Dấu hiệu nhận dạng bằng vật cứng hình học hoặc vải tương phản; tránh sẹo mờ hoặc hoa văn li ti làm dấu duy nhất | khuyến nghị | `[SUY LUẬN]` (dự án thật vẫn dùng sẹo; nên có biện pháp bù: ảnh riêng và nhắc trong prompt) | đọc |
| Khung cuối thấy đủ người, vị trí, khoảng cách, đạo cụ then chốt | khuyến nghị | đã chạy được (clip sau cần khung cuối rộng) | đọc |
| Đạo cụ nhỏ gắn với vật chứa lớn hơn | khuyến nghị | `[SUY LUẬN]` | đọc |
Đừng dựa vào việc clip sau bắt đầu **giống hệt** khung cuối clip trước: Dreamnia không giữ đúng ảnh đầu; skill dựng dùng góc máy khác ở đầu clip và nối bằng hành động. Kịch bản chỉ cần ghi trạng thái (ai ở đâu, tay nào cầm gì), không ghi góc máy.

## 6. Khi clip bị chặn
Chuyển cho skill dựng (`kiem-duyet.md` của nó): làm theo khuôn bản nhẹ cả bộ. Phía kịch bản: ghi vào Sổ chuẩn những thay đổi nội dung bản nhẹ (đổi thoại, đổi hành động), cập nhật các tập sau, và thêm tiền lệ **đã qua** vào danh sách ở mục 1. Không viết kịch bản dựa vào cảnh bị chặn.
