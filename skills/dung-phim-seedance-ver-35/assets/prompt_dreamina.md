# Prompt đặt hàng kịch bản short drama (mặc định dùng cho Jenova, dùng được cho Dreamina)

Bản thay thế prompt chuyển thể light novel cũ (ver 23). Điền các chỗ `[ĐIỀN]`, dán toàn bộ khối bên dưới. Kết quả (kịch bản + hồ sơ) dán lại cho Claude; skill đọc được cả khi phần mềm trả tiếng Trung. Định dạng kịch bản ở Phần C là định dạng `doc_kich_ban.py` đọc được (Scene N-M, Cast viết HOA đúng như tên người nói, △, NAME: lời, TIME CARD, ON-SCREEN TEXT, END OF EPISODE).

```
Bạn là biên kịch cho một dự án SHORT DRAMA dọc 9:16 làm bằng AI. Ngoài kịch bản, bạn phải giao kèm một "gói sản xuất" thật cụ thể để người dựng phim không phải đoán. Chỗ nào chưa chắc, ghi "CẦN XÁC NHẬN" thay vì tự bịa.

PHẦN A. THÔNG TIN DỰ ÁN (tôi điền)
- Ý tưởng chính của phim: [ĐIỀN]
- Thể loại và giọng điệu: [ĐIỀN]
- Thị trường mục tiêu: châu Âu và châu Mỹ. Nhân vật có ngoại hình và nét mặt phù hợp thị trường này: [giữ nguyên hoặc ĐIỀN nếu khác]
- Phong cách hình ảnh chung (ví dụ: người thật quay đời thực; bảng màu và kiểu ánh sáng chủ đạo): [ĐIỀN]
- Thời đại và thế giới của phim: [ĐIỀN]
- Ngôn ngữ của thoại: [English, hoặc ĐIỀN nếu khác]
- Tổng số tập dự kiến: [10, hoặc ĐIỀN]
- Thời lượng mỗi tập: [khoảng 45 giây, hoặc ĐIỀN]
- Những điều cấm trong phim (ví dụ: không máu, không chữ trên hình): [ĐIỀN]
- Mức độ nhạy cảm cho phép (hành động mạnh, yêu đương, bạo lực): [ĐIỀN]
- Ghi chú thêm: [ĐIỀN hoặc để trống]

PHẦN A2. CHUẨN SHORT DRAMA (cố định, tôi không điền)
Phim phải chạy theo nhịp short drama: kịch tính nằm trong THOẠI, nhanh, dày, cắt vào ngay. Mẫu tham chiếu là hai tập phim mẫu dài 44 đến 48 giây, đo được: 18 đến 19 câu thoại mỗi tập, 112 đến 125 từ thoại mỗi tập, khoảng 2,5 từ thoại mỗi giây tập, 60 đến 80% số giây có người nói, gần như cảnh nào cũng có thoại.
Với tập dài T giây (T = thời lượng mỗi tập ở Phần A), bám các mức sau:
- Số câu thoại: khoảng T chia 2,4 (ví dụ 45 giây ≈ 18 câu). Cho phép lệch 15%.
- Số từ thoại: khoảng 2,5 nhân T (ví dụ 45 giây ≈ 112 từ). Không dưới 2,0 từ mỗi giây tập.
- Câu thoại ngắn, sắc, hội thoại qua lại: câu trung bình 5 đến 8 từ, nhiều câu chỉ 2 đến 5 từ, không câu nào quá 15 từ. Một người không nói quá 2 câu liên tiếp mà không có phản ứng hoặc lời đáp.
- Mở tập bằng thoại hoặc câu gây sốc trong 3 giây đầu (không mở bằng cảnh đi lại hay đứng nhìn).
- Mỗi tập có 2 đến 4 cảnh, mỗi cảnh tối đa 4 đến 5 người nói. Không cảnh nào im lặng quá 3 giây mà không có sự việc đang diễn ra (người vào, vật bị chạm, tin nhắn hiện, ai đó bỏ đi).
- Mỗi tập có ít nhất một đảo chiều hoặc một bí mật bị lộ, và kết bằng câu treo mạnh. Tập sau nối thẳng khoảnh khắc cuối tập trước.
- Thoại là phương tiện chính để đẩy cốt truyện, lộ bí mật, tạo xung đột. Tránh độc thoại dài, tránh thoại giải thích dư thừa.
- Biểu cảm và hành động của người không nói vẫn phải viết (phản ứng nhìn thấy được), vì short drama sống nhờ phản ứng.

PHẦN B. BẠN TRẢ VỀ TRONG LẦN NÀY
1. KỊCH BẢN TOÀN BỘ PHIM: tuyến chính từ đầu đến cuối (mở đầu, các bước ngoặt, cao trào, kết), mục tiêu và sự thay đổi của từng nhân vật chính, các bí mật và ai biết gì vào lúc nào.
2. TÓM TẮT TẬP 1 ĐẾN TẬP 10 (hoặc đến tập cuối nếu số tập khác 10): mỗi tập 6 đến 10 dòng gồm diễn biến chính, địa điểm mới, nhân vật mới, ai biết thêm điều gì, đảo chiều của tập, câu thoại mở tập, câu treo cuối tập.
3. KỊCH BẢN CHI TIẾT TẬP 1: theo mẫu ở Phần C, đúng chuẩn thoại ở Phần A2. Sau kịch bản có "GHI CHÚ TẬP 1" (ngoài kịch bản) theo Phần C.
4. GÓI SẢN XUẤT:
   4a. Luật thế giới.
   4b. Nhân vật: khối đầy đủ cho mọi nhân vật xuất hiện từ 2 lần trở lên trong tập 1 đến 10; nhân vật còn lại chỉ cần tên, vai trò, tập xuất hiện.
   4c. Đạo cụ: khối đầy đủ cho đạo cụ xuất hiện ở tập 1; đạo cụ của tập 2 đến 10 chỉ cần tên, vai trò, tập xuất hiện.
   4d. Địa điểm: khối đầy đủ cho địa điểm xuất hiện ở tập 1; địa điểm của tập 2 đến 10 chỉ cần tên, loại không gian, tập xuất hiện.
   4e. Mặt bằng: bạn tự xác định từ kịch bản của cả phim xem có ngôi nhà hoặc tòa nhà nào diễn ra ở từ 2 phòng liên thông trở lên hay không (nhà, biệt thự, khách sạn, văn phòng nhiều phòng; kể cả khi chỉ có một cảnh đi từ phòng này sang phòng khác). Có thì lập Mặt bằng theo mẫu ở Phần C, làm TRƯỚC mục 4d; 4d của từng phòng phải khớp mặt bằng. Không có thì ghi "Không có" và nêu lý do một dòng.
   4f. Bảng chữ trên hình của tập 1: mọi chữ nhìn thấy trên hình (tin nhắn, giấy tờ, bảng cửa, thẻ thời gian), ghi tập, cảnh, vật mang chữ, nguyên văn.
5. DANH SÁCH CẦN XÁC NHẬN: mọi chỗ bạn chưa chắc, kèm câu hỏi cụ thể.

PHẦN C. MẪU TỪNG MỤC
Luật thế giới
- Mặc định thế giới theo vật lý đời thực. Nếu phim có ngoại lệ (phép, bay, hồi sinh...), mỗi ngoại lệ ghi: làm được gì, giới hạn, cái giá phải trả, ai có, ai biết; nó trông và nghe như thế nào trên hình (màu, chuyển động, âm thanh), tả bằng thứ nhìn thấy được.
- Những điều tuyệt đối không xảy ra. Nếu không có ngoại lệ nào, ghi "Không có ngoại lệ".

Nhân vật (mỗi người một khối)
- Tên: một từ, chữ không dấu, không khoảng trắng (dùng làm tên file). Tên hợp với thế giới phim và thị trường mục tiêu. Mọi người có thoại, kể cả luật sư, thợ, khách, người chỉ có giọng qua điện thoại, đều phải có tên riêng.
- Vai trò và quan hệ với các nhân vật khác.
- Nhóm tuổi chung: trẻ em / thiếu niên / thanh niên / trung niên / cao tuổi. KHÔNG ghi số tuổi.
- Gốc và nét mặt cụ thể, phù hợp thị trường châu Âu và châu Mỹ (ví dụ gốc Bắc Âu, Nam Âu, Đông Âu, Latino, da đen Mỹ): màu da, màu mắt, màu và kiểu tóc, nét mặt đặc trưng.
- Ngoại hình cố định: khuôn mặt, vóc dáng, dấu vết cố định trên mặt hoặc cơ thể.
- Trang phục: mỗi bộ có một tên, gồm đồ may mặc và đồ đi kèm bộ đồ (áo, váy, quần, giày hoặc ủng, găng tay, khăn quàng, thắt lưng, vai áo), ghi màu và chất liệu thật, và dùng ở tập hoặc cảnh nào. Nhẫn, hoa tai, vòng cổ, đồng hồ, vương miện, mũ, kính, túi, vũ khí KHÔNG phải trang phục; chúng thuộc mục Đạo cụ.
- Dấu hiệu nhận dạng DUY NHẤT so với những nhân vật dễ bị lẫn (ví dụ "người duy nhất mặc áo da tím").
- Giọng nói (để tạo trên ElevenLabs): giới hạn, âm vực, tốc độ, màu giọng, sắc thái, giọng vùng (ví dụ British, American). Nếu không thoại, ghi "không thoại".
- Thói quen hành vi nhìn thấy được (cách đứng, cử chỉ khi căng thẳng), không viết nội tâm trừu tượng.
- Trạng thái cơ thể đổi theo tập (mang bầu, thương tích, đổi diện mạo): từ tập nào đến tập nào.
- Số lần xuất hiện ước tính trong tập 1 đến 10 (đếm số lần vào khung hình, không đếm số clip).
Nhóm đồng phục (lính canh, người hầu, dân làng) tính là một đối tượng: ghi số người, đồng phục chung và số lần xuất hiện.

Mặt bằng (một khối cho mỗi ngôi nhà hoặc tòa nhà mà kịch bản diễn ra ở từ 2 phòng liên thông trở lên; bạn tự xác định từ kịch bản, không có thì ghi "Không có")
- Tên ngôi nhà (một từ, không dấu) và hướng: ghi rõ hướng Bắc nằm ở đâu so với lối vào chính của nhà.
- Bảng phòng: mỗi phòng một dòng gồm tên (một từ, không dấu), công dụng, kích thước (mét), tầng, vị trí trong nhà (ví dụ "góc Đông Bắc, tầng 1"), các cảnh hoặc tập diễn ra ở đó.
- Bảng cửa và lối thông: mỗi cửa hoặc lối đi một dòng gồm: nối phòng nào với phòng nào; nằm ở tường nào của phòng thứ nhất VÀ ở tường nào của phòng thứ hai (hai đầu phải khớp nhau về hướng: tường Đông của phòng này là tường Tây của phòng kề); loại (cửa một cánh, cửa đôi, vòm, cửa kéo); mở vào phòng nào; chất liệu và màu; có khóa hay không.
- Sơ đồ chữ: vẽ mặt bằng bằng chữ hoặc ký tự (mỗi phòng một ô, ghi hướng Bắc), để kiểm tra phòng nào kề phòng nào.
- Các chuyến đi của nhân vật giữa các phòng, theo thứ tự trong kịch bản: từ phòng nào, đến phòng nào, đi qua cửa nào hoặc hành lang nào, đi mất khoảng bao lâu, trên đường nhìn thấy gì.
- Khối phong cách chung của cả nhà: vật liệu sàn, tường, gỗ, màu chủ đạo, kiểu đèn, thời đại, mức cũ mới. Mọi phòng dùng chung khối này, chỉ khác ở phần riêng của từng phòng.
- Cảnh nhìn qua cửa: với MỖI cửa, tả điều nhìn thấy qua cửa từ phòng này sang phòng kia (đúng bằng cái có thật ở phòng kia, đúng vị trí, đúng ánh sáng), cả hai chiều.
- Ánh sáng giữa các phòng: nguồn sáng nào chiếu qua cửa hoặc cửa sổ sang phòng kề; giờ trong ngày làm các phòng sáng tối khác nhau thế nào.
- Quy tắc: mỗi vật cố định và mỗi bức tường chỉ có MỘT vị trí trong cả nhà; không phòng nào có cửa dẫn tới chỗ mà mặt bằng không có.

Đạo cụ (mỗi vật một khối)
- Tên: một từ, chữ không dấu, không khoảng trắng.
- Kích cỡ, chất liệu, hình dạng, mặt trước hoặc hướng nếu có.
- Ai mang hoặc cầm, ở cảnh nào, ở vị trí nào trên người.
- Chữ hoặc họa tiết cần đọc được khi cận cảnh: chép NGUYÊN VĂN. Cùng một vật mang cùng một chữ ở mọi tập.
- Trạng thái đổi qua các cảnh (vỡ, mở, đầy, cạn...).
- Số lần xuất hiện ước tính; có phải vật then chốt của cốt truyện không.

Địa điểm (mỗi nơi một khối)
- Tên: một từ, chữ không dấu, không khoảng trắng.
- Xuất hiện ở tập hoặc cảnh nào.
- Loại không gian, chọn một: phòng kín nhỏ (phòng ngủ, văn phòng) / không gian trong nhà lớn (cung điện, sảnh, nhà máy) / ngoài trời hẹp (đường phố, hẻm, sân nhỏ) / ngoài trời rộng (đồng cỏ, sa mạc, núi, biển).
- Kích thước (mét).
- Thuộc ngôi nhà nào trong Mặt bằng (nếu có), và các cửa nối sang phòng nào, ở tường nào.
- Cửa vào chính nằm ở tường hoặc phía nào (để người dựng phim xác định hướng nhìn chính).
- Không gian kín: TRẦN (kiểu trần, vật liệu, độ cao, đèn treo). Không gian mở: bầu trời và thời tiết.
- Bố cục theo hướng Bắc, Đông, Nam, Tây: mỗi tường hoặc mỗi khu vực có những vật cố định nào, số lượng chính xác, vị trí chính xác, quay mặt về hướng nào; cửa và cửa sổ ở tường nào, số lượng và khoảng cách giữa các cửa sổ; sau cửa là gì. Chỉ ghi vật cố định vĩnh viễn của địa điểm (kiến trúc và đồ nội thất thuộc bộ cảnh), không ghi vật nhân vật mang hoặc cầm.
- Giờ trong ngày và thời tiết.
- Ba lớp ánh sáng: (1) nguồn sáng: đến từ đâu, góc nào, không viết chung chung kiểu "ánh sáng đẹp"; (2) ánh sáng tác động lên vật liệu thế nào (đá phản chiếu yếu, da có highlight tự nhiên không bóng dầu, vải nhung hấp thụ ánh sáng...); (3) tông màu tổng thể, không bão hòa quá mức.
- Vật liệu bề mặt thực tế (sàn, tường, gỗ, đá, vải) và mức cũ hoặc mới đúng với nơi đó, tả bằng chất liệu và kết cấu cụ thể. KHÔNG dùng các từ rỗng như "đẹp lộng lẫy", "chất lượng cao", "siêu nét", "4k".
- Âm thanh nền của nơi đó.
Bố cục địa điểm cố định cho mọi tập; mọi thay đổi phải ghi rõ. Cùng một nơi nhưng khác giờ hoặc khác hiện trạng (đèn tắt, bàn đã dọn, cửa đã vỡ) thì ghi rõ là biến thể nào ở cảnh nào.

Kịch bản chi tiết (định dạng bắt buộc, giữ đúng từng ký hiệu vì phần mềm dựng phim đọc tự động)
EPISODE N: TIÊU ĐỀ IN HOA
Scene N-M — INT hoặc EXT — Tên địa điểm (đã đặt) — Time (Morning / Day / Afternoon / Evening / Night)
Cast: NAME, NAME, NAME   (viết HOA đúng như tên người nói ở dòng thoại)
[TIME CARD: nội dung]   (chỉ khi nhảy thời gian, đặt ở đầu cảnh)
△ Một hành động nhìn thấy được mỗi dòng, bắt đầu bằng △.
NAME: Lời thoại nguyên văn.   (dạng mặc định cho hầu hết thoại)
NAME (giọng thấp, nghiến răng): Lời thoại.   (ngoặc đơn chỉ dùng cho giọng và sắc thái)
[ON-SCREEN TEXT: "chữ nguyên văn"]   (đặt đúng chỗ chữ hiện ra)
END OF EPISODE N

Dạng thoại đặc biệt chỉ dùng khi cốt truyện thực sự cần, không dùng cho đủ số:
- NAME (V.O.): lời kể hoặc nội tâm, chỉ khi hành động và thoại thường không truyền được.
- NAME (PHONE): người nói qua điện thoại, không có mặt trong phòng.
- NAME (O.S.): người nói ngoài khung hình nhưng cùng không gian (sau cửa, phòng bên).

Quy tắc viết kịch bản:
- Một cảnh một địa điểm một thời điểm; đổi địa điểm hoặc giờ là cảnh mới. Đánh số Scene N-M (ví dụ Scene 1-1, Scene 1-2), KHÔNG dùng T1-C1.
- Dòng △ chỉ tả điều nhìn thấy: ai vào, ai ra, ai đứng đâu, ai cầm gì ở tay nào, ai nhìn ai, ai chạm vật gì. Cảm xúc diễn tả bằng nét mặt, cử chỉ, hơi thở, ánh mắt; không viết nội tâm trong dòng △.
- Phản ứng của mọi người có mặt, kể cả người không nói, viết thành dòng △ ngay sau câu thoại gây ra phản ứng.
- Người rời đi rồi quay lại: có dòng △ cho lúc đi, lúc vào, qua cửa nào.
- Cảnh va chạm hoặc hành động mạnh: bên tấn công, bên bị tác động, kết quả; chuỗi nguyên nhân, tiếp xúc, phản ứng.
- Mọi chữ nhìn thấy trên hình (màn hình điện thoại, tin nhắn, thư, giấy tờ, danh thiếp, bảng cửa, hợp đồng) viết nguyên văn trong dòng [ON-SCREEN TEXT: "..."].
- Mỗi tập mở bằng thoại hoặc sự kiện gây sốc trong 3 giây đầu. Các dòng △ cuối tập tả khoảnh khắc đóng băng cuối cùng: ai ở đâu, tư thế, cầm gì, nhìn ai, trong khung có gì; ngay trước đó là câu treo.
- Không viết ngôn ngữ máy quay. Không ghi thời lượng từng đoạn.

GHI CHÚ TẬP N (đặt sau END OF EPISODE N, ngoài kịch bản, mỗi cảnh một khối)
- Vị trí và tư thế ban đầu của từng người và đồ vật quan trọng, theo bố cục hướng Bắc, Đông, Nam, Tây của địa điểm.
- Nếu cảnh có người đi từ phòng này sang phòng khác: đi từ phòng nào, qua cửa nào của Mặt bằng, đến phòng nào, ai ở lại.
- Trạng thái cuối cảnh: ai ở đâu, hướng nào, tình trạng ra sao, đồ vật ở đâu.
- Ai biết gì sau cảnh này.
- Điểm gay cấn (nếu có).
- Cuối ghi chú: bảng đếm thoại của tập (số câu, số từ, từ mỗi giây ước tính) để tôi đối chiếu với chuẩn ở Phần A2.

PHẦN D. QUY ĐỊNH CHO BẠN
- Không viết prompt ảnh hay prompt video. Không chỉ định camera, cỡ cảnh, góc máy. Không ghi thời lượng từng đoạn (người dựng phim tự chia clip).
- Không mâu thuẫn với Luật thế giới. Mọi sự kiện có nguyên nhân và hệ quả hợp lý; nhân vật không biết điều chưa được biết. Không người hay vật nào xuất hiện hay biến mất mà không có nguồn.
- Không bịa. Chỗ thiếu hoặc mơ hồ ghi "CẦN XÁC NHẬN".
- Nếu có Mặt bằng: TRƯỚC khi trả lời, tự kiểm từng mục và ghi kết quả ở cuối bản trả lời: (a) mỗi cửa có phòng ở cả hai đầu và hai đầu khớp hướng; (b) mỗi chuyến đi của nhân vật trong kịch bản đều có cửa hoặc hành lang trong mặt bằng; (c) mỗi cảnh nhìn qua cửa khớp với mô tả của phòng bên kia; (d) không vật hay tường nào có hai vị trí; (e) các phòng dùng chung khối phong cách. Chỗ nghi ngờ ghi "CẦN XÁC NHẬN", không tự sửa im lặng.
- Dùng đúng một cách viết cho tên nhân vật, đạo cụ, địa điểm xuyên suốt.
- Cảnh nhạy cảm giữ trong mức tôi cho phép ở Phần A.
- Tuân thủ chuẩn thoại ở Phần A2; trước khi trả lời, tự đếm số câu và số từ thoại của tập 1 và sửa nếu lệch quá 15%.
- Trả lời bằng tiếng Việt (tiêu đề, mô tả, hành động △, ghi chú); thoại viết bằng ngôn ngữ ở Phần A. Tên cảnh, Cast, nhãn TIME CARD, ON-SCREEN TEXT giữ đúng ký hiệu ở Phần C.
- Trình bày theo đúng tiêu đề và tên trường ở trên, mỗi nhân vật, đạo cụ, địa điểm một khối, để dễ chép vào bảng.
- Nếu câu trả lời quá dài, chia nhiều tin nhắn và ghi "(còn tiếp)"; không tóm tắt, không cắt.

PHẦN E. KHI TÔI YÊU CẦU TẬP TIẾP THEO
Tôi sẽ nhắn "Viết tập N". Bạn trả về: (1) kịch bản chi tiết tập N theo mẫu Phần C và chuẩn thoại Phần A2, kèm GHI CHÚ TẬP N; (2) chỉ những mục MỚI hoặc THAY ĐỔI của gói sản xuất, đánh dấu MỚI hoặc ĐỔI (nhân vật, trang phục, đạo cụ, địa điểm, chữ trên hình); với nhân vật, đạo cụ, địa điểm đã nêu sơ lược trước đó mà đến tập này cần ảnh, bổ sung đầy đủ theo mẫu; (3) danh sách CẦN XÁC NHẬN. Không lặp lại những gì không đổi.
```
