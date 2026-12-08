> **LEGACY (ver 30):** không dùng cho ver 31 (không đuôi, không khung cuối). Xem `v31-mau-vang.md`.

# Khung prompt video (bản lean, bản gửi Dreamnia)

Prompt gửi Dreamnia viết **tiếng Anh**, dạng **lean**: khoảng 2.400 đến 4.500 ký tự (tối đa 4.500, mục tiêu 4.000; trần cứng của Dreamnia là 15.000). Bản đầy đủ 12 khối cũ chỉ còn là bản nội bộ để các cổng kiểm cũ kiểm đặc tả: `khung-prompt-video-day-du.md`. Ví dụ đạt chuẩn: `assets/vi_du_clip.txt`. Công cụ dựng: `sinh_prompt.py`; kiểm: `kiem_lean.py` (L01 đến L10, V11).

Độ tin cậy: dạng lean **đã chạy được** ở clip 2 đến 4 của ValoisHeir (khung đuôi đúng vị trí, trong khi bản 13.000 ký tự sai hai lần). Lý do mô hình bỏ qua chữ vị trí khi prompt dài vẫn là giả thuyết. Thay đổi ver 29 và 30 (câu tóm tắt, bỏ 9:16 và số giây, hiệu ứng `< >`, khối chữ trên hình) theo Dreamina Seedance 2.5 Prompt Guide, **chưa chạy thật**.

## Mục lục
1. Mẫu lean
2. Quy tắc từng phần
3. Quy tắc viết shot (liền mạch, nhân quả, thoại)
4. Clip thứ 2 trở đi và đuôi tham chiếu
5. Không gian mở
6. Chữ trên hình
7. Sửa clip lỗi: triệu chứng và phần cần đổi
8. Ngân sách ký tự

## 1. Mẫu lean
```
Live-action film look, {K-1} hard cuts, real-time speed. {Câu tóm tắt: chủ thể, bối cảnh, sự việc.} {Dòng phong cách: không gian, ánh sáng, chất liệu.}

REFERENCES
@{Ten}: {her/his} face, hairstyle and clothing exactly as in the image; ignore the background.
@{TenDaoCu}: the {vật} exactly as in the image{, đeo ở đâu nếu cần}.
@{Dia}A, @{Dia}B, @{Dia}C: the room as seen from {N} sides; each shot uses the view named in it.
@KhungCuoiT{n}C{nn}: reference for the positions and state of the characters: {trạng thái thật của khung cuối clip trước}.   (chỉ clip 2+)
@{Ten}Voice, ...: the voice(s) of {Ten}, ...

SHOTS (hard cut on the action, no pause across any cut)
Shot 1, {D} s: {cỡ cảnh} of {ai}, background: the location image {Dia}A. {Hành động theo mốc giây, thoại {…} chồng lên hành động.} {Một chuyển động máy.}
Shot 2, {D} s: ... in the view of the location image {Dia}B. ...
Shot K, 1 s, final frame, static wide shot: {đuôi tham chiếu, tả bằng lời; chỉ clip có clip sau cùng cảnh}

ON-SCREEN TEXT   (chỉ khi clip có chữ trên hình)
Render each text below exactly as written, letter by letter, in clean legible print, on the named object; no other text appears anywhere in the video.
TXT-01 | {vật mang chữ} | "{chữ nguyên văn}"

AUDIO
(No music) Faint room tone under each line. Effects: <{hiệu ứng at t s}>, <...>. Speak only the words in braces, each in its own shot, in English, in the speaker's voice. All speech is finished before {X} s; from {X} s to the end, no voice, no breath, only room tone.

CONTINUITY
{Số người, không nhân đôi, ai chạm ai, vật và phòng không đổi, chữ chỉ đúng dòng đã nêu.}
```

