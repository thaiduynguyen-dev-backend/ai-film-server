# Đầu vào của dự án: nhận, đọc, báo cáo, bổ sung

Skill dùng cho **nhiều kịch bản khác nhau**: không có tên, số tập, địa điểm nào viết cứng. Đầu vào do phần mềm ngoài (ví dụ Dreamina) viết, người dùng **dán vào chat** hoặc đính kèm file.

## Mục lục
1. Bốn khối đầu vào
2. Nhận và lưu
3. Báo cáo đầu vào (lệnh và cách đọc)
4. CẦN XÁC NHẬN: danh sách mặc định
5. Dịch hành động sang prompt tiếng Anh
6. Suy ra tài sản và hồ sơ còn thiếu
7. Nhúng vào xlsx (để chat mới làm tiếp)

## 1. Bốn khối đầu vào
| Khối | Thường có tiêu đề | Bắt buộc |
|---|---|---|
| Kịch bản đầy đủ | `Episode N`, `EPISODE N:`, `第N集`, các cảnh `Scene N-M` hoặc `场N-M` | **có** |
| Hồ sơ nhân vật | `Character bio` | không |
| Tóm tắt từng tập | `Episode title`, `Episode outlines` | không (chỉ để tham khảo, kịch bản thắng) |
| Thông tin chung | `Episode count`, `Target audience`, `Key hook`, `Story type`, `Logline`, `Story overview` | không |
Thiếu khối nào thì làm tiếp với khối còn lại, phần thiếu mình tự bổ sung và gắn `[ĐỀ XUẤT]` (mục 6). Ngôn ngữ đầu vào tùy ý (Trung, Anh, Việt, pha trộn như hành động tiếng Trung và thoại tiếng Anh); **thoại giữ nguyên ngôn ngữ gốc, nguyên văn**.

## 2. Nhận và lưu
- Người dùng dán một khối hay nhiều khối: lưu mỗi khối ra file trong `/home/claude/duan/` (`kich_ban.txt`, `ho_so.txt`, `tom_tat_tap.txt`, `thong_tin.txt`). Dán lẫn các khối trong một lượt thì chạy `python scripts/doc_kich_ban.py split FILE --outdir /home/claude/duan` để tách theo tiêu đề; chỗ không chắc thì hỏi một câu.
- Kịch bản dài dán theo nhiều lượt: nối vào cùng một file theo thứ tự tập.
- Đính kèm file (.docx, .txt, .md): script tự đọc (`extract-text` hoặc `pandoc`).

## 3. Báo cáo đầu vào
```
python scripts/doc_kich_ban.py report --script kich_ban.txt [--bio ho_so.txt] [--outline tom_tat_tap.txt] [--overview thong_tin.txt] [--map ghep_ten.json] --out bao_cao.json
```
Nhận diện format bằng mẫu: tiêu đề tập, tiêu đề cảnh (dạng `Scene 1-1 — Địa điểm — Giờ`, `INT. ... - NIGHT` hay `场1-1` kèm dòng `夜 内 địa điểm`), dòng người có mặt (`Cast:` hoặc `出场人物：`), dòng hành động (`△`), thoại (`TÊN (tag): lời`), thẻ chữ (`【字幕：】` thẻ thời gian, `【话框字幕：】` chữ trong cảnh, `[TIME CARD: ]`, `[ON-SCREEN TEXT: ]`). Kiểu lạ không khớp: báo ở đầu báo cáo, **hỏi người dùng, không đoán**.
Báo cáo gồm: số tập, cảnh, thoại; ngôn ngữ; người có thoại và người chưa có tên riêng; địa điểm kèm cảnh dùng; bảng chữ trên hình và thẻ thời gian; **cờ tự động**:
- `TEN`: tên có trong hồ sơ mà không có trong kịch bản (kịch bản dùng tên khác), hoặc cùng một tên viết khác nhau (Silverbirch / Silver Birch);
- `CHU`: chữ trên hình giống nhau nhưng khác chữ giữa các tập (cùng một vật mang chữ);
- `DIA`: địa điểm tên gần giống (cùng nơi hay hai nơi);
- `KENH`: dòng thoại có tag V.O., PHONE, O.S. cần chốt kênh (xem `thoai-va-chu.md` mục 2);
- `CAST`: người nói không có trong dòng cast của cảnh; `TAP`: lệch số tập giữa tóm tắt và kịch bản.
- Bảng **Chuyển tập**: LIEN_TIEP = clip cuối tập cần đuôi tham chiếu; CAT = không cần.
Cờ chỉ là phát hiện bằng mẫu; mình đọc ngữ cảnh rồi quyết định, ghi vào CẦN XÁC NHẬN.

