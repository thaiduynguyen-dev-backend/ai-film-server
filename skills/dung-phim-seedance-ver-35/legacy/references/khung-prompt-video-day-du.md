> **LEGACY (ver 30):** không dùng cho ver 31 (không đuôi, không khung cuối). Xem `v31-mau-vang.md`.

> **Ver 30: tài liệu này mô tả bản ĐẦY ĐỦ NỘI BỘ** (`sinh_prompt.py --full`, 12 khối, tối đa 15.000 ký tự). Bản gửi Dreamnia là prompt **lean**, xem `khung-prompt-video.md`. Bản đầy đủ vẫn được dựng và lưu nén trong tab ẩn Đặc tả để các cổng kiểm cũ (E, K, N, P, V, C, B) kiểm đặc tả. Quy tắc timeline, clip 2+ và sửa lỗi dưới đây là nguồn gốc của bản lean; chỗ nào khác nhau thì theo `khung-prompt-video.md`.

# Khung prompt video Seedance (Dreamnia)

Prompt gửi Dreamnia viết **tiếng Anh**. Mọi quy tắc dưới đây đã qua các lần chạy thật (clip 15 giây 5 shot, nhân vật và chuyển động ổn; ver 14 bỏ trần 5 shot) trừ những chỗ ghi "đang thử".

## Mục lục
1. Nguyên tắc chung và giới hạn
2. Thứ tự khối và mẫu đầy đủ
3. Quy tắc từng khối
4. Quy tắc viết timeline (liền mạch, nhân quả, thoại)
5. Clip thứ 2 trở đi: ảnh đầu là khung cuối clip trước
6. Không gian mở khác gì
7. Ngân sách ký tự và chỗ cắt
8. Sửa clip lỗi: triệu chứng và khối cần đổi
9. Ví dụ hoàn chỉnh
10. Khung hình, tay trái phải, thời gian chết (đã tách sang `khung-hinh.md`)

## 1. Nguyên tắc chung và giới hạn
- **Giới hạn 15.000 ký tự** (Dreamnia). Mục tiêu ≤ **14.500** (clip T1C04 dài 14.511 ký tự đã chạy được; mục tiêu cũ 13.500 luôn bị vượt khi thêm dòng In frame) để còn chỗ chỉnh. Phần cuối bị cắt trước, nên ý quan trọng đặt đầu, dòng phụ đặt cuối. Script `kiem_prompt.py` đếm ký tự.
- Clip 4 đến 15 giây, chọn thời lượng theo nhịp kịch bản (không ưu tiên 15 giây), không cắt chuỗi nhân quả, số shot bám kịch bản (không còn trần 5 shot; hơn 8 thì cân nhắc tách clip), 9:16.
- **Luật @ (ver 16, bắt buộc):** mọi dòng tham chiếu trong khối REFERENCES (nhân vật, đạo cụ, địa điểm, giọng, khung cuối) bắt đầu bằng `@<TênAsset>:`; các khối khác không dùng @. Chạy `kiem_prompt.py` (mặc định `--at-rule references`, thiếu @ là E04). Ảnh gọi bằng đúng tên asset. Thoại trong `{ }`, tiếng động trong `< >` (Dreamnia có thể bỏ dấu `< >` khi sửa; không ảnh hưởng kết quả đã thấy). Không nhạc. Không logo. Chữ trên hình (tin nhắn, giấy tờ, bảng cửa, thẻ thời gian): chỉ đúng nguyên văn trong bảng Chữ trên hình, đặt ở khối ON-SCREEN TEXT; không phụ đề tự thêm.
- **Mỗi tham chiếu một dòng**, không tả lại hình trong ảnh, chỉ nói lấy gì từ ảnh. Trừ dòng "Take 100%..." và mệnh đề "framing..." ở cuối khối.
- Không từ cấm, không ghi tuổi (xem `chong-nhua.md`).
- Tọa độ mét, gốc O gắn với một vật cố định; hướng la bàn luôn gắn với một vật ("north is the wall with the bed"). Không in chữ hướng lên ảnh.
- Người dùng nói "đưa đúng prompt" thì chỉ đưa prompt, không giải thích; luôn đưa bản đầy đủ.

## 2. Thứ tự khối và mẫu đầy đủ
Đã chuyển sang `references/khung-prompt-video-day-du-mau.md` (phụ lục). Thứ tự khối: Materials, REFERENCES, CAST RULES, SCENE, SPATIAL LOCK (kèm các shot), START STATE, CAMERA, HARD RULES, TIMELINE, SOUND, NEGATIVES, FINAL CHECK, Lighting. Ví dụ đạt chuẩn: `assets/vi_du_clip.txt`; công cụ dựng: `scripts/sinh_prompt.py`.