## 2. Quy tắc từng phần
- **Dòng mở đầu:** "Live-action film look, K hard cuts, real-time speed." rồi câu tóm tắt (`lean.summary`, ≤ 260 ký tự, L09) rồi dòng phong cách (`lean_style` của thế giới). **Không ghi 9:16 hay số giây**: tỉ lệ khung và thời lượng đặt ở cài đặt Dreamnia (theo Prompt Guide 2.5; L09 báo lỗi nếu còn).
- **REFERENCES:** thứ tự dòng = thứ tự đính kèm. **Luật @:** mọi dòng tham chiếu (nhân vật, đạo cụ, địa điểm, khung cuối, giọng) có `@` trước tên asset; **SHOTS và các phần khác không dùng @** (L07). Mỗi tham chiếu một dòng, chỉ nói lấy gì từ ảnh. Dòng nhân vật giữ "ignore the background". Vật kịch bản cho tháo, cởi, đưa, đặt, nhặt (găng, áo khoác, mũ...) có dòng @ riêng (L08). Tối đa 50 tham chiếu.
- **Dòng khung cuối clip trước:** `@KhungCuoi...: reference for the positions and state of the characters: <trạng thái thật>`. Thay cho START STATE; trạng thái lấy từ **khung cuối thật** (tab Khung cuối thật) khi clip trước đã chạy (L05, V11).
- **SHOTS:** mỗi shot một dòng "Shot n, D s:" với D **số nguyên** (L03), nêu cỡ cảnh, ảnh địa điểm dùng ("background: the location image X" hoặc "in the view of the location image X", L07), hành động có mốc giây, thoại trong `{ }`, đúng **một** chuyển động máy. Không ghi tọa độ, độ cao, hướng la bàn, ống kính.
- **ON-SCREEN TEXT:** xem mục 6.
- **AUDIO:** "(No music)"; mỗi hiệu ứng một cặp `< >`; thoại đúng nguyên văn kịch bản, mỗi câu trong shot của người nói (L04). Clip có đuôi: ghi "All speech is finished before X s" với X không muộn hơn (bắt đầu đuôi trừ 0,8 giây) (L06). Khi model nói sai ngôn ngữ hoặc cần giọng vùng, khóa `lean.dialogue_language` (ví dụ "American English", "authentic Los Angeles English") đổi câu thành "Dialogue language: X." trước dòng thoại; cách nói từng câu ghi ngay trong shot ("says in a low, cutting voice").
- **CONTINUITY:** viết tay trong `lean.cont`: số người, không nhân đôi, ai chạm ai, phòng không đổi, chữ chỉ đúng dòng đã nêu.

## 3. Quy tắc viết shot
1. **Liền mạch, không dừng.** Shot sau mở bằng hành động nối ngay shot trước, kể cả qua cú cắt. Không "freezes", "motionless", không kết shot bằng tư thế nghỉ (trừ đuôi). Sự việc đã xảy ra ở shot trước không diễn lại.
2. **Thoại chồng lên hành động**, thoại cắt vào ngay sau cú cắt (khoảng 0,1 giây), cận mặt người nói góc 3/4; người nói nhìn về đối tượng của câu nói; lời dài tách shot. Shot có thoại tối thiểu 1,5 giây.
3. **Va chạm có nguyên nhân:** nguyên nhân, tiếp xúc, phản ứng. Ghi bên tác động, bên bị tác động, kết quả.
4. **Cận mặt:** ghi người ở ngoài khung, mép khung nào ánh nhìn hướng tới, mép khung nào bàn tay vào.
5. **Tay trái phải:** ghi LEFT và RIGHT theo thân người khi tay chạm hoặc giữ vật vắt qua cú cắt.
6. **Nhịp:** shot trung bình khoảng 3 giây, shot dài hơn 3 giây có sự việc kèm mốc giây; số shot và độ dài do kịch bản quyết (`nhip.md`).
7. **Camera:** một chuyển động mỗi shot (`camera.md`); đổi trạm là đổi bên trái phải.

## 4. Clip thứ 2 trở đi và đuôi tham chiếu
1. **Dreamnia không giữ đúng ảnh tham chiếu làm first frame.** Vì vậy không có shot 0 và không mở clip sau bằng đúng khung cuối clip trước. Ảnh khung cuối chỉ để định **vị trí, tư thế, tình trạng**.
2. **Shot 1 clip sau khác khung cuối clip trước ở cả trạm lẫn cỡ cảnh** (wide, medium, close là ba lớp; `kiem_noi_clip.py`). Shot 1 mở ở thời điểm ngay sau khung đó, hành động nối liền qua cú cắt.
3. **Đuôi tham chiếu:** mọi clip có clip sau cùng cảnh kết bằng 1 giây (0,8 đến 1,5 giây) wide, tĩnh, không thoại, không sự kiện truyện, thấy đủ người và vật clip sau cần. Tả bằng lời: máy đứng phía nào nhìn hướng nào ("the camera stands on the east side of the room looking west"), trái sang phải ai, "nobody behind it" khi có vật neo. Bạn cắt đuôi ở hậu kỳ; diễn biến thật xong ở shot kể chuyện ngay trước đuôi (V11 kiểm đoạn này).
4. **Không đuôi:** clip cuối cảnh khi cảnh sau đổi địa điểm hoặc thời điểm, và clip cuối phim. Khi đổi cảnh không dùng khung cuối clip trước làm ảnh đầu.
5. Khi dựng (không nằm trong prompt): cắt thẳng trong cùng cảnh; hòa mờ ngắn khi đổi cảnh hoặc vào hồi tưởng. Gợi ý chưa thử.

