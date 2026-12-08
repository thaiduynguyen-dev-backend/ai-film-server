# Giọng nhân vật (ElevenLabs)

Đã chốt: giọng tạo bằng **ElevenLabs Voice Design**, đính kèm audio làm tham chiếu giọng. Việc audio có giữ giọng ổn định trên Dreamnia qua các shot và các clip là **đang thử**. Skill không nghe được audio: tab Voice chỉ ghi trạng thái do người dùng đánh dấu "Đã tạo", skill không duyệt giọng.

## Quy trình
1. Mỗi nhân vật **có thoại** có một dòng ở tab "Voice tham chiếu": tên audio `<Ten>Voice`, mô tả giọng (tiếng Anh, để dán vào ElevenLabs), câu thoại mẫu, tập dùng, trạng thái.
2. Người dùng tạo giọng, thu audio mẫu, đặt tên file đúng `<Ten>Voice`, đánh dấu "Đã tạo".
3. Trong prompt video, mỗi audio là **một dòng** ở khối REFERENCES, đặt sau các ảnh:
   `DanteVoice: Dante's voice exactly as in the audio.`
4. Nhân vật đã có audio thì **bỏ cụm mô tả giọng bằng chữ** ở khối SOUND. Sắc thái từng câu vẫn giữ ngay trong câu thoại (ví dụ "says in a low rough voice, hoarse with effort at 0.7 s: {...}").
5. Nhân vật chưa có audio: mô tả giọng bằng chữ ở khối SOUND (một cụm ngắn).
6. Nhân vật không thoại: không có dòng audio; ghi "không thoại" ở tab Voice.

## Cách viết mô tả giọng
Một đoạn tiếng Anh ngắn, gồm: giới tính giọng, **tuổi hoặc nhóm tuổi** (adult, older adult...; ghi số tuổi được), âm vực, tốc độ, màu giọng, sắc thái cảm xúc mặc định, giọng vùng hoặc cách phát âm hợp với gốc của nhân vật và thị trường châu Âu, châu Mỹ (ví dụ British, American, French-accented English); không có thì dùng "neutral English accent". Lấy từ trường "Giọng nói" trong gói sản xuất của AI kịch bản. Không bịa thêm.
Câu thoại mẫu: 2 đến 3 câu cùng giọng điệu nhân vật, nên khác các câu thoại thật của kịch bản.

## Ví dụ (đã dùng)
| Audio | Mô tả giọng | Thoại mẫu |
|---|---|---|
| DanteVoice | Adult male, deep baritone, calm and steady, quiet controlled authority, smooth with a slight gravel, measured pace, refined neutral English accent, no shouting. | "Not while I breathe. You will not touch her. Watch me." |
| LucaVoice | Adult male, low rough baritone, hoarse and gravelly, a tight bitter edge, tense and slightly breathy when strained, quick clipped delivery, neutral English accent with a harder, worn tone. | "Give her to me. You can't protect her forever. She was always meant to be mine." |
| ElenaVoice | Adult female, clear and light, mid-high pitch, slightly breathy, tense and trembling with fear but controlled, quick pace when frightened, refined neutral English accent. | "Dante! Please, stop. Don't let him take me." |

## Giới hạn và ghi chú
- Ngôn ngữ thoại theo dự án (trường "Ngôn ngữ thoại" ở Thông tin cố định). Thoại trong prompt viết đúng ngôn ngữ đó, đặt trong dấu `{ }`.
- Mỗi câu thoại nằm trọn trong khối thời gian của nó; không giới hạn số chữ mỗi giây, nhưng chừa đủ thời gian cho câu dài và đừng chồng hai câu.
- Mỗi audio thêm khoảng 60 đến 100 ký tự vào khối REFERENCES.
- Chưa biết Dreamnia nhận tối đa bao nhiêu audio và độ dài tối đa. Tài liệu Seedance bạn đưa trước ghi tối đa 10 audio, tổng 30 giây, nhưng đó là nền tảng khác. Báo vào Nhật ký khi gặp giới hạn thật.
