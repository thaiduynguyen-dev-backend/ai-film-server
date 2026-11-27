# Nhân quả, tác nhân, gieo mầm, cú đảo ngược, thay đổi

## Mục lục
1. Bản ghi sự kiện
2. Bảy bài kiểm nhân quả
3. Cầu nối "vì vậy" và "nhưng"; sự kiện mồ côi và cụt; trùng hợp
4. Tác nhân và phản diện thông minh ("tại sao không...?")
5. Mười hai cách cứu nguy hợp lệ
6. Gieo mầm và thu hoạch
7. Dựng một cú đảo ngược
8. Phiếu thay đổi khi video khác kịch bản

## 1. Bản ghi sự kiện
Mỗi sự kiện chính của tập là một mục trong phần `[SU_KIEN]` của tệp tập: `id` (T2-E1), `tac_nhan`, `hanh_dong` (nhìn thấy được hoặc nghe được), `nhan` (mã sự kiện trực tiếp dẫn tới, hoặc ROOT), `qua` (hệ quả trực tiếp), `rescued_by` (SELF hoặc tên nhân vật). Điều kiện cho phép để tự hỏi (không bắt buộc ghi hết): tác nhân **biết** gì, **có năng lực** gì, **có cơ hội** nào (người khác ở đâu, làm gì), **có nguồn lực** nào (đạo cụ trong tay), **thời gian và không gian** có khớp không. Mỗi tập ít nhất 3 sự kiện nối nhau nhân quả; đồ thị toàn phim không có đỉnh mồ côi (không nhân) hoặc cụt (không quả) ở giữa khối. Sự kiện quan trọng ghi thêm vào `events` trong trạng thái (cho RBI và SRR).

## 2. Tám bài kiểm nhân quả (đọc hiểu; script hỗ trợ phần ghi ở cuối mỗi dòng)
1. **Động cơ.** Vì sao nhân vật chịu rủi ro này vào lúc này? Phải gắn với nhu cầu sinh tồn, người thân, danh dự hoặc tài sản. Vi phạm: nữ chính liều vì "tò mò" khi người thân đang nguy kịch. *Script: không.*
2. **Kiến thức.** Nhân vật biết điều này từ cảnh nào? Vi phạm: nói ra bí mật chưa ai kể cho cô. *Script: E15 qua `tu_khoa` và `biet`.*
3. **Năng lực.** Đủ thể lực, thẩm quyền, kỹ năng? Vi phạm: thợ may mồ côi tự ký sa thải quản gia. *Script: không.*
4. **Cơ hội.** Người khác trong cảnh đang làm gì; họ không được hóa tượng. Vi phạm: cạy sàn lấy vật chứng ngay trước mặt bảo an. *Script: một phần (khoảng cách, tay).*
5. **Thời gian và không gian.** Kịp đi từ A đến B giữa hai cảnh không? *Script: B03 (liền mạch phải cùng địa điểm và giờ), E12 (bước chân).*
6. **Nguồn lực.** Vật có trong tay không, từ đâu ra, có thao tác hợp lý không (mở túi trước khi lấy đồ). *Script: E10, W11.*
8. **Hiện diện.** Mọi người và vật xuất hiện trong khung phải **có nguồn**: có ở khung cuối thật của clip trước, hoặc có hành động đưa vào khung (vào qua cửa, nhặt lên, được mang tới), hoặc thuộc ảnh địa điểm đã duyệt. Nhân vật đã rời phòng (ghi ở Sổ chuẩn là NGOAI) muốn xuất hiện lại phải có cảnh vào (beat `vao:`), tốt nhất đi qua đúng cửa đã ra. Không dùng **giả định** về vị trí hay trạng thái chưa xác nhận làm điều kiện đầu cảnh: hỏi người dùng hoặc viết sao cho không phụ thuộc. *Script: E21, E22, E23.*
7. **Hệ quả bền vững.** Vết thương, mất đồ, vị trí ở tập trước còn đúng ở tập sau không. *Script: E13 (khối thoát và khởi tạo), Sổ chuẩn.*

Ví dụ sai thật (Reverse T2): Baker đã mở cửa đôi phía Nam ra ngoài ở T1C03; tập 2 đặt Baker đứng cạnh lò sưởi vì giả định vị trí chưa xác nhận, video dựng ra Baker đứng ngay sau hai nhân vật chính. Cách đúng: ghi `Hiện diện Baker: NGOAI` vào Sổ chuẩn từ T1C03; tập 2 hoặc không có Baker, hoặc có beat `vao: Baker (cửa đôi phía Nam)` rồi mới nói và hành động.

