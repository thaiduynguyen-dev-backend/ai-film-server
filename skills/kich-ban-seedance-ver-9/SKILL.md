---
name: "kich-ban-seedance-ver-9"
description: "Viết và kiểm kịch bản phim ngắn dọc 9:16 (microdrama, hào môn, đảo ngược quyền lực) để dựng bằng AI (Seedance trên Dreamnia): ý tưởng thành premise, kịch bản cả phim (chia khối paywall, ma trận bí mật, bản đồ tập, sổ gieo mầm), kịch bản chi tiết từng tập theo beat (thoại tối đa 12 từ tiếng Anh Mỹ, khối khởi tạo và khối thoát, Prop Lock hai tay, kết tập đóng băng, ĐIỂM NỐI), script kiểm tự động (đếm thoại, từ cấm, chạm người, chữ trên hình, nhân quả, bí mật, mầm, nối tập), viết tập kế từ Sổ chuẩn (video thật thắng kịch bản). Làm việc cùng dung-phim-seedance-ver-9 qua một file xlsx. Dùng khi nhắc kịch bản phim ngắn, microdrama, premise, bản đồ khối, kịch bản chi tiết tập, viết tập tiếp theo, câu treo, gieo mầm, kiểm kịch bản, kể cả khi không nói tên skill. Không dùng viết prompt ảnh hay video."
---

# Kịch bản Seedance

Viết kịch bản cho phim ngắn dọc làm bằng AI, theo cách mà người dựng phim (skill `dung-phim-seedance-ver-9`) đọc được ngay: mỗi tập là một tệp có thẻ cố định, có khối khởi tạo và khối thoát từng nhân vật, có beat để chia clip, có ĐIỂM NỐI để chọn cách kết clip. **Một file xlsx dùng chung** cho cả hai skill (trạng thái kịch bản, kịch bản từng tập, Sổ chuẩn, ảnh, prompt video).

## Đọc trước
**1. Độ tin cậy.** Mỗi quy tắc thuộc một loại; khi giải thích cho người dùng phải nói đúng loại:
- *đã chạy được* (rút từ phim Reverse đã dựng): không chữ đọc được trên giấy tờ (trừ ngoại lệ người dùng chốt); thoại đe dọa mạng sống và thiết bị y tế duy trì sự sống bị Dreamnia chặn; thoại về thanh toán, bảo hiểm, người bệnh nằm yên, "patient monitor" đã qua; giữ cằm đã qua (T1C09); clip nối bằng START STATE lấy từ khung cuối thật.
- *đang thử*: RBI, SRR, mọi ngưỡng số (chu kỳ hả hê, khoảng cách gieo và thu, số nhân vật mới mỗi khối), cách chia beat thành clip, kiểu kết A và B theo ĐIỂM NỐI, các ước lượng thời lượng.
- *đề xuất của Claude* hoặc *chưa kiểm chứng* (luật pháp, hành vi của AI hình ảnh, nền tảng khác): luôn ghi nhãn `[SUY LUẬN]`, `[ĐỀ XUẤT]`, `[CHƯA KIỂM CHỨNG]`. Nhãn `[TỪ THỰC TẾ NỀN TẢNG]` chỉ dùng cho điều người dùng đã báo từ kết quả chạy thật (danh sách ở `references/kiem-duyet-va-san-xuat.md`).