## 3. Quy tắc từng khối
- **Dòng mở (bản lean, ver 29):** "Live-action film look, K hard cuts, real-time speed." rồi câu tóm tắt (`lean.summary`) và dòng phong cách; **không ghi 9:16 hay số giây** (tỉ lệ và thời lượng đặt ở cài đặt Dreamnia, theo Prompt Guide Seedance 2.5). Dòng nhân vật trong REFERENCES giữ "ignore the background". Phần dưới là dòng mở của bản đầy đủ nội bộ: số giây, 9:16, số shot, các mốc cắt, "real-time speed, normal playback speed". Các mốc cắt trùng đúng ranh giới các khối timeline (script kiểm). Clip một shot viết "one continuous shot with no cuts" thay cho câu "K shots joined by ...".
- **REFERENCES:** thứ tự dòng = thứ tự đính kèm: nhân vật, đạo cụ, ảnh địa điểm (Master trước), khung cuối (clip 2+), audio. Tối đa 50 tham chiếu (giới hạn bạn ghi, chưa kiểm chứng). Dòng `Tren` luôn có cụm "ceiling removed only in this image" cho phòng kín.
- **CAST RULES:** số người đúng bằng số người xuất hiện cả clip; mỗi người dễ lẫn có một câu "X is the only person ..." lấy từ dấu hiệu duy nhất ở Thông tin cố định.
- **SCENE:** ngắn. Không mô tả lại đồ vật của địa điểm (ảnh mang thông tin đó); chỉ nêu tên các tường theo vật trên chúng. Không ghi tuổi. Nhịp bằng số thật.
- **SPATIAL LOCK:** mỗi shot ghi cỡ cảnh, **ảnh địa điểm dùng làm góc nhìn**, thứ tự trái phải, dòng `In frame:` (chỉ những thứ XUẤT HIỆN trong khung, mỗi thứ kèm trạng thái, xem mục 10 bên dưới). Không ghi tọa độ camera, độ cao, hướng, tiêu cự. Dùng `scripts/bo_cuc.py` để **lập kế hoạch** (trái phải, cái gì lọt vào khung), đừng đoán. Tọa độ lấy từ dữ liệu ghi khi duyệt ảnh địa điểm.
- **START STATE:** từng người, vị trí tọa độ, hướng thân, tư thế, tay, ánh nhìn. Clip 2+: tạo từ cùng chuỗi với End state của clip trước (clip đã chạy thì lấy từ khung cuối thật).
- **CAMERA, HARD RULES, NEGATIVES:** giữ nguyên văn mẫu, điền chỗ `{}`; thêm quy tắc riêng của luật thế giới (phép thuật trông ra sao) vào HARD RULES khi cần.
- **SOUND:** không nhạc. Mốc giây cho tiếng động và thoại. Mỗi câu thoại nằm trong khối thời gian của người nói.
- **Lighting:** chép nguyên dòng cố định từ Thông tin cố định.

## 4. Quy tắc viết timeline
1. **Mỗi khối là một shot.** Khối có hành động tách mốc giây ("Dante's forearm meets the punch with a dull thud at 0.8 s"). Số thật cho động tác nhanh.
2. **Liền mạch, không dừng.** Khối sau mở bằng hành động nối tiếp ngay khối trước, kể cả qua cú cắt. Trạng thái cuối mỗi khối ghi "End state (in motion)": mỗi người ở đâu và đang chuyển động theo hướng nào. Không dùng chữ làm dừng ("stops dead", "freezes", "motionless") và không kết khối bằng tư thế nghỉ ("fist pressed against forearm"). Nguyên nhân lỗi đã gặp (khoảng dừng khoảng 1,2 giây): trạng thái cuối tĩnh, thoại đứng trước hành động, và quy tắc "mọi hành động kết thúc trong khối".
3. **Thoại chồng lên hành động**, không đứng trước. Thoại mặc định ở cận mặt người nói, góc 3/4. Người nói nhìn về hướng đối tượng của câu nói.
4. **Va chạm có nguyên nhân:** nguyên nhân, rồi tiếp xúc, rồi phản ứng, có độ trễ hợp lý. Ghi bên tấn công, bên bị tác động, kết quả.
5. **Cận mặt:** ghi người ở ngoài khung, hướng ánh nhìn (mép nào), mép nào một cú đấm hay bàn tay vào khung, và "nothing touches her face" nếu cần.
6. **Một chuyển động máy mỗi khối** (xem `camera.md`).
7. **Khối 1,5 đến 3,5 giây** là hợp lý; khối có thoại tối thiểu 1,5 giây; shot tối thiểu 1 giây.
8. **Trạng thái cuối clip:** clip có clip sau mở bằng khung cuối thì **kết bằng đuôi tham chiếu 1 giây** (shot `reference tail wide shot`, wide, tĩnh, không sự kiện truyện, bị cắt ở hậu kỳ, xem mục 5 và `camera.md` mục 8); END STATE ghi đủ mọi thứ trong khung.