## 3. Cầu nối, mồ côi, cụt, trùng hợp
- Mỗi cảnh và mỗi tập kết bằng "VÌ VẬY" (hệ quả trực tiếp dẫn sang cảnh sau) hoặc "NHƯNG" (biến cố đảo hướng); không "và rồi". Ghi `cau_noi` trong thẻ `[CANH]`.
- Bài kiểm "bỏ cảnh này thì sao": nếu cắt mà cảnh sau vẫn đúng nguyên thì cảnh đó chết, bỏ hoặc gộp.
- Sự kiện **mồ côi**: thêm sự kiện nhân gieo trước, hoặc coi là điều kiện xuất phát được người dùng duyệt. Sự kiện **cụt**: cắt hoặc nối vào một mắt xích (đừng để vật được nhấn mạnh mà không bao giờ dùng).
- **Trùng hợp chỉ để đẩy nhân vật vào rắc rối, không để cứu.** Tối đa 1 lần mỗi khối `[SUY LUẬN]` (ghi `trung_hop` trong `events`; B12 bắt).

## 4. Tác nhân và phản diện thông minh
**Hồ sơ tác nhân** (mỗi nhân vật chính hoặc phản diện): mục tiêu ngắn hạn (khối này) và dài hạn; nguồn lực (tiền, thẩm quyền, người, thông tin); giới hạn; điều đang biết theo khối; kế hoạch hiện tại; quy tắc ra quyết định "nếu A thì B"; `never_do`. Hành động trái `never_do` hoặc trái lợi ích là OOC; nếu cốt truyện bắt buộc thì dùng quy tắc bồi hoàn: (1) nhân vật nhận thông tin giả từ nguồn họ tin; (2) bị đồng hồ ép quyết định nhanh; (3) trả giá ngay tập sau.
**Bảng nước cờ song song:** mỗi tập một dòng: nước đi của phản diện, nước đi của nhân vật chính, vì sao phản diện chưa thắng ngay. Phản diện luôn có phương án dự phòng; chỉ thất bại khi trúng điểm mù (xem mục 7).
**Danh mục "Tại sao không...?"** (khán giả sẽ hỏi): gọi cảnh sát, thuê luật sư, ghi âm, nhờ báo chí, nói thật cho nam chính, bỏ đi, bán vật quý, đưa vật cho phản diện, kiện... Với mỗi câu: ràng buộc trong thế giới chặn nó; cách chèn vào kịch bản bằng một hành động hoặc một lời thoại trong trần; **tập nào hết hạn** (lúc đó giải pháp trở nên khả dĩ). Lập danh mục này ở Bước 2, ít nhất 15 mục cho phim dài.
**Tám lý do phản diện không xử lý ngay nhân vật chính** (không bạo lực lên người): cần vật chứng còn nguyên; cần chữ ký hoặc sự có mặt hợp lệ; giữ trong tầm mắt dễ kiểm soát; quy chế công ty do nam chính bảo kê; hình ảnh trước truyền thông (IPO, PR); không chắc nhân vật chính có nửa mã hay không; trói bằng nợ hợp pháp; có cơ quan giám sát chú ý. Gắn mỗi lý do vào một hành động nhìn thấy được.
**Tám lý do phản diện bị bất ngờ** (không phải ngu ngốc): định kiến vị thế; ủy thác cho tay sai và tay sai che lỗi; tin đã tịch thu hết nhưng bỏ sót đồ nghề thường ngày; áp lực hạn chót; dấu ấn riêng phản phệ (con dấu, loại chỉ); tay sai tự bảo vệ khi bẫy vỡ; chênh lệch hiểu biết nghề; bẫy kép (đối thủ biến bẫy thành hiện trường).

## 5. Mười hai cách cứu nguy hợp lệ (đều phải gieo trước)
Dấu vết vật liệu; thẩm quyền chồng chéo; điều khoản phụ trong khế ước; vật cản môi trường; đồng minh có động cơ tư lợi; vật chứng đối trọng; sự cố kỹ thuật được chuẩn bị; ký hiệu nhận dạng độc bản; thời gian niêm phong; lỗi hình thức văn bản (khác màu mực, thiếu con dấu, **nhận biết bằng hình**); nhật ký tự động (thẻ từ, đèn); quy chuẩn an toàn công cộng (chuông báo cháy định kỳ). Cứu bằng người mới xuất hiện không gieo trước là deus ex machina: cấm.