## 5. Không gian mở
Dòng phong cách ghi bầu trời, thời tiết, đường chân trời thay cho "Fully enclosed room, no sky". Được dùng orbit, flycam, crane (`camera.md`). Ảnh `Tren` nói "seen exactly from above (nadir)".

## 6. Chữ trên hình
- Chỉ đúng nguyên văn trong bảng Chữ trên hình; khối ON-SCREEN TEXT nằm **giữa SHOTS và AUDIO**, mỗi dòng `mã | vật mang chữ | "chữ"`. `sinh_prompt.py` dựng khối từ `text_on_screen` của đặc tả.
- Shot có vật mang chữ nên nói rõ chữ hiện trên vật đó ("its bold white printed capitals read exactly: ...").
- `kiem_lean.py` L10 và `so_thoai.py` kiểm khối khớp đặc tả và bảng. Không có chữ thì không có khối.
- Chữ méo hoặc sai: `thoai-va-chu.md` mục 4.

## 7. Sửa clip lỗi: triệu chứng và phần cần đổi
Với lỗi hình ảnh: đổi **một** phần, đưa nguyên văn prompt lean, `set-clip`, `add-log`. Lỗi kiểm duyệt: `kiem-duyet.md` mục 4 và 5.
| Triệu chứng | Nghi do | Sửa ở |
|---|---|---|
| Khoảng dừng giữa hai hành động | Shot kết bằng tư thế nghỉ; thoại đứng trước hành động | Hành động cuối shot trước và đầu shot sau; thoại chồng hành động |
| Vai hoặc người che mặt người nói | Máy cùng phía với hành động | Shot đó: đổi ảnh địa điểm sang phía đối diện, ghi người đứng ngoài khung |
| Đồ không mong muốn sau lưng người nói | Ảnh địa điểm của shot không đúng tường | Dòng "background: the location image X" của shot; kiểm lại ảnh |
| Khung đầu clip sai hướng hoặc sai vị trí | Dòng khung cuối mơ hồ hoặc sai so với khung thật | Dòng `@KhungCuoi...` (trạng thái từ khung cuối thật) và shot 1 |
| Khung đuôi sai vị trí | Câu đuôi mâu thuẫn sự kiện shot trước | Shot cuối "final frame"; chạy lại V11 |
| Phòng mất trần, lộ trời | Ảnh bỏ mái ảnh hưởng | Dòng phong cách ("fully enclosed, no sky"), ảnh `Tren` |
| Đồ vật nhân đôi | Prompt tả thêm đồ; ảnh địa điểm thiếu | Bỏ mô tả đồ trong shot; "exactly once" ở CONTINUITY; kiểm ảnh |
| Cảnh chậm, mất nhịp | Từ chất liệu phim ("35mm film texture", bụi) trong dòng phong cách | Bỏ từ đó khỏi dòng phong cách |
| Nhân vật đổi trang phục | Ảnh nhân vật chứa đồ tháo được; dòng @ thiếu | Dòng @Tên; vật tháo được thành đạo cụ có dòng @ riêng (L08) |
| Chữ hoặc khung ô của sheet lọt vào video | Dùng ảnh sheet nhiều chữ | Dùng ảnh phối cảnh; "ignore the background" ở dòng nhân vật |
| Chữ trên hình sai hoặc méo | Khối ON-SCREEN TEXT hoặc shot vật mang chữ | `thoai-va-chu.md` mục 4 |
| Hệ quả xảy ra trước mặt (cổng đóng...) | Máy sau lưng nhân vật nhìn về ngưỡng | Trạm và ảnh địa điểm của shot đó (`camera.md` mục 6) |
| Giọng không ổn định, sai ngôn ngữ | Audio chưa giữ giọng | Dòng @Voice; `lean.dialogue_language`; ghi Nhật ký |
| Prompt bị cắt cuối | Dài quá | Bỏ câu lặp (L02: ≤ 4.500 ký tự) |
| Bị chặn "nội dung không phù hợp" | Thoại đe dọa, hành động, hình ảnh người bệnh | `kiem-duyet.md` mục 4 và 5 |

## 8. Ngân sách ký tự
Lean ≤ 4.500 (mục tiêu 4.000). Cắt theo thứ tự: câu lặp ở shot, mô tả đồ vật đã có trong ảnh, câu CONTINUITY lặp, đoạn khung cuối quá dài. Không cắt câu tóm tắt, ảnh địa điểm của shot, thoại, "All speech is finished before".