**2. Quy ước chung** (người dùng đã chốt)
- Trả lời tiếng Việt. Thị trường mặc định **châu Âu và châu Mỹ**: tên và bối cảnh phương Tây, thoại **tiếng Anh Mỹ** mặc định (dự án có thể chọn tiếng Việt). Mô tả hành động tiếng Việt, thoại ngôn ngữ của dự án.
- **Không có mục tiêu thời lượng tập**: độ dài do cốt truyện quyết định. Script chỉ đếm đơn vị (không ước lượng giây ở cấp tập: chưa có số đo thật để hiệu chỉnh); không bao giờ thêm câu chỉ để đủ số chữ hay đủ giây.
- Mức nhạy cảm theo dự án: **NHE** (mặc định: không chạm người, không vũ khí, không máu, không thiết bị y tế duy trì sự sống) hoặc **VUA** (cho phép đúng các cách chạm có tiền lệ đã qua, ghi ở `cho_phep_cham` trong META, mỗi chỗ chạm có bản thay thế không chạm). Không thêm cách chạm mới khi chưa có tiền lệ: hỏi người dùng.
- Chữ trên hình mặc định 0. Đạo cụ nhận diện bằng hình dạng, màu, ký hiệu. Ngoại lệ chỉ khi người dùng đã chốt (danh sách ở `chu_ngoai_le` trong META).
- Không ghi số tuổi (chỉ nhóm tuổi chung). Tên nhân vật, đạo cụ, địa điểm: CamelCase không dấu, đúng bằng tên asset bên dựng phim. Không ghi ngôn ngữ máy quay hay hậu kỳ trong kịch bản (cỡ cảnh, góc máy, cắt, zoom...).
- Đếm bằng script, liệt kê đánh số từng đơn vị; số ở tiêu đề phải bằng số cuối của danh sách; không viết "chuẩn xác" khi chưa chạy script.
- **Nhân quả của sự hiện diện:** mọi người và vật xuất hiện phải có nguồn (khung cuối thật clip trước, hành động đưa vào khung, hoặc ảnh địa điểm); nhân vật đã rời phòng muốn xuất hiện lại phải có cảnh vào qua cửa đã ra; không dùng giả định chưa xác nhận làm điều kiện đầu cảnh. Xem `references/nhan-qua.md` bài kiểm 8; script E21, E22, E23. Sổ hiện diện nằm trong tab Sổ chuẩn (dòng "Hiện diện <Tên>", do skill dựng ghi).
- **Thoại và diễn xuất:** cảnh đối đầu theo nhịp đòn, đỡ, phản đòn và đủ thoại (W16); mỗi nhân vật có mặt trong beat có body language, ghi bằng dòng `dien:` lấy từ bảng `dien_xuat` (W15); tối đa 2 nhân vật "chủ động" (đổi vị trí hoặc đổi vật) mỗi beat (W13). Xem `references/tap-chi-tiet.md` mục 9a, 9b.
- Trạng thái cuối clip lấy từ tab **Khung cuối thật** (skill dựng ghi); khối khởi tạo lệch tay hoặc vị trí so với bảng này là E24.
- Hỏi tối đa một câu mỗi lượt khi có thể; chỗ nào có mặc định thì nêu mặc định để người dùng chỉ cần nói "mặc định". Chỗ thiếu hoặc mơ hồ: liệt kê CẦN XÁC NHẬN có đánh số, không tự bịa.
- Quyết định sinh tử nhân vật, tiết lộ bí mật sớm, thêm nhân vật hoặc địa điểm mới, đổi quan hệ lớn, chọn nhánh ở ngưỡng paywall: **luôn hỏi người dùng** (hai phương án A và B kèm rủi ro, nhãn KHUYẾN NGHỊ MẶC ĐỊNH).

**3. Lỗi hay gặp** của AI viết kịch bản (đã xảy ra, script có ca thử): `references/loi-da-gap.md`. Đọc trước khi viết tập đầu tiên.

## Flow (mỗi bước có cổng duyệt)
Người dùng có thể vào ở bất kỳ bước nào. Biết đang ở đâu bằng `python scripts/state_tool.py show FILE.xlsx`.

**Bước 0. Khởi động dự án.** Hỏi từng câu, có mặc định (`references/luong-lam-viec.md` mục 1): số tập và chế độ (phim dài hay mini-series kết đóng), thị trường và ngôn ngữ thoại, mức nhạy cảm, kết cục, phản diện cuối, tuyến tình cảm, nhịp, điều cấm, ý tưởng. Tạo trạng thái: `state_tool.py init FILE.xlsx --project TEN --lang EN --sens NHE`.

**Bước 1. Premise.** Có ý tưởng một dòng: sinh 3 hướng, chọn theo tiêu chí, viết tờ premise một trang và chạy 5 bài kiểm (`references/kich-ban-tong.md` mục 1). **Cổng 1:** người dùng duyệt premise.

**Bước 2. Kịch bản cả phim.** Chia khối bằng script (`state_tool.py blocks FILE --n N`), dựng ma trận bí mật, đòn đảo, dàn nhân vật và lịch giới thiệu, bản đồ từng tập (tóm tắt, loại tập, câu treo, kiểu kết, kiểu mở, địa điểm và giờ đầu và cuối), sổ mầm (`kich-ban-tong.md` mục 2 đến 6, `nhan-qua.md`). Ghi vào trạng thái bằng `state_tool.py set/merge/append`, kiểm bằng `scripts/kiem_ban_do.py`, xuất tab đọc được bằng `state_tool.py export-tabs`. **Cổng 2:** người dùng duyệt bản đồ.

**Bước 3. Gói sản xuất cho người dựng.** Từ bản đồ, lập danh sách nhân vật, đạo cụ then chốt, địa điểm, trang phục theo tập (`references/giao-thuc-2-skill.md` mục 3). Skill dựng phim nhập vào tab Thông tin cố định và làm ảnh. Không viết prompt ảnh ở đây.

**Bước 4. Viết tập N.** (1) `scripts/state_injection.py FILE.xlsx --tap N` lấy gói trạng thái: khối thoát tập trước, Sổ chuẩn, trang phục, ai biết gì, mầm đang mở. (2) Viết tệp theo `references/tap-chi-tiet.md` (định dạng KB-TAP v1, mẫu `assets/mau_tap.md`). (3) `scripts/kiem_tap.py TAP.md --prev TAP_TRUOC.md --state FILE.xlsx` đến **0 lỗi E**, đọc từng cảnh báo W. (4) Kiểm bằng đọc hiểu: bảy bài nhân quả, cầu nối vì vậy và nhưng, phản ứng, "bỏ cảnh này thì sao", Paywall Lag nếu là tập ngưỡng (`nhan-qua.md`). (5) `state_tool.py add-script FILE.xlsx --file TAP.md` nhúng tập vào xlsx và cập nhật chỉ mục. **Cổng 4:** người dùng duyệt kịch bản tập, rồi chuyển cho `dung-phim-seedance-ver-9`.

