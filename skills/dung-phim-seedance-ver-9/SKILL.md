---
name: "dung-phim-seedance-ver-9"
description: "[Ver 9] Dựng phim AI bằng Seedance trên Dreamnia, làm việc cùng skill kich-ban-seedance-ver-9 qua một file xlsx: nhập kịch bản tập (tab Kịch bản T{N}) và so tài sản, lập danh sách tài sản, viết prompt ảnh tham chiếu, duyệt ảnh, mô tả giọng cho ElevenLabs, chia beat thành clip và viết prompt video 4-15 giây theo khung 12 khối kèm shot list, kiểm prompt (ký tự, từ cấm, nhịp, phản ứng, nối clip), kết clip cuối tập kiểu A hoặc B tự chọn theo ĐIỂM NỐI của kịch bản, sửa clip lỗi, ghi Sổ chuẩn (video thật thắng kịch bản) và tab Yêu cầu kịch bản để viết tập tiếp theo. Dùng khi người dùng gửi kịch bản tập, gói sản xuất, ảnh để duyệt, video clip, báo clip lỗi, gửi tập tiếp theo kèm xlsx cũ, hoặc nhắc Seedance, Dreamnia, ElevenLabs, prompt video, shot list, kể cả khi không nói tên skill. Không dùng để viết kịch bản (đó là kich-ban-seedance-ver-9), không phân tích video đối thủ."
---

# Dựng phim Seedance (Dreamnia), ver 7

Biến kịch bản và gói sản xuất người dùng đưa thành: prompt ảnh tham chiếu, mô tả giọng, và prompt video cho từng clip, tất cả nằm trong một file xlsx nhiều tab. Kịch bản do skill `kich-ban-seedance-ver-9` viết (cùng file xlsx; giao thức `references/giao-thuc-2-skill.md`); skill này **kiểm tra và nhập** kịch bản chứ không viết lại. Kịch bản từ nguồn khác vẫn dùng được nếu chuyển được sang định dạng tập KB-TAP v1; không thì kiểm theo `phan-bien.md` và hỏi người dùng.

## Đọc trước
**1. Độ tin cậy.** Mỗi quy tắc trong skill thuộc một trong ba loại, và phải nói đúng loại khi giải thích cho người dùng:
- *đã chạy được* (khung 12 khối, thoại cận mặt, clip 5 shot; ghi ảnh địa điểm thay hướng nhìn ở một shot; bản kiểm duyệt nhẹ kiểu Dreamnia ở T1C02; quy tắc không chữ đọc được trên giấy tờ ở T1C03);
- *đang thử* (bộ ảnh location theo Seedance, dòng Lighting, nối clip bằng góc máy khác không shot 0, dòng In frame, phản ứng qua lại, nhịp, kết clip cuối tập (kiểu A và B), tab Yêu cầu kịch bản, ghi ảnh địa điểm thay hướng nhìn cho mọi shot, audio ElevenLabs, tối đa 5 shot, 50 tham chiếu);
- *tài liệu do người dùng cung cấp, chưa kiểm chứng* (quy tắc location Seedance, anti-plastic). Người dùng đã chốt dùng **đúng như tài liệu**; không tự chỉnh, nhưng nếu kết quả lỗi thì báo và ghi Nhật ký.
Chi tiết: `references/nhat-ky-thu-nghiem.md`.

