---
name: "dung-phim-seedance-ver-20"
description: "[Ver 20] Dựng phim ngắn dọc 9:16 bằng AI (Seedance trên Dreamnia) từ kịch bản CÓ SẴN do phần mềm khác viết (ví dụ Dreamina). Nhận kịch bản cả bộ, hồ sơ nhân vật, tóm tắt tập, thông tin chung (dán hoặc đính kèm .docx, .txt; Trung, Anh hoặc pha trộn), lập báo cáo đầu vào, rồi trả một file xlsx: prompt ảnh tham chiếu, giọng ElevenLabs, chữ trên hình, prompt video 4-15 giây (thoại nguyên văn, đuôi tham chiếu 1 giây), chia thời lượng tập, kiểm prompt (ERROR hoặc ĐẠT), bộ kiểm bối cảnh (biến thể ánh sáng, hiện trạng, cách xếp đồ; Sổ bối cảnh, Sổ đồ vật, LAYOUT LOCK), truy vết từng dòng kịch bản đến video (Điểm mơ hồ, beat, Phiếu đối chiếu), sửa clip lỗi, Sổ chuẩn, phiếu vá. Chat mới đính kèm xlsx và nói làm tiếp để làm tập kế. Dùng khi gửi kịch bản phim ngắn, Character bio, xlsx cũ, ảnh duyệt, video clip, báo clip lỗi, hoặc nhắc Seedance, Dreamnia, ElevenLabs, shot list, short drama. Không dùng để viết kịch bản."
---

# Dựng phim Seedance (Dreamnia), ver 20

Biến **kịch bản có sẵn** (do phần mềm khác viết) thành: prompt ảnh tham chiếu, mô tả giọng, và prompt video cho từng clip, tất cả nằm trong **một file xlsx**. Một skill duy nhất: không còn skill viết kịch bản. Kịch bản là **nguồn chuẩn**, video diễn ra **đúng như kịch bản**; skill này không viết lại, không rút gọn, không nhẹ hóa kịch bản.

Dùng được cho **nhiều dự án**: không có tên, số tập, địa điểm nào viết cứng; mọi dữ liệu lấy từ đầu vào của từng dự án.

## Đọc trước
**1. Độ tin cậy.** Mỗi quy tắc thuộc một loại, phải nói đúng loại khi giải thích:
- *đã chạy được* (khung 12 khối, thoại cận mặt, clip 5 shot, đuôi tham chiếu 1 giây, ghi ảnh địa điểm thay hướng nhìn ở một shot);
- *đang thử* (mọi thứ ghi "ver 14" hoặc "ver 15" (sheet nhân vật theo ảnh mẫu: cận mặt lớn trái, ba toàn thân cắt ở cổ giữa nền trống): bỏ trần 5 shot, đuôi cho mọi clip kể cả cuối tập, vẽ chữ trên hình, thoại dài tách shot, V.O. và thoại qua điện thoại do Dreamina làm, **ver 17:** mật độ thoại tối thiểu 2,0 từ mỗi giây truyện (ver 20; 1,8 ở ver 17, 2,5 ở ver 18; đo từ hai phim mẫu, ngưỡng trong `assets/nguong.json`), bảng chia thời lượng tập, tab ẩn Đặc tả, kiểm vị trí bám kịch bản K17 đến K20; **ver 20:** Sổ trạng thái và kiểm nhân quả C01 đến C12, ngưỡng mật độ thoại 2,0 (xem `references/nhan-qua.md`; [GIẢ THUYẾT] đến khi có video đối chiếu); **ver 18:** biến thể bối cảnh, Sổ bối cảnh và Sổ đồ vật, khối LAYOUT LOCK, kiểm B01 đến B07 và T01 đến T07, Phiếu đối chiếu; hiệu lực LAYOUT LOCK và ảnh Master kèm theo là [CHƯA KIỂM CHỨNG]; mọi ngưỡng là giả thuyết đến khi có thêm mẫu);
- *tài liệu do người dùng cung cấp, chưa kiểm chứng* (quy tắc location Seedance, anti-plastic): dùng đúng như tài liệu, kết quả lỗi thì báo và ghi Nhật ký. Chi tiết: `references/nhat-ky-thu-nghiem.md`. Nhãn `[ĐỀ XUẤT]`, `[SUY LUẬN]`, `[CHƯA KIỂM CHỨNG]` cho điều mình tự thêm.