## 5. Clip thứ 2 trở đi: liền mạch, shot đầu khác khung cuối cả trạm lẫn cỡ cảnh
Hai điều người dùng chốt:
1. **Dreamnia không giữ đúng ảnh tham chiếu làm first frame.** Vì vậy **không dùng shot 0** (giữ 0,1 giây) và **không mở clip sau bằng đúng khung cuối clip trước**. Ảnh khung cuối chỉ để định **vị trí, tư thế, tình trạng** của người và đồ.
2. **Phim phải liền mạch**: khung cuối của clip trước là một khoảnh khắc của phim đang chạy, không phải cảnh nhân vật chờ vào vị trí để diễn.

Quy tắc:
- Ảnh đầu của clip 2+ là **khung cuối của clip ngay trước** (người dùng chụp từ video, tên `KhungCuoiT{tập}C{clip}`). Trạng thái thật (ai trong khung, tay trái, tay phải, vị trí) ghi ở tab **Khung cuối thật**; đó là nguồn duy nhất.
- **Shot 1 của clip sau phải khác khung cuối clip trước ở CẢ trạm lẫn cỡ cảnh.** Ví dụ khung cuối là wide ở trạm Trai thì shot 1 là cận hoặc trung cảnh ở một trạm khác. Lớp cỡ cảnh: wide (wide, two-shot, full), medium (medium, medium-wide, qua vai), close (cận mặt, trung cận), insert. `kiem_noi_clip.py` báo ERROR khi trùng trạm hoặc trùng lớp cỡ cảnh. Shot 1 mở ở thời điểm ngay sau khung đó, hành động nối liền qua cú cắt; không shot 0.
- **Bên trái phải khi tay đang chạm hoặc giữ vật vắt qua cú cắt:** ghi rõ LEFT hand, RIGHT hand và cạnh khung trong `In frame` và START STATE (K03); `sinh_prompt.py` tính bên từ tọa độ và hướng mặt; tay thật ghi ở Khung cuối thật.
- Dòng tham chiếu (do `sinh_prompt.py` sinh): `@KhungCuoiT1C03: the last frame of the previous clip; take from it only the positions, poses and condition of the people and of the room at the start. The first shot of this clip uses a camera station and a shot size that both differ from that frame; it starts at the moment right after the frame and the action continues across the cut.`
- **Đuôi của clip trước (1 giây cuối):** wide thấy đủ người, vị trí, tư thế, đồ vật clip sau cần; cùng trạm với ảnh đầu của chính clip đó; **không có sự kiện truyện** (diễn biến thật phải xong ở shot kể chuyện trước đuôi, đuôi sẽ bị cắt ở hậu kỳ); khung cuối của đuôi là ảnh đầu của clip sau. Muốn dùng shot wide cuối như cảnh phim bình thường thì viết nó là shot kể chuyện (có body language, sự kiện có mốc giây).
- Mở đầu prompt: "Continuing the previous clip ..., in a new camera angle: it opens on ... and the action carries on without a break."
- **START STATE** tả nhân vật **đang làm dở một việc có lý do** ("tay đang hạ xuống", "chân vừa chạm sàn khi dừng"), không tả tư thế chờ ("hai tay đặt trên đùi", "đứng thẳng").
- Nếu người hoặc vật nằm sau camera của một khung, tả theo đó hoặc đổi trạm.
- Clip đầu của một cảnh mới: không có ảnh đầu; mở bằng góc rộng cho biết ai ở đâu, nhân vật đã đang làm việc. **Khi đổi cảnh** (đổi địa điểm hoặc thời điểm, kể cả hồi tưởng) thì không dùng khung cuối clip trước làm ảnh đầu: nó kéo cảnh cũ vào clip mới.
- Khi dựng (không phải trong prompt): cắt thẳng trong cùng cảnh; hòa mờ ngắn (khoảng 0,4 đến 0,6 giây) khi đổi cảnh hoặc vào hồi tưởng, có thể nối bằng một âm thanh chung (ví dụ tiếng mưa). Gợi ý chưa thử.