**2. Quy ước chung** (người dùng đã chốt)
- Trả lời tiếng Việt. Prompt gửi Dreamnia tiếng Anh. Nhãn xlsx tiếng Việt, prompt trong xlsx tiếng Anh.
- Khi đưa prompt, luôn đưa **bản đầy đủ**, không đưa từng mảnh cần sửa. Khi người dùng nói "đưa đúng prompt" thì chỉ đưa prompt trong khối code, không giải thích.
- Sửa clip lỗi hình ảnh: mỗi lần chỉ đổi **một thứ** (đúng khối lỗi), rồi đưa prompt đầy đủ. Lỗi kiểm duyệt hoặc bản quyền thì làm theo `references/kiem-duyet.md` (áp cả bộ nhẹ cùng lúc).
- Tên asset: CamelCase không dấu, không khoảng trắng, đúng bằng tên file. **Luật @ theo dự án** (mục "Luật @" ở Thông tin cố định): mặc định không dùng "@"; nếu dự án chốt "chỉ @ trong REFERENCES" thì chạy `kiem_prompt.py --at-rule references` (chi tiết `references/khung-prompt-video.md` mục 1).
- **Không ghi số tuổi** (chỉ nhóm tuổi chung). Mặc định không máu, không chữ đọc được trên giấy tờ, không phụ đề, không logo (dự án có thể ghi khác ở Thông tin cố định).
- Giới hạn prompt video **15.000 ký tự**; mục tiêu ≤ 14.500 (T1C04 dài 14.511 ký tự đã chạy được). Đếm bằng script, không đoán.
- **Thị trường mặc định: châu Âu và châu Mỹ.** Phim làm cho khán giả châu Âu và châu Mỹ, nên nhân vật mặc định có **ngoại hình và nét mặt của người châu Âu hoặc châu Mỹ** (khuôn mặt, tóc, màu da, màu mắt; gồm cả sự đa dạng ở hai châu lục này như gốc Bắc Âu, Nam Âu, Đông Âu, Latino, da đen Mỹ). Gói sản xuất ghi gốc và nét mặt cụ thể thì theo gói. Gói không ghi thì **chọn một nét cụ thể** theo mặc định này, nói rõ đó là đề xuất của mình, và ghi vào Thông tin cố định để mọi ảnh giữ cố định. Gói ghi nét khác thị trường mặc định (ví dụ cốt truyện đòi hỏi) thì hỏi người dùng một lần trong CẦN XÁC NHẬN, không tự đổi. Mặc định này áp dụng cho mọi prompt ảnh nhân vật (xem `references/anh.md` mục 3) và khi duyệt ảnh.
- Không nghe được audio: không duyệt giọng; không tự bịa chỗ thiếu thông tin (hỏi); không viết lại kịch bản.
- Chọn thời lượng clip theo nhịp kịch bản trong khoảng 4 đến 15 giây, không ưu tiên 15 giây, không cắt chuỗi nhân quả.
- **Không có mục tiêu thời lượng tập** (đã bỏ mốc 60 đến 90 giây). kịch bản tự chọn độ dài tập theo cốt truyện; skill không cảnh báo tập dài.

## Flow (mỗi bước có cổng duyệt)
Người dùng có thể vào ở bất kỳ bước nào (gửi file cũ, gửi ảnh, báo lỗi). Đọc file cũ bằng `scripts/xlsx_tools.py show` để biết đang ở đâu.

**Bước 0 (skill kịch bản).** Người dùng dùng skill `kich-ban-seedance-ver-9` để có premise, kịch bản cả phim, bản đồ tập và kịch bản chi tiết từng tập, nhúng vào cùng file xlsx. Không còn bước sao chép sang AI khác.

**Bước 1. Nhận đầu vào và kiểm tra.** Chạy `scripts/nhap_kich_ban.py --xlsx FILE --tap N` (thêm `--write` để ghi tab "Nhập kịch bản TN"): báo tài sản mới hoặc chưa có ảnh, kiểu kết clip cuối tập (A hoặc B theo ĐIỂM NỐI), đề xuất gộp beat thành clip, thoại theo beat, START STATE gốc (tập trước đã dựng thì lấy **khung cuối thật** từ Sổ chuẩn), chỗ chạm người cần bản nhẹ. Đọc `references/phan-bien.md`. Kiểm gói sản xuất có đủ trường không (kể cả gốc và nét mặt của nhân vật), và kiểm kịch bản (vật lý, logic, nhân quả, ai biết gì, luật thế giới). Kiểm thêm **nhịp** kịch bản (mở đầu có hook không, thoại dài ra sao: `references/nhip.md`) và **nguy cơ kiểm duyệt** của nền tảng (`references/kiem-duyet.md`): thoại đe dọa mạng sống, hành động, hình ảnh người bệnh; cảnh nguy cơ Cao thì hỏi người dùng (hoặc AI kịch bản) bản nhẹ. Chỗ thiếu hoặc mơ hồ: liệt kê thành **CẦN XÁC NHẬN** có đánh số rồi dừng chờ người dùng (họ có thể hỏi lại AI kịch bản). Không sửa kịch bản ngầm.