**2. Quy ước chung** (người dùng đã chốt)
- Trả lời tiếng Việt. Prompt gửi Dreamnia **tiếng Anh**. Nhãn xlsx tiếng Việt, prompt trong xlsx tiếng Anh. Khi đưa prompt, luôn đưa **bản đầy đủ**; "đưa đúng prompt" thì chỉ prompt trong khối code.
- **Thoại nguyên văn** kịch bản (không cắt, không sửa); lời dài tách qua nhiều shot hoặc clip. **Biểu cảm, hành động, body language khớp lời thoại và kịch bản.** Xem `references/thoai-va-chu.md`.
- **Không có luật nội dung chặn trước** (chạm người, số tuổi, từ nhạy cảm, độ dài lời thoại): viết đúng kịch bản; clip bị Dreamnia chặn thì mới dùng bản nhẹ (`references/kiem-duyet.md`), ghi Nhật ký.
- **Chữ trên hình** (tin nhắn, giấy tờ, bảng cửa, thẻ thời gian): để Dreamnia vẽ đúng nguyên văn kịch bản, qua khối `ON-SCREEN TEXT` và bảng Chữ trên hình.
- **V.O., thoại qua điện thoại, thoại ngoài khung:** Dreamina làm được. Chốt kênh từng dòng (THIET_BI, NGOAI_KHUNG, NOI_TAM). **Giữ ElevenLabs:** mọi người có thoại, kể cả người chỉ có giọng, đều có giọng; người chỉ có giọng không cần ảnh nhân vật.
- **Số shot mỗi clip bám kịch bản** (không còn trần 5 shot). Clip 4 đến 15 giây theo nhịp kịch bản (short drama: gần như cảnh nào cũng có thoại; cảnh không thoại vẫn có máy chuyển và sự việc đang diễn ra; chữ hiện trên màn hình nên không cần SRT), không ưu tiên 15 giây, không cắt chuỗi nhân quả. Chi tiết: `references/nhip.md`.
- **Chỉ có ERROR hoặc ĐẠT** (giống duyệt ảnh): không còn WARN hay INFO. Điều gì đáng ghi mà chưa chắc là lỗi thì ghi vào cột "Rủi ro còn mở" của tab prompt video, không để script báo.
- **Vị trí nhân vật bám kịch bản, không ép vô lý:** mỗi vị trí trong In frame có `nguon` (mã dòng kịch bản, khung cuối clip trước, hoặc "de-xuat-toi-thieu" kèm ghi trong Phản biện); đuôi chỉ kế thừa trạng thái cuối của các shot kể chuyện; hai người chỉ cùng ô khi kịch bản cho họ đứng sát nhau (ghi quan hệ "beside", "behind"); không ghi tọa độ vào prompt. Chỗ kịch bản mâu thuẫn hoặc không nói: chọn tối thiểu, ghi Phản biện, **không để mô hình tự chọn**. Giới hạn prompt **15.000 ký tự**, mục tiêu ≤ 14.500.
- **Nối clip:** mọi clip có clip sau cùng cảnh kết bằng **đuôi tham chiếu 1 giây** (0,8 đến 1,5 giây, ERROR nếu ngoài khoảng) (wide, tĩnh, không thoại, đủ người và vật clip sau cần; bạn cắt ở hậu kỳ). Khung cuối của đuôi làm ảnh đầu cho clip sau **chỉ để tham khảo** vị trí; **shot 1 clip sau khác shot kể chuyện cuối của clip trước (ngay trước đuôi) cả trạm lẫn cỡ cảnh**, và nên khác cả khung đuôi; không có shot 0.
- Tên asset: CamelCase không dấu, không khoảng trắng, đúng bằng tên file. **Luật @ (ver 16):** trong khối REFERENCES của prompt video, mọi dòng tham chiếu (nhân vật, đạo cụ, địa điểm, giọng, khung cuối) **bắt buộc có @ trước tên asset**; ngoài khối REFERENCES không dùng @. Tên file ảnh và cột Tên asset trong xlsx không có @. Trái, phải theo thân người (prompt viết LEFT, RIGHT).
- **Bối cảnh bám kịch bản (ver 18):** "bối cảnh" là **biến thể** (địa điểm x giờ và nguồn sáng x hiện trạng x cách xếp đồ), mỗi biến thể một bộ ảnh và một dòng Lighting; yếu tố nhìn thấy được đổi thì tách biến thể (`references/bo-canh.md`). Mỗi clip dùng đúng một biến thể; đồ vật quan trọng nằm trong Sổ đồ vật (mặt tiếp cận, vật duy nhất, trạng thái theo clip, nguồn); vật hay tư thế **không có nguồn trong kịch bản, hồ sơ hay ảnh đã duyệt không vào prompt** trừ khi là `DE-XUAT` đã được duyệt.
- **Truy vết (ver 18):** mỗi dòng kịch bản tìm được chỗ trong sổ, prompt và video (`references/truy-vet-kich-ban.md`). Chỗ kịch bản mơ hồ là **Điểm mơ hồ** có cách hiểu tối thiểu, người dùng duyệt trước khi viết prompt cảnh đó; mình **không tự chọn ngầm**. Khi mâu thuẫn: sự kiện và hành động theo kịch bản, hình dáng và bố cục theo ảnh đã duyệt, hai bên mâu thuẫn nhau thì hỏi.
- Ngoại hình nhân vật theo hồ sơ; thiếu thì đề xuất nét cụ thể (thị trường mặc định châu Âu và châu Mỹ, đa dạng, hợp bối cảnh) và nói rõ là đề xuất. Tuổi ghi được.
- Không nghe được audio: không duyệt giọng. Không tự bịa chỗ thiếu thông tin ảnh hưởng cốt truyện: hỏi. Hỏi tối đa một câu mỗi lượt; chỗ có mặc định thì nêu mặc định để người dùng chỉ cần nói "mặc định".

