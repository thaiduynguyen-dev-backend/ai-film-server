# Mẫu vàng prompt video (ver 31)

**Nguồn:** prompt clip 1 của ValoisHeir tập 2, cho shot tốt nhất về chất lượng video, góc máy, cỡ cảnh, chuyển động camera, biểu cảm và lời nói. Clip 2 cùng kiểu cho kết quả gần bằng. File gốc: `assets/mau_vang_clip1_goc.txt`; bản đã đổi theo ver 31 (bỏ shot cuối, thay khung cuối bằng storyboard, ba ảnh bối cảnh): `assets/mau_vang_clip1.txt`.
**Độ tin cậy:** *Đã chạy được:* cấu trúc sáu khối, dòng "maps to @Tên", "At X s", thoại `{}` hiệu ứng `<>` (clip 1 và 2, một số clip 3 đến 7 theo mẫu). *Giả thuyết:* chưa có bằng chứng riêng cho từng chi tiết nhỏ.
Người dùng chốt: **dùng y hệt, kể cả dấu và ký hiệu**; prompt **ngắn như clip 1 và 2**. Mọi thứ thêm vào clip 4 đến 7 (End state, đoạn tả vị trí dài, dòng ghi đè ảnh vị trí) **không còn là mặc định**.

## Cấu trúc (sáu khối, đúng thứ tự)
1. `【Generation Goal】` một câu: "Generate a continuous live-action scene in the <nơi>: <tóm tắt sự việc>. Hard cuts on the action, real-time speed."
2. `【Reference Asset Roles】` mỗi dòng một chủ thể:
   - nhân vật: `Elena maps to @Elena; use only her face, hairstyle and clothing; do not use the image background.`
   - đạo cụ: `The black beaded clutch maps to @Vihop; use only its structure, material and colour; it belongs to Chloe.`
   - bối cảnh: `The signing room maps to @PhongkyMaster and @PhongkySau, two views of the same room; use only the space, materials and lighting; each shot uses the view named in it.` Chỉ liệt kê ảnh bối cảnh **có shot dùng**. Không gian mở: một ảnh Trên (`v31-bo-canh-3-anh.md`).
   - storyboard (nếu có): `@StoryboardT2C07 is a simplified black-outline storyboard sheet; use it only as a reference for each shot's camera angle and the characters' relative positions; do not copy its outline style, panel borders or numbers into the video.`
   - giọng: `@JulianVoice is Julian's voice. @ChloeVoice is Chloe's voice.`
3. `【Subjects and Relationships】` "Exactly three people: A, B and C. Do not swap their faces, hairstyles, clothing, actions, positions or dialogue. Only X speaks in shot n; only Y speaks in shot m. [câu ghi chú: ví dụ Elena wears no gloves] Each person and each prop remains one continuous instance, never duplicated or split."
4. `【Event Script】` mỗi shot một dòng: `Shot n, D s: <cỡ cảnh>, <background: ... | in the room view X>. <camera>. At 0.2 s <nhịp>. At 2.6 s <nhịp>.`
5. `【Sound】` `(No music) Faint room tone under each line. <hiệu ứng> at X s. Speak only the words in braces, each in its own shot, in English, in the speaker's own voice. All speech is finished before X s; from X s to the end, no voice, no breath, only room tone. No subtitles.`
6. `【Maintain Consistency】` "Keep the three people's identities and clothing, the number and ownership of props, and the room layout stable throughout. No text, logos or music."

## Quy tắc từng chỗ
- **Dấu và ký hiệu:** `@` chỉ trong khối 2; thoại trong `{ }`; hiệu ứng trong `< >`; mốc "At X s" dùng số thập phân (0.2 s). Không dùng `[Tên]`, không dùng `<Tên>` cho nhân vật.
- **Tên shot:** "Shot n, D s:", D là số giây của shot. Tổng các shot là độ dài clip. **Không ghi 9:16 hay tổng số giây.**
- **Không có shot cuối (đuôi 1 s).** Không câu "hold the position and state of every character..." Cắt clip ở hậu kỳ nếu cần.
- **Không `End state:`.** Vị trí và trạng thái được kiểm bằng Sổ trạng thái ngoài prompt (`nhan-qua.md`), không ghi vào chữ.
- **Ảnh vị trí và ảnh trạng thái từ video không còn dùng;** thay bằng storyboard (`v31-storyboard.md`) và, nếu trạng thái (cầm tay, vật đang cầm) còn sang clip sau, **một câu "trạng thái mang sang"** ở đầu shot 1 hoặc trong Subjects: ví dụ "Julian still grips Chloe's wrist, the open knife in his RIGHT hand".
- **Camera và cỡ cảnh** theo bảng của Jenova (`v34-jenova.md`); shot có người di chuyển dùng follow shot có "ending on" (`camera.md`).
- **Hậu cảnh** ghi bằng vật cố định khi hay sai ("behind her: the double wooden door"), không chỉ ghi tên ảnh bối cảnh.
- **Độ dài:** cỡ mẫu vàng, khoảng 3.000 đến 3.500 ký tự, tối đa 4.000 (script kiểm M08).
- **Nhịp thoại và biểu cảm:** mỗi nhịp là **một câu** chứa ba lớp: mặt, thân (tay, vai, tư thế, hơi thở), đích nhìn và chất giọng (`v31-bodylanguage.md`).

## Công cụ
- `scripts/sinh_prompt_v31.py --spec clip.json --out prompt.txt`: dựng prompt từ đặc tả JSON (`assets/mau_vang_spec.json` là ví dụ).
- `scripts/kiem_mau_vang.py prompt.txt [--lines thoai.json] [--total N]`: kiểm M01 đến M13 (chỉ ERROR hoặc ĐẠT). Đây là **linter**, không bảo đảm video.