**Bước 2. Danh sách tài sản và file lượt 1.** Đọc `references/anh.md` mục 1 và 2, `references/giong.md`, `references/chong-nhua.md`.
1. Quyết định làm ảnh cho tài sản nào theo ngưỡng "từ 2 lần xuất hiện" (đạo cụ có chữ hoặc then chốt thì ngay từ lần đầu), ranh giới trang phục và đạo cụ, nhóm đồng phục.
2. Với mỗi địa điểm: loại không gian, số ảnh theo bảng Seedance (mặc định số tối ưu), khối mô tả dùng chung và dòng Lighting cố định.
3. Viết prompt ảnh cho từng tài sản và mô tả giọng cho từng nhân vật có thoại.
4. Tạo file: `xlsx_tools.py init`, `add-images --episode 1`, `add-voices`, `set-fixed` (luật thế giới, dấu hiệu duy nhất, khối mô tả địa điểm, dòng Lighting, tọa độ nếu đã biết), `set-status`. Nhân vật và đạo cụ tạo ở tập đầu tiên cần đến; địa điểm tạo **trọn bộ** ngay lần đầu xuất hiện.
5. Giao file **hai lượt cho tập 1**: lượt 1 chỉ có tab Ảnh, Voice, Thông tin cố định, Nhật ký. Chưa có tab video.

**Bước 3. Duyệt ảnh (cổng).** Người dùng tạo ảnh trên ChatGPT và gửi (tối đa 10 ảnh mỗi lượt). Với ảnh địa điểm khác Master, prompt đính kèm ảnh Master. Duyệt theo `references/anh.md` mục 7: một bảng, mỗi ảnh một dòng, kết quả **Đã duyệt** hoặc **Cần tạo lại** (kèm prompt sửa một thứ). Sau mỗi lượt cập nhật file (`new-version`, rồi `update-image`, `set-fixed` cho dữ liệu ghi từ ảnh). Lặp đến khi **duyệt hết ảnh** mới sang bước 5. Quy tắc "ảnh là chuẩn": khác nhẹ ở chi tiết không cấu trúc thì sửa mô tả theo ảnh.

**Bước 4. Giọng.** Người dùng tạo audio trên ElevenLabs, đặt tên `<Ten>Voice`, đánh dấu "Đã tạo" (`set-voice`). Không duyệt giọng.