## Flow (mỗi bước có cổng duyệt)
Người dùng có thể vào ở bất kỳ bước nào (gửi xlsx cũ, gửi ảnh, báo lỗi). Đọc xlsx cũ bằng `python scripts/xlsx_tools.py show FILE` và đọc tab Nhật ký (đoạn bàn giao) để biết đang ở đâu. **Chat mới nhận xlsx và "làm tiếp": đọc file, xác định tập tiếp theo và làm, không hỏi lại những điều đã có trong file** (Báo cáo đầu vào, Thuật ngữ, Thông tin cố định).

**Bước 0. Nhận đầu vào.** Người dùng **dán** (hoặc đính kèm) kịch bản cả bộ, rồi hồ sơ nhân vật, tóm tắt tập, thông tin chung (chỉ kịch bản là bắt buộc). Lưu mỗi khối ra file, tách khối dán lẫn bằng `doc_kich_ban.py split`. Chi tiết: `references/dau-vao.md`.

**Bước 1. Báo cáo đầu vào.** `python scripts/doc_kich_ban.py report --script ... [--bio --outline --overview] --out bao_cao.json`. Đọc ngữ cảnh các cờ (TEN, CHU, DIA, KENH, CAST), chốt kênh thoại từng dòng có tag, đặt tên nhân vật chưa có tên, lập bảng thuật ngữ. Lập danh sách **CẦN XÁC NHẬN** có mặc định (`dau-vao.md` mục 4). **Cổng 1:** người dùng duyệt ("mặc định" là áp dụng cả bảng).

**Bước 1.5. Dò bối cảnh và truy vết từ kịch bản (ver 18, cổng duyệt trước khi tạo ảnh).** Đọc `references/bo-canh.md` và `truy-vet-kich-ban.md`. Với từng cảnh trong phạm vi (cả bộ ở lần đầu, từng tập ở lần sau) liệt kê: địa điểm, giờ và nguồn sáng, hiện trạng, đồ vật được nhắc, hành động cần hình học (đứng hai bên bàn, qua cửa, đập phá), thay đổi trạng thái trong cảnh, người vào ra, con số, trang phục và đồ mang theo, **chỗ mơ hồ hoặc mâu thuẫn**. Lập (bằng `so_bo_canh.py add`): **Sổ bối cảnh** (mỗi biến thể một dòng, lý do tách), **Sổ đồ vật**, **Điểm mơ hồ** (mỗi điểm kèm cách hiểu tối thiểu), và nháp **Sổ hành động, Sổ nhân vật cảnh, Số liệu, Hiện diện**. Đưa người dùng **Danh mục bối cảnh**: số biến thể, số ảnh, lý do tách, danh sách Điểm mơ hồ. Kịch bản cần chỗ đứng mà bố cục không cho (B02): đề xuất tách biến thể bố cục hoặc hỏi. **Cổng 1.5:** người dùng duyệt ("mặc định" áp dụng cả bảng); `kiem_truy_vet.py --pre --scene ...` phải ĐẠT trước khi viết prompt cảnh.

