# Flow ver 31 và Jenova

Jenova là phần mềm viết kịch bản (do người dùng dùng). Skill này không viết kịch bản.

## Flow năm bước
1. **Kịch bản:** người dùng gửi master prompt cho Jenova → kịch bản tổng + **tập 1** kèm **bảng shot**: thời lượng, góc máy, cỡ cảnh (Jenova chọn), thoại, hành động, đạo cụ, địa điểm, tiểu sử nhân vật, **vật mốc** (một vật cố định mỗi cảnh), không gian kín hay mở.
2. **Xlsx 1:** người dùng đưa kịch bản cho Claude → xlsx có tab Ảnh (nhân vật, đạo cụ, địa điểm: kín 3 ảnh, mở 1 ảnh) và tab Voice.
3. **Ảnh và giọng:** người dùng tạo, Claude duyệt → tab Prompt tập 1. Prompt đưa trong chat trước; **chỉ ghi vào xlsx khi người dùng nói.**
4. **Video:** người dùng chạy, báo lỗi; Claude xem video (khung cuối mỗi shot so với bảng vị trí theo vật mốc, hướng quay, đích nhìn) và sửa.
5. **Tập kế:** khi người dùng chốt tập, Claude đưa **prompt cho Jenova** viết tập tiếp (bên dưới), rồi quay lại bước 1.

## Prompt bàn giao cho Jenova (dùng được với Jenova mới)
Claude điền các chỗ <...> từ Sổ trạng thái và tab Nhật ký:
```
Continue the vertical short drama <TITLE> (9:16, AI video). Write episode <N+1>.
1. MASTER SCRIPT SUMMARY: <5-10 lines: premise, main characters, arc, secrets>.
2. PREVIOUS EPISODE <N>: <summary, 5-8 lines>.
3. FINAL STATE after episode <N>: for each character: place relative to the anchor object, facing, what they hold, emotional state; for each prop: who holds it, where, condition.
4. OPEN THREADS: <list>.
5. OUTPUT FORMAT: a script with a shot table: Clip | Shot | Duration (s) | Camera angle | Shot size | Camera movement | Dialogue (verbatim, English, speaker) | Action | Props | Location. Also: locations (closed or open space), a character bio for any new character, one fixed ANCHOR OBJECT per scene, and the final state of the episode (each character and prop relative to the anchor object: position, facing, what they hold).
   Also, for every new location: (h) DOORS AND PASSAGES, one line each: which place it connects to which place; on which wall of this place and on which wall of the other place (the two ends must match in direction); the main entrance wall. (i) CHARACTER TRAVEL: who enters, leaves or moves between places, from where, through which door, roughly how long, in script order. (j) WHAT IS SEEN THROUGH EACH DOOR OR WINDOW from both sides (what really exists in the other place, its position and light), and which light shines through into the next place.
   Rule for (h) to (j): no door leads to a place the floor plan does not have; each fixed object and wall has exactly one position.
Rules: dialogue short (<= 12 words); each shot has at most one speaker; movement shots are marked as follow shots.
```

## Jenova chọn gì
Thời lượng, góc máy, cỡ cảnh, chuyển động. Claude kiểm bằng `camera.md`, `nhip.md` và có thể đề nghị đổi khi shot khó đọc (ví dụ góc không thấy vị trí); không tự đổi ngầm.


## Kiểm khi nhận bảng shot về (ver 32)
- Mỗi địa điểm mới có: loại không gian, vật mốc, bảng cửa và lối thông, các chuyến vào ra theo thứ tự, cảnh nhìn qua cửa. Thiếu thì gửi Jenova đoạn bổ sung (mục h đến j) trước khi tạo ảnh; ảnh địa điểm mới dựa vào các mục này.
- Ngoại lệ: kịch bản đã làm xong mà người dùng nói tạm giữ nguyên thì không bắt Jenova sửa; ghi vào Rủi ro còn mở.