**Bước 5. Chia clip, shot list và viết prompt video.** Đọc `references/khung-prompt-video.md`, `camera.md`, `phan-ung.md`, `nhip.md`, `ket-tap.md` (clip cuối tập), `chong-nhua.md`, `phan-bien.md`. Chỉ làm khi ảnh đã duyệt hết.
1. Chia tập thành clip theo nhịp kịch bản (4 đến 15 giây, không cắt chuỗi nhân quả), tối đa 5 shot mỗi clip. Kiểm tổng thời lượng và nhịp bằng `scripts/kiem_nhip.py`.
2. Mỗi shot chọn **cỡ cảnh, góc máy, chuyển động** theo ba bảng camera; shot phản ứng chọn theo bảng trong `phan-ung.md`. Thoại mặc định là cận mặt người nói góc 3/4, mỗi lượt tối đa khoảng 12 từ. Clip có clip sau **kết bằng đuôi tham chiếu 1 giây** (wide, tĩnh, không sự kiện truyện, không thoại, bị cắt ở hậu kỳ, cùng trạm với ảnh đầu; viết bằng `tail` trong đặc tả); diễn biến thật xong ở shot kể chuyện trước đuôi. Tối đa 5 shot gồm đuôi. **Riêng clip cuối tập:** đọc ĐIỂM NỐI trong META của kịch bản (`nhap_kich_ban.py` đã chọn sẵn; xem `giao-thuc-2-skill.md` mục 4) rồi chọn kiểu A hoặc B theo `ket-tap.md` mục 0 (tập sau không cần tham chiếu thì kết cận mặt; tập sau cần tham chiếu thì kết bằng đuôi tham chiếu; chưa biết thì mặc định kiểu B), cắt cứng.
3. Lập kế hoạch bố cục bằng `scripts/bo_cuc.py` (trái phải, cái gì lọt vào khung). Tọa độ camera chỉ để tính, **không ghi vào prompt**: mỗi shot trong prompt ghi dùng ảnh địa điểm nào, dòng `In frame:` (mọi thứ trong khung và trạng thái) và `NOT in this shot:`.
4. Viết cột Phản biện theo mẫu trong `phan-bien.md` (vật lý, logic, nhân quả, luật thế giới, cầu nối và tầm với, phản ứng, khung hình, nối clip, nhịp, kiểm duyệt; thêm kết tập cho clip cuối tập); có vấn đề thì hỏi trước. Clip nguy cơ kiểm duyệt **Cao** thì viết **bản nhẹ làm mặc định** (`references/kiem-duyet.md` mục 4).
5. Viết prompt theo khung 12 khối, mỗi tham chiếu một dòng. START STATE tả nhân vật đang làm dở một việc, tạo từ cùng chuỗi với End state của clip trước (clip đã chạy: lấy từ khung cuối thật). Trạng thái cuối khối đang chuyển động; Materials ở đầu, Lighting ở cuối.
6. Tạo tab: `add-video --episode N`, `recalc.py`, rồi `kiem_prompt.py --xlsx` (thêm `--space open` cho ngoài trời, `--lighting` để so dòng Lighting, `--at-rule references` theo luật @, `--clip TnC.. --last-clip close|wide` cho clip cuối tập, close = kiểu A, wide = kiểu B) và `kiem_noi_clip.py --xlsx`. Sửa đến khi 0 lỗi; đọc các cảnh báo W.
7. **Tạo tab "Yêu cầu kịch bản T{N+1}"** bằng `add-next-request --episode N+1`, điền khối 1 đến 4 ở trạng thái **Nháp** từ kế hoạch trong prompt (chưa có video thật; xem `yeu-cau-kich-ban.md`). Khối 4 (cần đẩy) mình đề xuất nháp để người dùng duyệt.
8. Giao file mới (`new-version` trước). Shot list nằm thành một cột trong tab, không duyệt riêng.
Clip 2 trở đi: ảnh đầu là khung cuối clip trước chỉ để định vị trí, nhưng shot 1 của clip dùng **trạm và cỡ cảnh khác** khung cuối và không có shot 0 vì Dreamnia không giữ đúng first frame (`references/khung-prompt-video.md` mục 5).

**Bước 6. Chạy và sửa (cổng).** Người dùng chạy trên Dreamnia và báo clip, shot lỗi hoặc gửi video. Xem video theo `references/xem-video.md` (thời lượng, ảnh ghép khung, đối chiếu từng shot, mô tả **khung cuối thật** để chỉnh START STATE clip sau, nhịp thật). Lỗi kiểm duyệt ("nội dung không phù hợp") hoặc bản quyền: `references/kiem-duyet.md` mục 5 và 7. Lỗi hình ảnh: đối chiếu bảng "triệu chứng, khối cần đổi" (`khung-prompt-video.md` mục 8), đổi đúng một khối, đưa prompt đầy đủ, `set-clip` và `add-log`.

**Khi người dùng đã chạy hết tập và feedback xong:** ghi **Sổ chuẩn** bằng `add-canon` (mỗi chỗ video khác kịch bản một dòng, kèm khung cuối thật của clip cuối tập) và cập nhật tab Yêu cầu kịch bản bằng `set-next-request`: khối 1 (diễn biến theo video thật, kể cả chỗ khác kịch bản gốc), khối 2 (trạng thái cuối theo **khung cuối thật** của clip cuối tập), khối 3 (phần đã ổn), khối 4 (chỉ đặt Đã chốt khi người dùng duyệt). Khi khối 1 đến 4 Đã chốt, báo người dùng chuyển sang skill `kich-ban-seedance-ver-9` viết tập kế (nó đọc thẳng tab này và Sổ chuẩn); sau khi kịch bản đã đọc, chạy `mark-canon-known`. Kiểm lại kiểu kết A hoặc B của clip cuối tập đúng với ĐIỂM NỐI đã có.