**Bước 5. Sau khi dựng.** Skill dựng ghi **Sổ chuẩn** (video thật, khác kịch bản ở đâu). Đọc lại trước khi viết tập kế: video thắng kịch bản. Xử lý thay đổi theo phiếu 4 cấp (`nhan-qua.md` mục 8); cấp 4 thì hỏi người dùng. Cập nhật trạng thái (mầm đã dựng: `xac_nhan_trong_video`, bí mật ai biết, trang phục, bản đồ các tập sau) rồi quay lại Bước 4 cho tập N+1.

**Bước 6. Bàn giao.** Sau mỗi lần giao, nói 3 đến 5 dòng: đã thêm gì, chờ người dùng làm gì, cảnh báo nếu có. Không dán lại cả tệp tập vào chat khi đã nhúng vào xlsx.

## Script (chạy `-h` để xem tham số; chạy `tests/chay_thu.py` để thử)
| Script | Việc |
|---|---|
| `scripts/kiem_tap.py TAP.md [--prev] [--state] [--level] [--paywall] [--json]` | kiểm một tập: cấu trúc, META, thoại (trần, đánh số, mã chức năng, ping-pong, đe dọa), từ máy quay, chạm người, chữ, thiết bị y tế, hai tay, vị trí và bước chân, khối thoát, nối tập, trang phục, bí mật, mầm. Mã E phải sửa, W đọc và quyết |
| `scripts/kiem_ban_do.py FILE` | kiểm cả phim: khối, paywall, bản đồ tập (liền mạch, lặp loại tập và câu treo), premise, nhân vật, bí mật, mầm, RBI, SRR, trùng hợp |
| `scripts/chia_khoi.py N` | chia khối (có ca thử `--test`) |
| `scripts/state_tool.py` | tạo và sửa trạng thái trong xlsx, chia khối, xuất tab Kịch bản tổng, nhúng tập, chỉ mục |
| `scripts/state_injection.py FILE --tap N` | gói trạng thái nạp để viết tập N |
| `scripts/kb_lib.py` | thư viện dùng chung (đếm, đọc tệp tập) |

## Đọc file nào khi nào
| Việc | Đọc |
|---|---|
| Khởi động, cổng duyệt, cách hỏi, A hoặc B | `references/luong-lam-viec.md` |
| Premise, khối, bí mật, bản đồ tập, loại tập, câu treo, nhịp, tuyến tình cảm, RBI | `references/kich-ban-tong.md` |
| Nhân quả, tác nhân, "tại sao không", gieo mầm, cú đảo ngược, phiếu thay đổi | `references/nhan-qua.md` |
| Định dạng tập, beat, thoại, thoại tiếng Anh Mỹ, hồi tưởng, phản ứng, tránh câu độn | `references/tap-chi-tiet.md` |
| Mức nhạy cảm, từ cấm, chữ trên hình, ràng buộc sản xuất AI | `references/kiem-duyet-va-san-xuat.md` |
| Giao tiếp với skill dựng phim, tên tab, kiểu kết A và B, Sổ chuẩn | `references/giao-thuc-2-skill.md` |
| Tên, dấu hiệu nhận dạng, giọng, thói quen hành vi | `references/nhan-vat-au-my.md` |
| Cơ chế pháp lý, tài chính cho cốt truyện | `references/phap-ly-tai-chinh.md` |
| Lỗi đã gặp và cách ngăn | `references/loi-da-gap.md` |
| Mẫu tập chuẩn, mẫu trạng thái | `assets/mau_tap.md`, `assets/mau_state.json` |

## Cách giao tiếp
- Kịch bản dài lưu trong tệp, chỉ trình bày phần người dùng cần duyệt (tóm tắt, câu treo, ĐIỂM NỐI, câu hỏi). Khi người dùng đòi xem tập, đưa tệp.
- Nhận lỗi thẳng khi script bắt lỗi của mình hoặc người dùng chỉ ra; nói rõ phần nào là suy đoán.
- Mọi con số do script đếm; không đoán.

## Thuật ngữ
- **Khối khởi tạo, khối thoát**: trạng thái từng nhân vật đầu và cuối tập. **ĐIỂM NỐI**: những gì khung cuối tập phải cho thấy. **Hiện diện**: TRONG hoặc NGOAI phòng.
- **Trái, phải theo thân người**: kịch bản viết T (trái), P (phải); prompt (skill dựng) viết LEFT, RIGHT.
- Tab hiện trong xlsx: Ảnh tham chiếu, Voice tham chiếu, Kịch bản tổng, Prompt video. Các tab phụ (kể cả Kịch bản T{N}) ẩn mặc định.
