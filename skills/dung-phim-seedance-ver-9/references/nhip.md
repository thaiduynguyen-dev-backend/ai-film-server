# Nhịp phim

Người dùng nhận xét nhịp tập Reverse hơi chậm. Mình đo số liệu thật rồi mới kết luận. Độ tin cậy: số liệu đo là **đã thấy**; các ngưỡng mục tiêu là **đang thử** (rút từ một video mẫu, chưa thử trên Dreamnia).

## Mục lục
1. Số liệu đo
2. Nguyên nhân
3. Quy tắc và ngưỡng
4. Cách đo (`scripts/kiem_nhip.py`)
5. Dựng

## 1. Số liệu đo
| Chỉ số | Tập Reverse (kế hoạch trong prompt) | Video tham khảo (185 giây, 68 shot) |
|---|---|---|
| Thời lượng | 111 giây (không có mục tiêu độ dài) | không cùng độ dài |
| Shot trung bình | 3,5 giây (trung vị 3,0) | 2,7 giây (trung vị 2,0) |
| Cú cắt mỗi 10 giây | khoảng 2,1 trong clip (khoảng 2,8 kể cả chỗ nối clip) | 3,5 đến 4,3 |
| Cú cắt đầu tiên | giây 5,6 (T1C01) | giây 2,9 |
Thêm: 32 trên 32 khối máy ghi "steady"; 23 chữ giữ hoặc đứng yên và 10 chữ giọng thấp hoặc lạnh trong prompt; thoại 92 từ chiếm khoảng 33% thời lượng (ba câu dài 15 đến 20 từ); 12 giây đầu là cảnh đi bộ không thoại, xung đột đầu tiên ở giây 12. Clip thật: shot 5,6 và 6,1 giây (T1C02), 7,0 giây (T1C04).

## 2. Nguyên nhân (không chỉ do kịch bản)
- **Kịch bản, một phần (suy luận qua prompt):** mở đầu không xung đột, thoại dài và chiếm một phần ba, tập vượt thời lượng.
- **Prompt và skill, phần lớn:** shot dài, máy nào cũng steady, chữ giữ và giọng thấp, và skill từng không có quy tắc nhịp. Các quy tắc thêm sau (cầu nối, phản ứng, nối clip) làm tập dài thêm.
- **Dreamnia, dựng:** chưa có bằng chứng.

## 3. Quy tắc và ngưỡng [Đề xuất]
1. Tham khảo từ T1 và T2 Reverse: shot trung bình 2,6 đến 3,5 giây, 2,8 đến 3,7 cú cắt mỗi 10 giây. **Không phải mục tiêu**; luật cứng là không quá 3,0 giây không có sự kiện (K05, K06). Shot thoại không quá 4 giây. Giữ 3 đến 4 giây chỉ ở đỉnh cảm xúc.
2. Nhịp theo đoạn: dẫn truyện khoảng 3 cú cắt mỗi 10 giây, leo thang khoảng 4, cao trào 5 đến 6, kết: giữ cận mặt rồi bùng (xem `ket-tap.md`).
3. **Hook trong 3 giây đầu** của tập: xung đột hoặc hình ảnh có câu hỏi. Cảnh dẫn (đi bộ, đến nơi) không quá khoảng 5 giây.
4. **Thoại:** mỗi lượt tối đa khoảng 12 từ (2,5 từ mỗi giây). Câu dài tách làm hai nhịp, xen cận phản ứng của người nghe 1 giây. Muốn nhanh thì đổi giọng "low, quiet, restrained" sang "sharp, clipped, brisk".
5. **Máy:** mỗi clip có ít nhất một khối "quick" (leo thang hoặc đòn đánh), không 100% "steady". Vẫn một chuyển động mỗi khối, không dùng "slow".
6. **Bớt chữ giữ:** thay "holds there", "settle", "resting" bằng hành động hoặc thông tin mới. Mỗi khoảng 3 giây có một thay đổi mới (hành động, lời, phản ứng hay hình ảnh).
7. **Không có mục tiêu thời lượng tập** (người dùng đã bỏ mốc 60 đến 90 giây; độ dài do kịch bản quyết định, skill không cảnh báo tập dài). Chỉ khi người dùng tự đặt giới hạn mới cắt, và cắt trước ở phần dẫn truyện, không cắt phản ứng hoặc kết tập.

## 4. Cách đo
`python scripts/kiem_nhip.py --xlsx FILE [--tab "Prompt video T1"] [--target GIÂY]` in từng clip (thời lượng, số shot, shot trung bình, shot dài nhất, số từ thoại và phần trăm thời lượng, số khối "steady" và "quick", chữ giữ, chữ giọng thấp) và tổng tập, kèm cảnh báo theo ngưỡng mục 3. `--target` chỉ dùng khi người dùng đặt giới hạn độ dài; mặc định không so thời lượng. Với **video thật**: dùng cách đo trong `xem-video.md` (phát hiện cú cắt bằng ffmpeg) để so nhịp thật với kế hoạch.

## 5. Dựng
Cắt đầu và đuôi mỗi clip khoảng 0,3 đến 0,5 giây, bỏ khoảng lặng giữa lời thoại, L-cut và J-cut, tăng tốc nhẹ khoảng 105 đến 110% cho shot không thoại (cẩn thận mặt). Các ngưỡng ở mục 3 là nhịp từng đoạn, không phụ thuộc tổng thời lượng. Cắt để tập ngắn lại không còn là mục tiêu của skill.
8. **Thời lượng truyện không gồm đuôi tham chiếu**: `kiem_nhip.py` in thời lượng truyện và đuôi riêng, thống kê shot bỏ đuôi.