## 4. CẦN XÁC NHẬN: danh sách mặc định
Mỗi mục có mặc định; người dùng nói "mặc định" là áp dụng cả bảng. Ghi vào tab **Báo cáo đầu vào** (`add-report`), trả lời bằng `set-report`.
1. **Ghép tên hồ sơ và kịch bản** (khi cờ TEN): mặc định ghép theo vai trò (nữ chính, phản diện...), **tên trong kịch bản thắng**, tuổi và ngoại hình lấy từ hồ sơ.
2. **Địa điểm gần giống:** mặc định gộp khi cùng không gian vật lý và cảnh nối tiếp nhau; tách khi chức năng khác (ví dụ phòng khách và hành lang).
3. **Chữ lệch (cờ CHU) và tên viết khác (cờ TEN):** mặc định chuẩn hóa về dạng đầy đủ xuất hiện như chữ trên hình (không phải trích trong hành động) ở cảnh **gần cuối nhất**; ghi vào cột Chuẩn hóa của tab Chữ trên hình.
4. **Kênh thoại** từng dòng có tag: mặc định theo ngữ cảnh cảnh (thiết bị liên lạc: THIET_BI; ngoài khung cùng không gian: NGOAI_KHUNG; một mình và là suy nghĩ: NOI_TAM).
5. **Nhân vật chưa có tên** (luật sư, chuyên gia, người mua, thợ, khách): mình đặt tên asset CamelCase theo chức năng (`CommercialLawyer`, `Buyer1`...). Người chỉ có giọng (qua thiết bị) có giọng ElevenLabs, **không cần ảnh**. Nhóm đông (thợ, khách, nhân viên) làm một ảnh nhóm.
6. **Thẻ thời gian** (`The next morning`): mặc định vẽ trong video như một dòng chữ phủ ở đầu clip đầu của cảnh (xem `thoai-va-chu.md` mục 3).
7. **Phần hồ sơ thiếu** (ngoại hình nhân vật phụ, trang phục theo tập, bố cục địa điểm, phong cách hình ảnh): mình đề xuất, gắn `[ĐỀ XUẤT]`; người dùng duyệt qua ảnh ở bước ảnh.
Chỉ **một** câu hỏi mỗi lượt khi hỏi riêng; bảng này là danh sách để duyệt một lần.

## 5. Dịch hành động sang prompt tiếng Anh
- **Bám sát từng động tác và thứ tự của dòng △**, không thêm sự kiện, không bỏ động tác. Cái gì kịch bản viết (tay nào, ai nhìn ai, vật ở đâu, ai chạm vật gì) thì giữ; chỗ kịch bản không nói thì không bịa thêm, chỉ bổ sung tối thiểu để dựng được shot (vị trí, hướng nhìn) và gắn `[ĐỀ XUẤT]`.
- **Bảng thuật ngữ** (`set-glossary`): mỗi thuật ngữ gốc một cách dịch duy nhất, đồng thời là tên asset (CamelCase không dấu). Nhân vật, địa điểm, đạo cụ, chức danh đều vào bảng. Dịch lệch giữa các clip là lỗi.
- Đại từ mơ hồ (他, 她, hắn, it) giải thành tên cụ thể; không chắc thì ghi CẦN XÁC NHẬN.
- Biểu cảm, body language trong tag (`（压低声音）`, "giọng nghẹn", "siết chặt tay") giữ đúng và dùng làm cách nói và phản ứng trong shot.

## 6. Suy ra tài sản và hồ sơ còn thiếu
- **Nhân vật:** người có thoại + người trong dòng cast + người xuất hiện ở △; hồ sơ nhân vật (nếu có) cho ngoại hình, tuổi, tính cách; thiếu thì đề xuất (thị trường mặc định châu Âu và châu Mỹ, nét cụ thể, đa dạng, hợp bối cảnh).
- **Địa điểm:** từ tiêu đề cảnh; bố cục (cửa, bàn, ánh sáng) lấy từ chi tiết trong △, phần còn lại đề xuất rồi **chốt qua ảnh** (`anh-dia-diem.md`).
- **Đạo cụ:** vật được nhắc ở nhiều cảnh, vật cầm tay quan trọng, vật mang chữ (theo bảng Chữ trên hình). Ngưỡng làm ảnh: `anh.md`.
- **Trang phục:** từ hồ sơ và manh mối trong △ (ví dụ "áo sơ mi đen sờn"); giữ nhất quán trong cùng ngày, đổi khi kịch bản đổi ngày.
- **Phong cách hình ảnh:** đề xuất theo tông truyện (tóm tắt, logline): tông màu chung, ánh sáng ngày và đêm, độ tương phản. Ghi vào Thông tin cố định.

## 7. Nhúng vào xlsx
Lượt 1: `init`, `add-source` (4 khối, nguyên văn), `add-parsed` (từ `doc_kich_ban.py rows`), `add-onscreen` (từ `doc_kich_ban.py onscreen`), `set-glossary`, `add-report`, `set-fixed`. Chat mới chỉ cần đính kèm xlsx: đọc `xlsx_tools.py show`, tab Báo cáo đầu vào (đã trả lời), Thuật ngữ, Thông tin cố định, Kịch bản tách, Sổ chuẩn, Nhật ký.


> **Ver 34:** tài liệu này gốc ver 30/31. Với ver 34 áp dụng thêm: spec một nguồn (`v33-spec.md`), gói ngữ cảnh và hỏi Jenova (`v34-ngu-canh.md`, `v34-jenova.md`), xlsx ver 23 (tab Ngữ cảnh, Spec T{N}, Ghép phim, Lỗi Jenova; xem mục dưới trong `xlsx-cau-truc.md`). Khi mâu thuẫn, ver 34 thắng.
