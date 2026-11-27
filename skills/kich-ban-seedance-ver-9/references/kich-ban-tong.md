# Kịch bản tổng: premise, khối, bí mật, bản đồ tập

## Mục lục
1. Từ ý tưởng đến premise (logline, ba hướng, 5 bài kiểm, tờ một trang)
2. Chia khối và nhịp cả phim
3. Dàn nhân vật, quan hệ, lịch giới thiệu
4. Ma trận bí mật
5. Bản đồ từng tập: loại tập, câu treo, kiểu kết và kiểu mở, ĐIỂM NỐI
6. Nhịp một tập, sổ công lý (RBI), tuyến tình cảm
7. Cách sinh bản đồ một khối từ khối trước

Nhãn nguồn: các con số ở đây là `[SUY LUẬN]` hoặc `[BẠN QUY ĐỔI]` từ hướng dẫn gốc (3-7-21, 3-15-30, Blueprint 500 từ, 20-60-20, 5 khối theo paywall) trừ khi ghi khác. Không coi là luật; script chỉ cảnh báo.

## 1. Từ ý tưởng đến premise
**Logline (công thức):** "Để [mục tiêu sinh tồn hoặc tránh cái giá tức thì], một [thân phận yếu thế] buộc phải vào [địa bàn đối kháng] dưới vỏ bọc [thân phận thấp], dùng [đạo cụ hoặc chứng cứ độc quyền] để [lật mở âm mưu] và [đoạt lại quyền lực]."
**Bài kiểm 3 giây:** người xem đọc một câu phải biết: ai đang bị dồn vào chân tường, họ có vũ khí bí mật gì, trận chiến diễn ra ở đâu.

**Ba hướng premise:** từ cùng một ý tưởng, sinh 3 hướng và chọn theo: độ kẹt sinh tồn; khả năng leo thang đủ số tập; **dễ làm bằng AI** (ít nhân vật, ít địa điểm, vật chứng nhận diện bằng hình); an toàn kiểm duyệt; độ mới với khán giả Âu Mỹ. Loại hướng cần nhiều chữ trên màn hình (màn hình máy tính, hợp đồng đọc được) vì phim không có chữ.

**Năm bài kiểm premise** (script `kiem_ban_do.py` kiểm đủ mục B09):
1. *Vì sao bây giờ?* Có đồng hồ đếm ngược (hạn trả nợ, phiên họp). Ghi `dong_ho_dem_nguoc` và `dong_ho_dem_nguoc_ngay` (1 đến 30).
2. *Vì sao không gọi cảnh sát?* `vi_sao_khong_goi_canh_sat`: tranh chấp hợp đồng dân sự hoặc ép buộc không có chứng cứ hình sự (xem `phap-ly-tai-chinh.md`).
3. *Vì sao phản diện không xử lý ngay?* `vi_sao_phan_dien_khong_tieu_diet`: lý do hợp lý, không bạo lực (xem `nhan-qua.md` mục 4).
4. *Cái giá của nhân vật chính?* `cai_gia`.
5. *Vật chứng nhận diện bằng hình, không chữ?* `vat_chung_khong_chu`.

**Tờ premise một trang** gồm: tên, thể loại, thị trường, số tập, logline, xung đột 4 từ, đồng hồ đếm ngược, dàn nhân vật khối 1 (vai, **nhóm tuổi**, dấu hiệu nhận dạng, việc không bao giờ làm), đạo cụ then chốt, cấu trúc 5 khối. Ghi vào `premise` trong trạng thái.

## 2. Chia khối và nhịp cả phim
Dùng `chia_khoi.py N`, không tính tay. Bảng chuẩn (đã thử): 20 = 3-5-5-5-2; 30 = 4-7-8-7-4; 40 = 5-10-10-10-5; 50 = 6-13-12-13-6; 60 = 8-15-15-15-7; 80 = 10-20-20-20-10; 100 = 10-20-20-20-30; 10 = 1-3-2-2-2. Cuối mỗi khối trừ khối cuối là **ngưỡng paywall**: câu treo mở, không giải quyết ngay trong tập đó (Paywall Lag: lời giải ở tập kế hoặc sau 1 đến 2 tập).

Mỗi khối có: `muc_tieu`, `keo_keo` (tuyến truyện đang chạy), `dau_dao` (cú đảo cỡ khối). Phim dài có 4 cú đảo lớn đặt gần ranh giới khối (không đúng ở cuối khối: gieo ở đầu khối, thu ở cuối khối).