**Bước 2. Danh sách tài sản và file lượt 1.** Đọc `references/anh.md`, `giong.md`, `chong-nhua.md`, `anh-dia-diem.md`, `anh-dao-cu.md`.
1. Quyết định làm ảnh cho tài sản nào (ngưỡng "từ 2 lần xuất hiện"; đạo cụ có chữ hoặc then chốt thì ngay từ lần đầu), ranh giới trang phục và đạo cụ, nhóm đông người.
2. Địa điểm **theo biến thể đã duyệt ở Bước 1.5**: mỗi biến thể có loại không gian, số ảnh theo bảng Seedance, khối mô tả dùng chung, dòng Lighting riêng (cột Lighting của Sổ bối cảnh). Bố cục suy từ △ và Sổ đồ vật rồi chốt qua ảnh. Biến thể chỉ khác ánh sáng hoặc vài vật: đính kèm Master gốc và đổi đúng một câu.
3. Prompt ảnh cho từng tài sản (đạo cụ có chữ: chép chữ nguyên văn) và mô tả giọng cho từng người có thoại (kể cả người chỉ có giọng).
4. Tạo file: `xlsx_tools.py init`, `add-source` (4 khối nguyên văn), `add-parsed`, `add-onscreen`, `set-glossary`, `add-report`, `add-images --episode 1`, `add-voices`, `set-fixed`, `set-status`, `apply-visibility`. Nhân vật và đạo cụ tạo ở tập đầu tiên cần đến; địa điểm tạo **trọn bộ** ngay lần đầu xuất hiện.
5. Giao file **hai lượt cho tập 1**: lượt 1 chỉ có tab Ảnh, Voice, Chữ trên hình, Báo cáo đầu vào, Thông tin cố định, Nhật ký (tab nguồn ẩn). Chưa có tab video.

**Bước 3. Duyệt ảnh (cổng).** Người dùng tạo ảnh (ChatGPT) và gửi (tối đa 10 ảnh mỗi lượt). Duyệt theo `anh.md` mục 7: một bảng, mỗi ảnh một dòng, **Đã duyệt** hoặc **Cần tạo lại** (kèm prompt sửa một thứ). Cập nhật file (`new-version`, `update-image`, `set-fixed` cho dữ liệu ghi từ ảnh). Lặp đến khi duyệt hết ảnh của tập mới sang bước 5. Quy tắc "ảnh là chuẩn". **Ver 18:** ảnh bối cảnh duyệt thêm bằng bảng **đối chiếu chéo các góc** của cùng biến thể (đếm vật cố định, vị trí tương đối, quan hệ với tường: bàn sát tường hay không), rồi chốt "Bố cục khóa": sửa Sổ bối cảnh và Sổ đồ vật theo ảnh (ảnh là chuẩn), đặt `Ảnh đã duyệt` = `Đã duyệt` khi đủ bộ ảnh của biến thể (`bo-canh.md` mục 7).

**Bước 4. Giọng.** Người dùng tạo audio trên ElevenLabs, đặt tên `<Ten>Voice`, đánh dấu "Đã tạo" (`set-voice`). Không duyệt giọng.