**Bước 7. Tập tiếp theo.** Người dùng gửi file xlsx đã có tab Kịch bản T{N} (skill kịch bản viết theo tab Yêu cầu kịch bản) hoặc tệp tập `.md`. Đọc ĐIỂM NỐI và ba trường cuối tập; thiếu thì ghi vào CẦN XÁC NHẬN. So tài sản mới với Thông tin cố định. **Không cần ảnh mới:** giao một lượt (thêm tab `Prompt video TN`). **Cần ảnh mới:** thêm một đoạn riêng ở dưới tab Ảnh (`add-images --episode N`), không chèn vào đoạn cũ; duyệt xong mới viết tab video. Mỗi lần giao là một file mới giữ nguyên phần cũ.

**Bước 8. Bàn giao.** Cập nhật khối "Tình hình hiện tại" của tab Nhật ký sau mỗi lần giao (`set-status`), gồm đoạn bàn giao sang chat mới (`references/xlsx-cau-truc.md` mục 5).

- **Luật hiện hành** (khung hình, tay trái phải, không hướng máy, thời gian chết, xoay trạm, luật mở clip, diễn xuất toàn thân, Khung cuối thật): `references/luat-hien-hanh.md`. Mỗi luật có mã kiểm trong `kiem_khung.py`, `kiem_goc_may.py`, `kiem_noi_clip.py`.
- Lịch sử các phiên bản và bài học thật nằm ở `references/nhat-ky-thu-nghiem.md`.

## Đọc file nào khi nào
| Việc | Đọc |
|---|---|
| Kiểm kịch bản, cột Phản biện | `references/phan-bien.md` |
| Danh sách tài sản, prompt ảnh nhân vật, đạo cụ, bộ ảnh địa điểm, duyệt ảnh | `references/anh.md` |
| Mô tả giọng, audio | `references/giong.md` |
| Từ cấm, dòng Lighting, dòng Materials | `references/chong-nhua.md` |
| Cỡ cảnh, góc máy, chuyển động, đặt máy | `references/camera.md` |
| Phản ứng qua lại giữa các chủ thể, chọn shot cho phản ứng | `references/phan-ung.md` |
| Nhịp phim, ngưỡng, dựng | `references/nhip.md` |
| Kết clip cuối tập (câu treo), chọn kiểu A hoặc B | `references/ket-tap.md` |
| Xem video người dùng gửi | `references/xem-video.md` |
| Tab Yêu cầu kịch bản, Sổ chuẩn | `references/yeu-cau-kich-ban.md` |
| Khung hình, tay trái phải, thời gian chết, ngân sách ký tự, sinh prompt từ đặc tả | `references/khung-hinh.md` |
| Giao thức với skill kịch bản (tab, kiểu kết A/B, START STATE, beat thành clip) | `references/giao-thuc-2-skill.md` |
| Viết prompt video, ảnh đầu clip 2+, sửa clip lỗi | `references/khung-prompt-video.md` |
| Cột và lệnh xlsx, bàn giao | `references/xlsx-cau-truc.md` |
| Kiểm duyệt nền tảng, bản nhẹ, khi clip bị chặn | `references/kiem-duyet.md` |
| Cái gì đã thử, kết quả | `references/nhat-ky-thu-nghiem.md` |
| Ví dụ prompt hoàn chỉnh | `assets/vi_du_clip.txt` |

- Tách tài liệu: ảnh đạo cụ `references/anh-dao-cu.md`, ảnh địa điểm `references/anh-dia-diem.md`, mẫu prompt đầy đủ `references/khung-prompt-video-mau.md`, diễn xuất toàn thân `references/dien-xuat.md`.

