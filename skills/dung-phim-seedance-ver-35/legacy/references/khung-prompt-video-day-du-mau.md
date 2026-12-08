> **LEGACY (ver 30):** không dùng cho ver 31 (không đuôi, không khung cuối). Xem `v31-mau-vang.md`.

> **Ver 30: mẫu của bản đầy đủ nội bộ**, không phải bản gửi Dreamnia. Mẫu lean: `assets/vi_du_clip.txt` và `khung-prompt-video.md`.

# Khung prompt video: thứ tự khối và mẫu đầy đủ (phụ lục)

## Thứ tự khối và mẫu đầy đủ
```
{DUR}-second vertical 9:16 video, {K} shots joined by {K-1} hard cuts at {t1 s, t2 s, ...}, real-time speed, normal playback speed. {Câu mở: video mở ra ở góc nhìn nào, ai đứng ở đâu.}
Materials and texture: {chọn từ chong-nhua.md, mục 3}.

REFERENCES
Take 100% of the architecture, layout, lighting, colors and materials of the location from all the location reference images provided; do not change any architectural detail.
{Ten}: {his/her} face, hairstyle and clothing exactly as in the image; ignore the background.
{TenDaoCu}: {một dòng: vật gì}, taken from the image.
{Dia}Master: the master view of the location from its center, taken from the image.
{Dia}Trai: the left wall of the location, taken from the image.
{Dia}Phai: the right wall of the location, taken from the image.
{Dia}Tren: the location seen exactly from above with the ceiling removed only in this image (the real space is enclosed), taken from the image.
{Dia}Sau: the location seen from its deepest point looking back toward the entrance wall, taken from the image. (Ver 23: thay cho {Dia}Cua.)
{Dia}San: the location seen from 30 cm above the floor, taken from the image.
{KhungCuoi...}: {chỉ clip 2 trở đi, xem mục 5; không có shot 0, shot 1 khác khung cuối cả trạm lẫn cỡ cảnh}
{Ten}Voice: {Ten}'s voice exactly as in the audio.
Framing, camera angle, crop, exposure, grade and lens are set by this prompt and not by the references; the references are landscape and the video is vertical, so only a vertical slice of each view is visible and the space is never stretched; never show a reference as a still image.

CAST RULES
Each person maps to the reference of the same name; use only appearance, hairstyle and clothing. Exactly {N} people appear in the whole video, each one continuous, never duplicated, split or swapped. {Dấu hiệu duy nhất của từng người dễ bị lẫn.} {Người nền: một câu; không ai nói hoặc nhìn vào camera.}

SCENE
{Chuyện gì xảy ra với ai, ở đâu.} The location is exactly the location of the references, {kích thước}, {kín: fully enclosed with a ceiling ...; no sky or open roof is ever visible}. {Tên các tường, mỗi tường gọi bằng vật trên nó.} Real live-action look, deep focus; the wall behind each speaker stays readable. Real-time speed, like a live scene filmed on a handheld camera; {số thật cho nhịp: ví dụ a punch lands in 0.3 seconds and fast limbs carry natural motion blur}.

ON-SCREEN TEXT (chỉ khi clip có chữ trên hình; mỗi dòng: mã | vật mang chữ | chữ nguyên văn)
Render each text below exactly as written, letter by letter, in clean legible print, on the named object; no other text appears anywhere in the video.
{TXT-01 | the paper note on the table | "PAYDAY — NEXT FRIDAY"}

SPATIAL LOCK
{North is ... (mỗi hướng gắn một vật).} Origin O is {vật cố định}; x increases east, y increases north, in meters. Walls: {tọa độ các tường}. {Vật chính và tọa độ.} The action is around C = (x, y). {Quy tắc thứ tự, ví dụ: Luca is always west of Dante.}
Shot 1 (a-b s): {cỡ cảnh} of {người chính} that uses the location image {Dia}{Ảnh} as the view of the location{: tường hoặc vùng nhìn thấy}. In frame: {mỗi người TRONG KHUNG theo mẫu `Tên (screen-left|screen-center|screen-right, depth, tư thế, hướng mặt; LEFT hand: ...; RIGHT hand: ...; chân; ánh nhìn)`; mỗi vật TRONG KHUNG (vị trí, trạng thái); cảnh trí nhìn thấy (lửa, đồng hồ, đèn) và nguồn sáng}.
Shot 2 (...)
No other camera position is used and the camera never orbits.

START STATE (0.0 s)
{Từng người: vị trí, hướng thân, tư thế, tay, ánh nhìn.}

CAMERA
Handheld with moderate shake, exactly one camera movement per shot. Every cut is a cut on the action: the action continues across the cut with no pause, and the room, light, objects and people's positions stay the same. No orbit, no flyby, and the camera never passes through people, furniture or walls.

HARD RULES (override everything else)
1. Exactly {K-1} cuts, at {times}; no sketch lines or still-image frames.
2. Exactly {N} people, never duplicated, each keeping identity and clothing in every shot.
3. Real-time speed. The action is continuous: the last motion of each shot flows into the first motion of the next, across every cut, with no pause, hold or resting pose.
4. The space is enclosed; no sky; a ceiling is visible whenever the upper wall is in frame; never show a reference image as a still.
5. Only {người nói} speak, only the words in braces, each in their own close-up; everyone else keeps their lips closed.
6. Every hit has a cause and a visible reaction: nobody is struck unless a fist or arm reaches them first, and the one struck reacts at once (body, face, gaze).
7. The wall behind each shot is the one named in SPATIAL LOCK, exactly as in the references; no new furniture, windows or doors; nothing duplicated or moved.
8. In every close-up nobody and nothing enters the frame between the camera and the speaker, except a fist or arm the timeline says enters from an edge. {Vật X} appears only in shots {...}.

TIMELINE
{a}-{b}s | Shot 1, {cỡ cảnh}. Camera: {một chuyển động}.
{Hành động theo mốc giây; thoại chồng lên hành động. Mỗi hành động tác động lên chủ thể khác kèm phản ứng của chủ thể đó trong khoảng 0.5 s: at t s {A làm X}; at t+0.3 s {B phản ứng Y}.}
End state (in motion): {ai ở đâu, đang chuyển động ra sao}.

{b}-{c}s | Hard cut at {b} s to Shot 2, {cỡ cảnh} of {ai}. Camera: {một chuyển động}.
...

SOUND
No background music. Ambience: {...}, lowering under every spoken line. Effects: <...> at {t} s, ... Dialogue at {t} s {câu} {Ten}; ... Natural {ngôn ngữ}. {Mô tả giọng bằng chữ chỉ cho nhân vật chưa có audio.}

NEGATIVES
No slow motion, no extra cuts, no orbit, no duplicated or swapped person, no object teleportation, no camera passing through furniture, walls or people, no text other than the ON-SCREEN TEXT above, no subtitles, no logos, no sketch lines, no sky or open roof, no music. {Nếu có giấy tờ: No readable text anywhere, including on every paper, sheet and certificate: they keep their overall shape and show only plain pale areas, thin faint lines and a plain colored band.} {Điều cấm riêng của dự án.}
FINAL CHECK: {một dòng: người, số cú cắt, thoại đúng shot, tường khớp ảnh, không dừng qua cú cắt, clip có clip sau cùng cảnh: kết bằng đuôi tham chiếu 1 giây thấy đủ mọi thứ clip sau cần, không thoại; chữ trên hình đúng nguyên văn.}
Lighting: {dòng Lighting cố định của địa điểm, giống hệt từng chữ}
```
Dòng `Lighting:` là **dòng cuối cùng**. Dòng `Materials and texture:` ở **đầu**, ngay sau dòng mở đầu.

Ghi chú về mẫu: (1) HARD RULES điều 3 ("no pause, hold or resting pose") áp cho **cú cắt giữa các shot**; ở shot cận mặt cuối tập nhân vật giữ ánh nhìn nhưng vẫn có chuyển động nhỏ (xem `ket-tap.md`). (2) Điều 5 "mỗi người nói trong cận mặt của mình" cho phép ngoại lệ khi timeline ghi rõ thoại ở shot rộng. (3) Camera không ghi tọa độ, độ cao, hướng và ống kính trong prompt, chỉ ghi ảnh địa điểm của shot (`camera.md` mục 8, đang thử); tọa độ **người và đồ** vẫn ghi.