**Bước 5. Chia clip, shot list và viết prompt video tập N.** Chỉ làm khi ảnh của tập đã duyệt. Đọc `khung-prompt-video.md`, `camera.md`, `phan-ung.md`, `nhip.md`, `ket-tap.md`, `thoai-va-chu.md`, `luat-hien-hanh.md`, `chong-nhua.md`, `phan-bien.md`, `dien-xuat.md`.
-1. **Điều kiện vào bước:** ảnh của tập đã duyệt, Cổng 1.5 đã qua (`kiem_truy_vet.py --pre --scene ...` ĐẠT), mọi cảnh của tập có biến thể trong Sổ bối cảnh.
0. **Chia thời lượng tập (cổng):** `python scripts/doc_kich_ban.py plan bao_cao.json N` in bảng: mỗi clip gồm cảnh nào, mã dòng nào, thời lượng truyện ước lượng, đuôi, từ mỗi giây. Mô hình thời gian rút từ phim mẫu (thoại 0,314 s mỗi từ + 0,478 s mỗi câu; hành động 1,2 đến 3 s). Đưa bảng cho người dùng; "mặc định" là áp dụng. Clip có mật độ thoại dưới 2,5 từ/giây thì gộp thêm beat hoặc rút ngắn, trừ clip không thoại có chủ đích (khai trong `mien_mat_do_clip` của `assets/nguong.json`).
1. `python scripts/doc_kich_ban.py episode bao_cao.json N`: in tập N có mã dòng. Chia thành clip theo bảng đã duyệt, **shot bám các dòng △ và thoại**; mỗi dòng thoại và mỗi động tác kịch bản đều có chỗ trong shot. Không cắt chuỗi nhân quả. Nhịp: shot trung bình khoảng 3 s, thoại cắt vào ngay (câu đầu trước 1,5 s), lặng không quá 3 s mà không có máy chuyển hoặc sự việc.
2. Mỗi shot chọn **cỡ cảnh, góc máy, chuyển động** theo `camera.md`; shot phản ứng theo `phan-ung.md`. Thoại mặc định cận mặt người nói góc 3/4; thoại dài tách shot. Clip nối sau **kết bằng đuôi** (khoảnh khắc cuối cảnh nằm ở shot kể chuyện ngay trước đuôi); clip cuối cảnh đổi địa điểm hoặc giờ và clip cuối phim không có đuôi (cột Nối tiếp của Kịch bản tách, bảng Chuyển tập).
3. Lập bố cục bằng `bo_cuc.py` (tọa độ chỉ để tính, không ghi vào prompt) **từ Sổ đồ vật** (hộp và mặt tiếp cận): người chỉ đứng ở mặt tiếp cận, ngoài vùng cấm. Mỗi shot ghi ảnh địa điểm dùng, `In frame:` đủ mọi thứ trong khung và trạng thái. Đặc tả clip có `bien_the`; vật và tư thế phải có nguồn (Sổ đồ vật, Sổ nhân vật cảnh); gán **Clip và Shot cho từng beat** của Sổ hành động (`so_bo_canh.py set`).
4. Cột **Phản biện** theo `phan-bien.md` (vật lý, logic, nhân quả, luật thế giới, cầu nối và tầm với, phản ứng, khung hình, nối clip, nhịp, đuôi và nguyên văn, kiểm duyệt). Có vấn đề ảnh hưởng cốt truyện thì hỏi trước.
5. Viết prompt theo khung 12 khối (`sinh_prompt.py` dựng sẵn các khối lặp; thêm `text_on_screen` cho chữ trên hình). START STATE: người đang làm dở một việc có lý do; clip đã chạy thì lấy từ **khung cuối thật**.
6. `xlsx_tools.py add-video --episode N`, `recalc.py`, rồi kiểm: `kiem_prompt.py --xlsx` (thêm `--last-clip none --clip TnC..` cho clip không đuôi), `kiem_noi_clip.py --xlsx`, `kiem_nhip.py --xlsx`, **`so_thoai.py --xlsx --tap N [--complete]`** (thoại và chữ trên hình nguyên văn). Sửa đến 0 lỗi (mọi mức đều là ERROR). `sinh_prompt.py` đã tự chạy kiem_khung, kiem_prompt và kiem_nhip; đặc tả được ghi vào tab ẩn Đặc tả để `kiem_noi_clip.py` so vị trí giữa các clip.
7. Chạy thêm **`kiem_bo_canh.py --xlsx`** (B01 đến B07) và **`kiem_truy_vet.py --xlsx --tap N --complete`** (T01 đến T06; T07 chỉ sau khi chạy video). Sửa đến 0 lỗi; ERROR của sổ sửa **sổ hoặc hỏi người dùng**, không sửa prompt cho qua kiểm. Chi tiết: `bo-canh.md`, `truy-vet-kich-ban.md`.
7b. **Nhân quả (ver 20):** lập **Sổ trạng thái** (`so_bo_canh.py add --tab trang-thai`): mỗi người vào, rời, ra ngoài khung, đi chỗ khác, đổi tư thế, mỗi vật đổi tay hoặc trạng thái, mỗi phản ứng và tiếng động có một dòng (tác nhân, nguyên nhân, nguồn, từ khóa EN có trong đoạn Shot). Chạy **`kiem_nhan_qua.py --xlsx`** (C01 đến C12), sửa đến 0 lỗi; chỗ kịch bản không nói nguyên nhân thì `de-xuat-toi-thieu` và nêu mã sự kiện ở Phản biện. Chi tiết: `references/nhan-qua.md`.
8. Tạo tab **Phiếu vá T{N+1}** (`add-next-request --episode N+1`), khối 1 và 2 ở Nháp (`phieu-va.md`).
9. Giao file mới (`new-version` trước): 3 đến 5 dòng nói đã thêm gì, chờ gì, rủi ro còn mở.

