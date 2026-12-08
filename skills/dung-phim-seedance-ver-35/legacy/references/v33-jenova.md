# Gói Jenova (ver 33)

Gói Jenova là **tham khảo**. Claude là bên chốt cuối: audit, sửa, tự sinh prompt storyboard từ spec. Prompt storyboard trong gói Jenova chỉ để đối chiếu.

## Prompt bàn giao tập kế (đưa cho Jenova)
```
Write episode N of ValoisHeir for AI video production (vertical 9:16, 4–15 s clips, no limit on shots per clip).
Deliver ALL of the following, as markdown pipe tables under "## NAME" headings:
1. Script: scene, location, beats, dialogue lines word-for-word (max 12 words per line).
2. KICHTINH: per clip: muc_tieu, tro_ngai, buoc_ngoat, bi_lo, canh_cuoi, am_thanh_moc.
3. SHOT: clip, shot, giay (duration, integer), cam position (landmark + metres + height), nhin_vao, lens mm (35 mm full-frame, vertical), movement (default slow push-in ending on …), diem_ket, nguoi_noi (one speaker per shot), what the frame must show / must not show. Minimum shot length = 1 s + words/3.
4. MATRAN: state at the end of EACH shot per person and prop: position (landmark, metres), facing, gaze target, LEFT hand / RIGHT hand holding what, posture. Every change needs a visible cause and a time.
5. DIENXUAT: one row per dialogue line: emotion and subtext, gaze, face (eyes/brows/mouth), body, hands, movement, voice (2–3 adjectives), start/end seconds, listener reaction.
6. NHANVAT_DAOCU: assets (characters and props, with English keywords) and PHONG_ANH: room corner views A and B.
7. Storyboard prompt per clip (reference only; max 6 panels per sheet).
8. SELF-CRITIQUE table: for each clip, list any place where you broke: outfit vs bible, duplicated props (e.g. two pens), 16 s clips, wrong timestamps, left/right hands vs screen side, a person or prop appearing without a cause, camera inside a wall or <1 m from the door.
No compass directions anywhere. Do not put any text on faces; do not add music.
```

## Lỗi Jenova hay gặp (audit)
Clip 16 s; mốc giây sai; tay theo phía màn hình thay vì thân người; hai cây bút hoặc hai vật cho một vai; trang phục lệch bible; nhân vật có đồ trên người nhưng ảnh nhân vật không có; vật xuất hiện không nguyên nhân; thoại quá 12 từ; shot ngắn hơn thời gian đọc; camera đặt trong tường hoặc sát cửa; bối cảnh không nhất quán giữa ảnh A/B.

## Audit của Claude (trước khi duyệt)
1. `doc_goi_jenova.py GOI.md --out spec.json` (báo cột thiếu).
2. So bible: trang phục, ngoại hình, đồ cố định, đạo cụ trùng vai.
3. `kiem_v33.py spec.json --clip C` cho từng clip; sửa spec rồi mới sinh storyboard.
4. Ghi bảng "lỗi Jenova đã sửa" cho người dùng: dòng, lỗi, bản sửa. Lỗi lặp lại thì đưa vào prompt bàn giao lần sau.