## 6. Gieo mầm và thu hoạch
Sổ mầm trong trạng thái: `promises.P-xx`: `mo_ta`, `gieo` (tập), `thu` (tập), `nguon` (KE_HOACH hoặc DA_DUNG), `xac_nhan_trong_video` (CO, KHONG, CHUA_RO), `trang_thai` (HUY khi hủy có chủ ý, kèm cảnh hủy vật lý).
- Mọi vật dùng ở cao trào xuất hiện **trên hình** ít nhất 2 tập trước. Khoảng cách `[SUY LUẬN]`: mầm nhỏ 2 đến 5 tập; mầm khối 8 đến 15; mầm cả phim 30 đến 70. Script B07 và E16 chặn khoảng cách dưới 2.
- Gieo bằng **hành động chạm vật khoảng 1,5 giây** (lau, cất vào túi, rơi xuống bàn) để người xem tắt tiếng vẫn thấy; không chỉ nhắc bằng lời. Hai lần cho mầm quan trọng (lần 1 vô hại, lần 2 tương tác bị gián đoạn).
- Thiếu mầm khi đang viết: **không** để nhân vật "tự nhiên rút ra". Dời điểm dùng sang sau, đổi vật chứng, hoặc hồi tưởng ngắn (tối đa 5 giây) nếu có cảnh cũ công khai với góc khuất hợp lý.
- Mầm gieo trong tập **đã dựng** phải xác nhận có trong video (`xac_nhan_trong_video: CO`) trước khi tập sau dựa vào nó; `CHUA_RO` thì hỏi người dùng hoặc gieo lại ở tập mới.
- Hết khối: mọi mầm ngắn hạn đã thu hoặc có cảnh hủy.

## 7. Dựng một cú đảo ngược
Bảy thành phần (viết **ngược từ cuối**): kết quả đảo chiều; cơ chế kích hoạt (hành động của phản diện tự kích hoạt vật chứng); chuỗi vật chứng xác thực; thủ tục hoặc người chứng kiến buộc phản diện không xóa được; phản ứng cơ thể nhìn thấy được của người bị đảo (khựng, co đồng tử, buông đòn bẩy); hệ quả tức thì (đòn ép bị bẻ ngay trong 3 giây sau); cái giá. Chuẩn bị tối thiểu 2 tập.
**Chuỗi vật chứng bốn mắt xích**, tất cả bằng hành động: (1) phát hiện (lục, nhặt, thấy); (2) bảo quản (cất túi, bọc khăn; ghi Prop Lock); (3) xác thực bằng đối chiếu hình học hoặc màu (khớp mép răng cưa, so màu sợi, ký hiệu con dấu); (4) trình diện trên mặt phẳng chung trước người thứ ba.
**Cái giá** (mỗi chiến thắng một loại): mất đòn bẩy một lần dùng; lộ một phần thân phận; hy sinh địa bàn; rạn nứt đồng minh; thắt chặt thời gian (phản diện chuyển sang thanh trừng cấp tốc).
**Thang quy mô:** cỡ cảnh (1 mầm, chuẩn bị 1 đến 2 tập), cỡ khối (2 đến 3 mầm, 5 đến 10 tập), cả phim (4 đến 6 mầm, 20 đến 40 tập) `[SUY LUẬN]`. Cú đảo ở tập ngưỡng paywall **không giải quyết**: đặt câu hỏi, lời đáp ở tập kế.

## 8. Phiếu thay đổi khi video khác kịch bản (video là chuẩn)
Mỗi chỗ khác ghi một dòng trong tab Sổ chuẩn (skill dựng ghi). Phân cấp:
- **Cấp 1** không ảnh hưởng (góc nhìn, chi tiết không gắn mầm): ghi, không sửa kịch bản.
- **Cấp 2** cục bộ (đổi tay cầm, thoại bị cắt, vật nằm chỗ khác): sửa phần mở của tập kế (khối khởi tạo lấy theo video, ba giây đầu hợp thức hóa).
- **Cấp 3** lan sang các tập sau (mầm không có trong video, vật chứng không xuất hiện): dời điểm gieo, đổi vật thay thế, sửa bản đồ và sổ mầm; AI tự đề xuất, báo lại.
- **Cấp 4** đổi cốt truyện (nhân sự có mặt, quan hệ, điều kiện kích hoạt, lộ bí mật trước hạn, mất đạo cụ cốt lõi, thêm địa điểm ngoài danh mục): **dừng, hỏi người dùng** (A và B).
Quy trình: (1) đọc Sổ chuẩn; (2) tìm phần tử phụ thuộc (đạo cụ, ai biết gì, mầm, cảnh sau, bản đồ khối); (3) phân cấp; (4) sửa các tập sau hoặc hỏi; (5) cập nhật trạng thái; (6) chép nguyên văn trạng thái thật vào khối khởi tạo tập kế.