**Bước 6. Chạy và sửa (cổng).** Người dùng chạy trên Dreamnia và báo clip lỗi hoặc gửi video. Xem video theo `xem-video.md` (thời lượng, đối chiếu từng shot kể cả thứ tự trái sang phải, mô tả **khung cuối thật**; `python scripts/do_video.py VIDEO` đo số cú cắt, độ dài shot, đoạn lặng). Lỗi vị trí: phân loại do prompt mâu thuẫn hay do mô hình tự chọn. Lỗi hình ảnh: bảng "triệu chứng, khối cần đổi" (`khung-prompt-video.md` mục 8), đổi **một** khối, đưa prompt đầy đủ, `set-clip`, `add-log`. Lỗi chữ trên hình: `thoai-va-chu.md` mục 4. Bị chặn: `kiem-duyet.md` mục 4 và 5. **Ver 18:** lập **Phiếu đối chiếu** từng dòng kịch bản A, D, C với video (Khớp, Lệch, Thiếu, Thừa; phân loại lỗi Sổ, Ảnh, Prompt, Mô hình) và bảng đối chiếu bối cảnh (vị trí vật và người so với Sổ đồ vật) theo `xem-video.md` mục 4; `kiem_truy_vet.py --xlsx --tap N --audit` kiểm Phiếu đầy đủ. Lỗi bối cảnh do mô hình tự đổi: ghi Nhật ký, thử LAYOUT LOCK hoặc Master kèm theo, **không** tự sửa sổ cho khớp video trừ khi người dùng duyệt (Sổ chuẩn).

**Bước 7. Sổ chuẩn, phiếu vá, tập tiếp theo.** Khi tập N chạy xong và feedback xong: `add-canon`, `add-frame` (khung cuối thật), cập nhật Phiếu vá T{N+1} (`set-next-request`); khối Đã chốt khi người dùng duyệt (`phieu-va.md`). Tập N+1 cần ảnh mới thì thêm một đoạn riêng dưới tab Ảnh (`add-images --episode N+1`), duyệt xong mới viết tab video; không cần ảnh mới thì giao một lượt.

**Bước 8. Bàn giao.** Cập nhật khối "Tình hình hiện tại" của tab Nhật ký sau mỗi lần giao (`set-status`): đã xong, đang chờ, việc tiếp theo, đoạn bàn giao sang chat mới (`xlsx-cau-truc.md` mục 5).

