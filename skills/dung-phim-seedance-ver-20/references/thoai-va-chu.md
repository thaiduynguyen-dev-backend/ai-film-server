# Thoại nguyên văn, kênh thoại, chữ trên hình

Người dùng chốt: **video diễn ra đúng như kịch bản**. Thoại nguyên văn; chữ trên hình vẽ đúng nguyên văn; biểu cảm và body language khớp lời thoại.

## 1. Thoại nguyên văn
- Mỗi câu trong `{ }` của prompt là **đoạn liên tiếp của đúng một dòng thoại gốc**, đúng thứ tự kịch bản. Không viết lại, không rút gọn, không sửa chính tả của kịch bản (chỉ bỏ qua khác biệt dấu nháy cong và khoảng trắng).
- Lời dài: tách qua nhiều shot trong clip (xen cận phản ứng của người nghe), hoặc sang clip kế khi vượt 15 giây. Ước lượng `[ĐỀ XUẤT]` khoảng 2,5 từ mỗi giây (`nhip.md`). Không có trần số từ mỗi lượt.
- Mã dòng: `T{tập}-{cảnh}.D{k}` (tab Kịch bản tách). Cột Thoại (EN) của tab prompt ghi `{lời} Tên`.
- Kiểm: `python scripts/so_thoai.py --xlsx FILE --tap N` (thêm `--complete` khi cả tập đã có prompt: dòng thiếu thành ERROR).
- Biểu cảm, body language, cách nói trong tag (`（压低声音）`) và trong dòng △ gần lời thoại: dùng đúng làm hành động của người nói và phản ứng của người nghe (`phan-ung.md`).

## 2. Kênh thoại (V.O., PHONE, O.S.)
Dreamina làm được V.O. và thoại qua điện thoại (người dùng xác nhận). Mỗi dòng có tag, mình đọc ngữ cảnh rồi chốt một kênh:
| Kênh | Nghĩa | Cách viết trong prompt |
|---|---|---|
| THIET_BI | qua điện thoại, loa, cuộc họp; người nói **không hiện hình** | "{Tên}'s voice comes from the phone speaker, {Tên} is not visible: {lời}" |
| NGOAI_KHUNG | cùng không gian nhưng ở ngoài khung | "{Tên}'s voice comes from off-screen (e.g. behind the door), {Tên} is not visible: {lời}" |
| NOI_TAM | độc thoại, lời dẫn của người trong cảnh | "{Tên}'s inner voice-over, lips closed: {lời}" |
- Người nói **không hiện hình** không nằm trong CAST RULES và `In frame`, không cần ảnh nhân vật; nhưng **vẫn có giọng ElevenLabs** (`giong.md`), vì khán giả nhận ra họ qua giọng. Dòng audio `@<Ten>Voice` vẫn đính kèm.
- HARD RULES khoản "chỉ người nói mới mở miệng" đổi thành: người trong khung giữ môi khép khi nghe giọng ngoài khung hoặc nội tâm.
- Tag lạ trong kịch bản (ví dụ `（vo）` do Dreamina dùng cho cả điện thoại): đừng suy theo tên tag, đọc ngữ cảnh (cảnh có điện thoại, họp, cuộc gọi) và ghi quyết định vào Báo cáo đầu vào.

## 3. Chữ trên hình
Người dùng chốt: **để Dreamina vẽ chữ đúng nguyên văn kịch bản**, không chèn hậu kỳ. Nguy cơ chữ méo `[SUY LUẬN]`: sửa ở clip lỗi (mục 4).
- **Bảng Chữ trên hình** (tab, `doc_kich_ban.py onscreen`): mã `TXT-nn`, tập, cảnh, loại (chữ trong cảnh, thẻ thời gian), vật mang chữ, nội dung nguyên văn, **Chuẩn hóa** (bản đã duyệt; prompt dùng cột này nếu có).
- Trong prompt, mỗi clip có chữ trên hình thì có khối `ON-SCREEN TEXT` sau SCENE:
```
ON-SCREEN TEXT
Render each text below exactly as written, letter by letter, in clean legible print, on the named object; no other text appears anywhere in the video.
TXT-04 | the wooden sign on the studio door | "Nora Bennett Studio"
```
  `sinh_prompt.py` dựng khối này từ `text_on_screen` trong đặc tả và đổi NEGATIVES từ "no text" thành "no text other than the ON-SCREEN TEXT above". Chữ phải **xuất hiện trong khung ở shot nào**: ghi vào `In frame` của shot đó (vật mang chữ, hướng, đủ lớn để đọc) và hành động nhìn, chạm chữ như kịch bản.
- **Thẻ thời gian** (`The next morning`): vẽ như chữ phủ ở đầu clip đầu của cảnh, mặc định "white clean sans-serif text, lower third, appears over the first 1.5 seconds of Shot 1 and fades out" `[ĐỀ XUẤT]`; nó không thuộc `In frame`. Cảnh đổi giờ thì không dùng khung cuối clip trước làm ảnh đầu (`ket-tap.md` mục 1).
- **Ảnh đạo cụ có chữ** (giấy, bảng cửa, thẻ): chép chữ nguyên văn vào prompt ảnh (`anh-dao-cu.md`).
- Kiểm: `so_thoai.py` so khối ON-SCREEN TEXT với bảng (ERROR nếu lệch chữ hoặc mã lạ; ERROR với `--complete` nếu chữ của tập chưa clip nào dùng).
- Cùng một vật mang chữ phải cùng chữ ở mọi tập: lệch thì cờ CHU trong báo cáo đầu vào và chuẩn hóa một lần.

## 4. Sửa khi chữ hoặc thoại lỗi trong video
- Chữ méo hoặc sai: sửa **một thứ** (khối ON-SCREEN TEXT hoặc câu `In frame` của vật mang chữ: đưa chữ lên vật lớn hơn, hướng thẳng, nền sáng), prompt đầy đủ, `set-clip`, `add-log`. Vẫn méo sau hai lần: báo người dùng, ghi Nhật ký; chữ do người dùng tự thêm ở hậu kỳ cho clip đó (mình chỉ giữ chỗ trống sạch trên vật).
- Thoại sai chữ hoặc giọng lệch: xem `xem-video.md`; ghi Nhật ký.