Phim 10 tập hai chế độ: **mini-series** kết đóng nhưng nhân vật chính trả một cái giá và cung chính có thể bỏ ngỏ có chủ ý; **khối 1 của phim dài** kết treo ở T10 theo Paywall Lag. Hỏi người dùng ở Bước 0.

## 3. Dàn nhân vật, quan hệ, lịch giới thiệu
- 8 đến 12 nhân vật có thoại xuyên suốt 80 tập `[SUY LUẬN]` (chi phí ảnh và giọng, và dễ lẫn mặt). Khối đầu tối đa khoảng 6; mỗi khối sau thêm tối đa 2 nhân vật có thoại và 2 địa điểm mới `[SUY LUẬN]`. Ưu tiên tái sử dụng nhân vật phụ.
- Mỗi nhân vật: `vai_tro`, `xung_dot_4_tu`, `nhom_tuoi`, `never_do`, `visual_tell`, `chinh` (nhân vật chính). Mỗi nhân vật có mục tiêu độc lập: hỏi "khi nữ chính vắng mặt, nhân vật này làm gì?"; không ai chỉ phản ứng.
- Đồ thị quan hệ: mỗi cặp một loại (quyền lực, tình cảm, nợ, bí mật chung, thù) và trạng thái theo khối.
- Giới thiệu nhân vật mới: đầu khối hoặc trước đòn đảo; neo nhận diện trong 3 giây bằng một dấu hiệu nhìn thấy (xem `nhan-vat-au-my.md`) và một hành động đầu tiên; xuất hiện qua một rào cản vật lý (bước qua cửa), không đứng một mình trong không gian trống.
- Nhân vật chính không trùng chữ cái đầu tên khi nghe (`kiem_ban_do.py` B11).

## 4. Ma trận bí mật
Mỗi bí mật: `noi_dung`, `vat_chung`, `no_tap`, `tu_khoa` (cụm lời thoại bị coi là nhắc bí mật), `biet` (nhân vật: tập biết; 0 = trước phim), `nghi` (nhân vật nghi nhưng chưa nói được), `canh` (**cảnh cụ thể** cho biết). Quy tắc:
- Mọi lần ai đó biết điều gì phải có một cảnh nhìn thấy được (tìm vật chứng, thấy hành động, nghe lời), ghi vào `canh`.
- Nhân vật chưa biết không được nói ra điều đó; script `kiem_tap.py` E15 bắt qua `tu_khoa`.
- Nhân chứng: người chứng kiến phải có mặt trong cảnh; phản ứng chậm 1 đến 2 tập, không quên.
- Mỗi bí mật nổ đúng `no_tap`; cú nổ có vật chứng gieo từ trước (xem `nhan-qua.md` mục 6).

## 5. Bản đồ từng tập
Mỗi tập một bản ghi trong `episodes.N`: `tieu_de`, `loai_tap`, `tom_tat`, `cau_treo`, `kieu_ket`, `kieu_mo`, `dia_diem_dau`, `dia_diem_cuoi`, `gio_dau`, `gio_cuoi`, và ở tập ngưỡng paywall `cau_hoi_mo`.

**12 loại tập:** 01 Cửa tử sinh tồn; 02 Đột nhập vỏ bọc; 03 Bẻ gãy bẫy ngầm; 04 Chạm mặt khảo sát; 05 Truy tìm di vật; 06 Ép ký sang tên; 07 Phản đòn kiểm toán; 08 Khóa liên minh ngầm; 09 Cắt đứt hậu cần; 10 Đối chất công khai; 11 Bức tường pháp lý; 12 Đoạt lại tín vật. Hai tập cùng loại cách nhau ít nhất 2 tập; không dùng cùng loại vật chứng hai tập liền nhau; không đặt cảnh tra vấn ở cùng một địa điểm hai tập liền nhau.

**Sáu loại câu treo:** `VAT_CHUNG_BAI_LO`, `TOI_HAU_THU` (hai lựa chọn nhìn thấy được), `LIEN_MINH_BAT_NGO`, `SU_THAT_NUA_VOI`, `DON_TRIET_HA_MOI_TRUONG` (lên đồ vật hoặc không gian, không lên người), `THAN_PHAN_DAO_CHIEU`. Phân loại **đúng**: nếu câu treo thật không có hai lựa chọn thì không gọi là tối hậu thư. Không cùng loại 3 tập liền.