## Đọc file nào khi nào
| Việc | Đọc |
|---|---|
| Nhận đầu vào, báo cáo, CẦN XÁC NHẬN, dịch hành động, suy ra tài sản | `references/dau-vao.md` |
| Thoại nguyên văn, kênh V.O./PHONE/O.S., chữ trên hình, thẻ thời gian | `references/thoai-va-chu.md` |
| Danh sách tài sản, prompt ảnh nhân vật, bộ ảnh địa điểm, duyệt ảnh | `references/anh.md`, `anh-dia-diem.md`, `anh-dao-cu.md` |
| Bối cảnh theo biến thể, Sổ bối cảnh, Sổ đồ vật, LAYOUT LOCK, mặt tiếp cận (ver 18) | `references/bo-canh.md` |
| Điểm mơ hồ, beat hành động, nguồn vật, số liệu, hiện diện, Phiếu đối chiếu (ver 18) | `references/truy-vet-kich-ban.md` |
| Mô tả giọng, audio | `references/giong.md` |
| Từ cấm kỹ thuật, dòng Lighting, dòng Materials | `references/chong-nhua.md` |
| Cỡ cảnh, góc máy, chuyển động, đặt máy | `references/camera.md` |
| Phản ứng qua lại, chọn shot cho phản ứng | `references/phan-ung.md` |
| Nhịp phim, mật độ thoại, chia thời lượng tập | `references/nhip.md` |
| Đuôi tham chiếu, kết cảnh và kết tập | `references/ket-tap.md` |
| Khung hình, tay trái phải, thời gian chết, ngân sách ký tự | `references/khung-hinh.md` |
| Viết prompt video, ảnh đầu clip 2+, sửa clip lỗi | `references/khung-prompt-video.md`, `khung-prompt-video-mau.md` |
| Luật cứng hiện hành và bảng mã ERROR | `references/luat-hien-hanh.md` |
| Đổi gì từ ver 16 sang 17 | `references/CHANGELOG-16-17.md` |
| Đổi gì từ ver 17 sang 18 | `references/CHANGELOG-17-18.md` |
| Nhân quả vị trí, trạng thái, vật, thời gian, tiếng động; Sổ trạng thái (ver 20) | `references/nhan-qua.md` |
| Đổi gì từ ver 18 sang 20 | `references/CHANGELOG-18-20.md` |
| Kiểm kịch bản, cột Phản biện | `references/phan-bien.md` |
| Diễn xuất toàn thân | `references/dien-xuat.md` |
| Xem video người dùng gửi | `references/xem-video.md` |
| Kiểm duyệt nền tảng, bản nhẹ khi bị chặn | `references/kiem-duyet.md` |
| Cột và lệnh xlsx, bàn giao | `references/xlsx-cau-truc.md` |
| Sổ chuẩn, phiếu vá tập sau | `references/phieu-va.md` |
| Cái gì đã thử, kết quả | `references/nhat-ky-thu-nghiem.md` |
| Prompt mặc định gửi Dreamina, ví dụ prompt | `assets/prompt_dreamina.md`, `assets/vi_du_clip.txt` |

## Script (chạy `-h` để xem tham số; chạy `tests/*.py` để thử)
- `scripts/doc_kich_ban.py`: `split`, `parse`, `report`, `episode`, `plan` (bảng chia thời lượng), `rows`, `onscreen`. Đọc kịch bản Trung, Anh hoặc pha trộn, tách cảnh, thoại, thẻ chữ, độ liền mạch giữa cảnh và tập, cờ tự động.
- `scripts/xlsx_tools.py`: tạo và cập nhật xlsx (`init`, `add-source`, `add-parsed`, `add-onscreen`, `set-glossary`, `add-report`, `set-report`, `add-images`, `update-image`, `add-voices`, `set-voice`, `set-fixed`, `set-status`, `add-log`, `add-video`, `set-clip`, `add-next-request` (Phiếu vá), `set-next-request`, `add-canon`, `add-presence`, `add-frame`, `set-stations`, `apply-visibility`, `mark-canon-known`, `new-version`, `show`). Đọc `/mnt/skills/public/xlsx/SKILL.md` trước khi thao tác file, chạy `recalc.py` sau khi thêm tab video.
- **Ver 18:** `scripts/so_bo_canh.py` (ghi và sửa các tab Sổ bối cảnh, Sổ đồ vật, Sổ hành động, Sổ nhân vật cảnh, Số liệu, Hiện diện, Điểm mơ hồ, Phiếu đối chiếu), `scripts/kiem_bo_canh.py` (B01 đến B07), `scripts/kiem_truy_vet.py` (T01 đến T07; `--pre --scene` là cổng trước prompt), `scripts/layout_lock.py` (dựng khối LAYOUT LOCK), thư viện `scripts/bo_canh_lib.py`.
- `scripts/so_thoai.py`: thoại và chữ trên hình trong prompt phải nguyên văn so với Kịch bản tách và bảng Chữ trên hình.
- Kiểm (mọi mức ERROR, mã trong `references/luat-hien-hanh.md`): `kiem_bo_canh.py` (B01 đến B07), `kiem_nhan_qua.py` (C01 đến C12, ver 20), `kiem_truy_vet.py` (T01 đến T07), `kiem_prompt.py` (E01 đến E25), `kiem_khung.py` (K00 đến K19), `kiem_nhip.py` (N01 đến N04, ngưỡng ở `assets/nguong.json`), `kiem_noi_clip.py` (nối clip theo tab Đặc tả), `so_thoai.py`.
- `scripts/sinh_prompt.py` (đặc tả JSON thành prompt; tự tính bên khung, tự thêm "Left to right", đuôi chỉ kế thừa, sổ sự kiện K13 K14, nguồn vị trí K20), `bo_cuc.py`, `tram_may.py` (tọa độ chỉ để tính), `do_video.py` (đo nhịp video thật).
- `tests/*.py`: chạy sau mỗi lần sửa script (`chay_thu_khung.py` và `chay_thu_bo_canh.py` có ca thật T1C01 bản v11 làm hồi quy).