## 6. Không gian mở khác gì
- Ảnh địa điểm: theo bảng loại không gian (`anh.md`). Dòng tham chiếu `Tren` nói "seen exactly from above from high up (nadir)", không có "ceiling removed".
- SCENE ghi bầu trời, thời tiết, đường chân trời thay cho trần. HARD RULE 4: "sky, horizon and weather match the references".
- Được dùng orbit, flycam, crane (xem `camera.md`). Bỏ "No orbit, no flyby" khỏi CAMERA và NEGATIVES, và bỏ "the camera never orbits" khỏi SPATIAL LOCK.
- Hướng la bàn vẫn gắn với vật cố định (biển bên trái, hải đăng, tháp canh...).

## 7. Ngân sách ký tự và chỗ cắt
Mục tiêu từng khối (ký tự, ước lượng): Materials 300–500 · REFERENCES 1.000–2.000 · CAST 400 · SCENE 700 · SPATIAL LOCK 2.500–3.200 · START 600 · CAMERA 350 · HARD RULES 1.300 · TIMELINE 3.500–4.500 · SOUND 800 · NEGATIVES + FINAL CHECK 700 · Lighting 450.
Cắt theo thứ tự: (1) mô tả đồ vật của địa điểm lặp ở nhiều khối; (2) tọa độ trạng thái cuối lặp lại điều đã có ở khối sau; (3) NEGATIVES lặp lại HARD RULES; (4) câu "không dùng ảnh làm khung tĩnh" lặp ở từng ảnh; (5) mô tả shot quá dài. Không cắt Lighting, HARD RULES, CAST RULES.

## 8. Sửa clip lỗi: triệu chứng và khối cần đổi
Với lỗi **hình ảnh**: mỗi lần chỉ sửa **một thứ** (đúng khối lỗi) và đưa **prompt đầy đủ**. Ghi vào Nhật ký. Với lỗi **kiểm duyệt** ("nội dung không phù hợp") không áp dụng quy tắc này: xem `kiem-duyet.md` mục 5 (áp cả bộ nhẹ cùng lúc).
| Triệu chứng | Nghi do | Sửa ở |
|---|---|---|
| Khoảng dừng giữa hai hành động | Trạng thái cuối tĩnh; thoại trước hành động; quy tắc "kết thúc trong khối" | End state (in motion); thoại chồng hành động; HARD RULE 3 |
| Vai hoặc người che mặt người nói | Máy cùng phía với hành động | SPATIAL LOCK của shot đó: máy phía đối diện, "completely outside the frame" |
| Đồ không mong muốn sau lưng người nói | Tường nền chọn không chủ động; ống kính nén | Tường nền của shot, ảnh địa điểm đúng trạm, NEGATIVES chung |
| Khung đầu sai hướng | Ảnh khác hướng ảnh hưởng khung đầu; mô tả khung đầu sơ sài | Mô tả hướng, nền, khoảng cách của shot 1; ghi ảnh nào chỉ cho shot nào |
| Phòng mất trần, lộ trời | Ảnh bỏ mái ảnh hưởng | HARD RULE 4; dòng ảnh `Tren` |
| Đồ vật nhân đôi, cửa sổ dính nhau | Ảnh địa điểm không đủ; prompt tả thêm đồ | Bỏ mô tả đồ trong prompt, kiểm lại ảnh, "exactly once" |
| Cảnh chậm, mất nhịp | "35mm film texture", bụi lơ lửng | Bỏ "35mm film texture" trước |
| Nhân vật đổi trang phục | Thiếu câu dấu hiệu duy nhất; cụm vật liệu trang phục mâu thuẫn ảnh | CAST RULES; bỏ cụm vật liệu trang phục |
| Chữ, khung ô của sheet lọt vào video | Dùng ảnh sheet nhiều chữ | Dùng ảnh phối cảnh; dòng "never show a reference as a still image" |
| Nhân vật không vượt qua ngưỡng, hệ quả (cổng đóng) xảy ra trước mặt | Máy sau lưng nhân vật nhìn về ngưỡng | Vị trí máy của shot đó (đổi đồng bộ câu mở, SPATIAL LOCK, timeline); xem `camera.md` mục 6 điều 9 |
| Bị chặn "nội dung không phù hợp" | Thoại đe dọa, hành động, hình ảnh người bệnh | `kiem-duyet.md` mục 4 và 5 |
| Prompt bị cắt cuối | Quá 15.000 ký tự | Cắt theo mục 7 |
| Giọng không ổn định | Audio chưa giữ giọng | Ghi Nhật ký; thử thêm mô tả giọng ở câu thoại |

## 9. Ví dụ hoàn chỉnh
Xem `assets/vi_du_clip.txt` (ví dụ đạt chuẩn ver 17, sinh bằng `scripts/sinh_prompt.py`): clip 15 giây, 5 shot, 4 cú cắt, 3 nhân vật, phòng kín, đã qua script kiểm.

## 10. Khung hình, tay trái phải, thời gian chết
Đã tách sang `references/khung-hinh.md`.