**Kiểu kết** (`kieu_ket`): `DONG_BANG_HANH_DONG` hoặc `DONG_BANG_TOI_HAU_THU`. Không kết bằng "hai người nhìn nhau" hoặc cảm xúc trừu tượng. Tập có kiểu mở LIEN_MACH phải cho thấy đủ người, vị trí, khoảng cách (mét) và đạo cụ then chốt ở khung cuối.
**Kiểu mở tập sau** (`kieu_mo`): `LIEN_MACH` (cùng địa điểm, cùng thời điểm; ba giây đầu tập sau **giải quyết hệ quả** câu treo) hoặc `CUT` (kèm bước nhảy thời gian, ghi giờ). Nếu hai tập khác địa điểm hoặc khác giờ thì **phải là CUT**. Một tập tối đa 2 cảnh và 2 địa điểm.
**ĐIỂM NỐI** (`diem_noi` trong META): trạng thái cuối tập mà tập sau cần: ai ở đâu, tư thế, đạo cụ ở đâu và trong tay nào, nguồn sáng, âm thanh. **CAO TRÀO ĐẦU TẬP SAU** (`cao_trao_dau_tap_sau`): ba giây đầu tập sau làm gì. Skill dựng đọc hai trường này để chọn kiểu kết clip A hay B (`giao-thuc-2-skill.md` mục 4).

## 6. Nhịp một tập, sổ công lý, tuyến tình cảm
**Nhịp (theo % độ dài):** hook thị giác 0 đến 10; khóa thế kẹp 10 đến 30; leo thang 30 đến 70; cao trào 70 đến 85; câu treo 85 đến 100. Tập "đủ" khi: nhân vật chính kết ở vị thế quyền lực khác lúc mở; có va chạm nhìn thấy được hoặc áp lực lên đồ vật; có thông tin mới; có câu hỏi mở. Mỗi cảnh đổi ít nhất một trục giá trị (quyền lực, thông tin, quan hệ, nguồn lực).
**Chu kỳ hả hê** `[SUY LUẬN]`: một khoảnh khắc hả hê nhỏ mỗi 1 đến 2 tập; không để nhân vật chính chịu ép quá 3 tập liên tiếp mà không có hành động phản kháng cụ thể.
**RBI** (chỉ số cân bằng trừng phạt, `[SUY LUẬN]`): số đòn phản công **có vật chứng** của nhân vật chính chia số đòn ép buộc do **phản diện** (không tính áp lực của đồng minh có điều kiện) trong khối; dải 0,8 đến 1,2. Ngoài dải thì sửa **nội dung**, không sửa số. **SRR:** số tình huống kẹt nhân vật chính tự thoát hoặc tự đổi chác chia tổng số tình huống kẹt, mục tiêu từ 0,8; nam chính cứu trực tiếp tối đa 1 lần mỗi khối. Ghi `events` (`tap`, `ben` PD hoặc NC hoặc DM, `ket`, `rescued_by`) để `kiem_ban_do.py` tính.
**Tuyến tình cảm không chạm người:** các bước nghi ngờ, lợi dụng, bảo vệ, thử lòng, đổ vỡ, liên minh. Thể hiện sức hút bằng khoảng cách, vật trao tay, ánh nhìn, giọng, đạo cụ; mỗi tập một bước nhỏ; kiểm "nữ chính còn tự quyết không". Không để nam chính cứu nữ chính; không hiểu lầm kéo dài vô lý.

## 7. Sinh bản đồ một khối từ khối trước
Đầu vào: trạng thái cuối khối trước (Sổ chuẩn), mục tiêu khối, tuyến truyện, bí mật sắp nổ, đòn đảo, mức cược. Các bước: (1) đặt cú đảo cỡ khối ở gần cuối khối và **viết ngược** từ đó (tập nào gieo mầm nào); (2) rải loại tập theo vòng lặp của khối (khối 1 sinh tồn, khối 2 xâm nhập và bắt rễ, khối 3 phản gián và bẻ liên minh, khối 4 tước quyền lực, khối 5 đoạt quyền và định tội) `[ĐỀ XUẤT]`; (3) tập đầu khối giải quyết câu treo ngưỡng; (4) kiểm lặp loại tập, câu treo, địa điểm; (5) RBI, SRR theo `events`; (6) `kiem_ban_do.py`. Chỉ dùng nhân vật và tài sản đã có hoặc ghi rõ MỚI kèm lịch giới thiệu.