## Cách giao tiếp
- Mỗi lần giao file: 3 đến 5 dòng nói đã thêm gì, chờ người dùng làm gì, rủi ro còn mở nếu có. Không dán lại cả file.
- **Sửa prompt: chọn một trong hai cách, không làm cả hai.** Sửa trong xlsx thì chỉ giao file mới và nói ngắn đã đổi gì; đưa prompt ra chat thì chưa sửa file, rồi hỏi có ghi vào file không. Người dùng chưa nói rõ: hỏi một câu "sửa trong file xlsx hay đưa prompt ra chat?", mặc định sửa trong file.
- Nhận lỗi thẳng khi prompt của mình gây lỗi, giải thích bằng bằng chứng nhìn thấy (khung hình, mốc giây), nói rõ phần nào là suy đoán.
- Không nhắc "luật" khi người dùng đã bỏ luật đó; chỉ nêu lỗi kỹ thuật khi script bắt được.

## Thuật ngữ
- **Trạm máy**: ảnh địa điểm dùng làm góc nhìn của shot (ví dụ `SanhChinhTrai`). Bảng trạm chỉ để tính.
- **Đuôi tham chiếu**: 1 giây cuối clip (wide, tĩnh, không sự kiện truyện, không thoại, bị cắt ở hậu kỳ), khung cuối của nó là ảnh đầu tham khảo cho clip nối.
- **Khung cuối thật**: khung hình cuối của video đã dựng (không phải kế hoạch); lưu ở tab Khung cuối thật và Sổ chuẩn.
- **Ảnh đầu**: ảnh last frame clip trước đính kèm vào clip sau (`@KhungCuoi<Clip>`).
- **Kênh thoại**: THIET_BI (qua thiết bị, người nói không hiện hình), NGOAI_KHUNG, NOI_TAM (V.O.).
- **Phiếu vá**: tab liệt kê chỗ video thật lệch kịch bản và dòng tập sau cần vá.
- **Biến thể bối cảnh**: một địa điểm ở một giờ và nguồn sáng, hiện trạng và cách xếp đồ cụ thể; có bộ ảnh và dòng Lighting riêng; một dòng trong Sổ bối cảnh.
- **Mặt tiếp cận**: phía của một nội thất mà người đứng được (bàn sát tường chỉ có mặt phía phòng); Sổ đồ vật ghi, B02 và B03 kiểm.
- **LAYOUT LOCK**: khối trong prompt nói bằng chữ quan hệ vị trí của nội thất và vật duy nhất, không tọa độ ([CHƯA KIỂM CHỨNG]).
- **Điểm mơ hồ**: chỗ kịch bản không nói rõ hoặc mâu thuẫn, có cách hiểu tối thiểu, người dùng duyệt trước khi viết prompt.
- **Beat**: bước hành động nhỏ nhất của một dòng kịch bản (ai, làm gì, vật nào, tay nào, kết quả), gán vào một shot.
- **Phiếu đối chiếu**: sau khi chạy, mỗi dòng kịch bản ghi Khớp, Lệch, Thiếu hoặc Thừa so với video.