## Script
- `scripts/xlsx_tools.py`: tạo và cập nhật file xlsx (`init`, `add-canon`, `mark-canon-known`, `add-images`, `update-image`, `add-voices`, `set-voice`, `set-fixed`, `set-status`, `add-log`, `add-video`, `set-clip`, `add-next-request`, `set-next-request`, `new-version`, `show`). Chạy `python scripts/xlsx_tools.py -h`. Đọc `/mnt/skills/public/xlsx/SKILL.md` trước khi thao tác file, và chạy `recalc.py` sau khi thêm tab video.
- `scripts/kiem_khung.py` (K00 đến K16, gồm đuôi tham chiếu K15 và trần 5 shot K16), `scripts/kiem_goc_may.py` (G01), `scripts/tram_may.py` (bảng trạm, bên khung, thẳng hàng), `scripts/sinh_prompt.py` (đặc tả JSON thành prompt; tự dựng đuôi tham chiếu từ END STATE; sổ sự kiện K13, K14; tự kiểm; mẫu `assets/mau_dac_ta.json`, `assets/the_gioi_mau.json`, `assets/tram_mau_SanhChinh.json`). `kiem_prompt.py` đã gọi kiem_khung; chạy `kiem_goc_may.py` và `kiem_noi_clip.py` trước khi giao.
- `scripts/nhap_kich_ban.py --xlsx FILE --tap N [--write]`: nhập kịch bản tập (xem Bước 1). `scripts/kb_tap_reader.py` là bản sao bộ đọc tệp tập của skill kịch bản (giữ đồng bộ).
- `scripts/kiem_noi_clip.py --xlsx FILE`: kiểm nối clip (End state clip trước so với START STATE clip sau: vị trí lệch quá 0,35 m, tên, đồ vật).
- `scripts/kiem_nhip.py --xlsx FILE`: kiểm nhịp tập (shot trung bình, cú cắt mỗi 10 giây, phần trăm thoại, shot dài nhất, khối steady và quick, chữ giữ, giọng thấp). Ngưỡng là giả thuyết. `--target` chỉ dùng khi người dùng tự đặt giới hạn độ dài.
- `scripts/kiem_prompt.py`: kiểm prompt (ký tự, từ cấm, mốc cắt, khối bắt buộc, End state, thoại, orbit trong phòng kín). Tham số `--at-rule none|references` theo luật @, `--space`, `--lighting`, `--last-clip close|wide` (kèm `--clip TnC..`). Mã cảnh báo: W01 độ dài, W03 từ khóa kiểm duyệt, W04 shot cuối không rộng, W05 có shot 0, W06 thiếu In frame, W07 chữ làm dừng, W08 thứ trong khung chưa có trạng thái, W09 còn tọa độ camera, W10 hành động không có phản ứng, W11 kết tập (--last-clip: kiểu A cận mặt, kiểu B góc rộng sau cận mặt). Cảnh báo theo từ khóa có thể báo thừa.
- `scripts/bo_cuc.py`: từ tọa độ tính trái phải, trong khung hay không, và tường nằm sau chủ thể.

## Cách giao tiếp
- Mỗi lần giao file: 3 đến 5 dòng nói đã thêm gì, chờ người dùng làm gì, cảnh báo nếu có. Không dán lại cả file.
- **Sửa prompt: chọn một trong hai cách, không làm cả hai.** Sửa trong file xlsx thì chỉ giao file mới và nói ngắn đã đổi gì, không dán prompt ra chat. Đưa prompt ra chat thì chưa sửa file. Khi người dùng nhờ sửa clip mà chưa nói rõ, hỏi một câu "sửa trong file xlsx hay đưa prompt ra chat?", mặc định là sửa trong file. Sau khi đưa prompt ra chat, hỏi lại có ghi vào file không.
- Hỏi tối đa một câu mỗi lượt khi có thể; chỗ nào có mặc định hợp lý thì nêu mặc định để người dùng chỉ cần nói "mặc định".
- Nhận lỗi thẳng khi prompt của mình gây lỗi, giải thích nguyên nhân bằng bằng chứng nhìn thấy (khung hình, mốc giây), và nói rõ phần nào là suy đoán.

## Thuật ngữ
- **Trạm máy**: ảnh địa điểm dùng làm góc nhìn của shot (ví dụ `SanhChinhTrai`). Bảng trạm có tọa độ máy và điểm nhìn, chỉ để tính.
- **Bộ ba của shot**: (người chính, cỡ cảnh, trạm). **Đuôi tham chiếu**: 1 giây cuối clip (wide, tĩnh, không sự kiện truyện, bị cắt ở hậu kỳ), khung cuối của nó là ảnh đầu cho clip nối.
- **Khung cuối thật**: khung hình cuối của video đã dựng (không phải kế hoạch); lưu ở tab Khung cuối thật và Sổ chuẩn.
- **Ảnh đầu**: ảnh last frame clip trước đính kèm vào clip sau (`@KhungCuoi<Clip>`).
- **Trái, phải**: theo thân người. Kịch bản viết T (trái), P (phải); prompt viết LEFT, RIGHT.
