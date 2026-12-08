# Nhịp phim short drama (ver 17, ver 21 bỏ ngưỡng)

Độ tin cậy: số liệu đo từ **hai phim mẫu** do người dùng gửi là *đã thấy*; mô hình thời gian và ngưỡng suy ra từ hai mẫu đó là *giả thuyết* (`[ĐỀ XUẤT]`), chưa thử trên Dreamnia. Ngưỡng nằm ở `assets/nguong.json`; có thêm mẫu thì chỉnh ở đó, không sửa script.

## Mục lục
1. Số liệu đo từ phim mẫu
2. Vì sao T1 bản v11 chậm
3. Quy tắc nhịp
4. Chia thời lượng tập (`doc_kich_ban.py plan`)
5. Kiểm và đo (`kiem_nhip.py`, `do_video.py`)
6. Dựng

## 1. Số liệu đo từ phim mẫu
| Chỉ số | Phim mẫu (2 video, 44 đến 48 giây) | T1 bản v11 (6 clip, 75 giây truyện) |
|---|---|---|
| Câu thoại mỗi tập mẫu | 18 đến 19 | 13 |
| Số từ thoại | 112 đến 125 | 83 |
| Từ mỗi giây (trên tổng thời lượng) | 2,5 đến 2,6 | 1,10 |
| Shot trung bình | khoảng 3 giây | 2,4 giây |
| Cú cắt mỗi 10 giây | 3,2 đến 3,6 | khoảng 4,1 (kể cả chỗ nối clip) |
| Giây có thoại hoặc phụ đề | khoảng 60 đến 80% | khoảng 33% |
| Đoạn không thoại | không quá khoảng 3 giây, luôn có máy chuyển hoặc sự việc | cả clip đi bộ hoặc đứng nhìn |
Phụ đề hiện trên màn hình (không dùng SRT). Phim mẫu gần như cảnh nào cũng có thoại.

## 2. Vì sao T1 bản v11 chậm
Tốc độ cắt gần bằng mẫu (2,4 giây mỗi shot so với khoảng 3 giây); chậm vì **thời gian trên mỗi từ thoại**: T1 dùng 75 giây cho 83 từ (1,1 từ/giây), mẫu dùng khoảng 45 giây cho 112 đến 125 từ. Nghĩa là clip chia quá dài so với lượng thoại, không phải thiếu cú cắt. Cắt nhiều hơn không chữa được; phải gộp beat kịch bản hoặc rút thời lượng.

## 3. Nhịp do kịch bản quyết (ver 21: bỏ mọi ngưỡng)
Nhịp theo kịch bản: cảnh cãi nhau cắt nhanh nhiều shot ngắn, cảnh lắng cắt chậm. Vì vậy **không có** sàn mật độ thoại, trần số cú cắt, trần độ dài shot, giới hạn số shot mỗi clip hay số việc mỗi shot, và không buộc máy quick. Hai phim mẫu chỉ là số liệu tham khảo (mục 1), không phải chuẩn; phim mẫu thứ ba (44 giây, 2,49 cú cắt/10 s, 99% có tiếng, shot dài nhất 7 giây) cho thấy nhịp mẫu cũng không cố định. Skill chỉ chặn lỗi vật lý:
1. **N03:** shot có thoại phải dài ít nhất số từ chia 4,0 giây (nói không kịp); sửa bằng kéo dài shot hoặc chuyển bớt lời sang shot kế.
2. Thoại nguyên văn và đúng thứ tự (`so_thoai.py`, `doc_kich_ban.py dreamina`).
3. Không đoạn chết trong một shot (K05, K06) và vật không tự chuyển tay (C04, kể cả xuyên cảnh).
Cuối clip có đuôi 1 giây như cũ. Hook trong vài giây đầu tập là gợi ý biên tập, không kiểm.

## 4. Chia thời lượng tập
**Có bảng của Dreamina:** `python scripts/doc_kich_ban.py dreamina bao_cao.json N --bang bang.txt --out ke_hoach.json` đọc bảng markdown (Clip, Shot, Giây, Loại shot, Nội dung; ô Clip trống thừa kế clip trên), kiểm: mỗi lời trong ngoặc kép có nguyên văn trong kịch bản và đúng thứ tự, mọi dòng thoại của tập có mặt, tổng giây mỗi clip 4 đến 15, thoại một clip chỉ một cảnh, shot đủ dài cho lời; in tổng clip, shot, giây, cú cắt mỗi 10 giây như số liệu. Ví dụ tập 1 dự án Cut His Name Out: 9 clip, 27 shot, 108 giây, 2,41 cú cắt/10 s, đạt. Việc gán dòng △ (hành động) cho shot làm khi lập Sổ hành động, vì bảng thường viết bằng ngôn ngữ khác kịch bản.
**Không có bảng:** ước lượng như dưới.
`python scripts/doc_kich_ban.py plan bao_cao.json N` ước lượng giây cho từng dòng kịch bản và gom thành clip:
- thoại: 0,314 giây mỗi từ + 0,478 giây mỗi câu (khớp hai phim mẫu); hành động có sự kiện 1,2 đến 3 giây; thẻ thời gian 1 giây; chữ trong cảnh 1,5 giây;
- mỗi cảnh chia cân bằng thành ceil(tổng/14) clip, cắt ở ranh giới dòng (ưu tiên sau câu thoại); cảnh ngắn liền mạch gộp vào clip trước nếu còn chỗ; clip 4 đến 15 giây gồm đuôi 1 giây;
- in từ mỗi giây từng clip như số liệu (không đánh dấu thưa). Với kịch bản dự án Reverse (10 tập) bảng cho 43 đến 74 giây mỗi tập, T1 khoảng 51 giây (bản v11 là 81 giây).
Đưa bảng cho người dùng duyệt ("mặc định" là áp dụng) trước khi viết shot list. Mô hình chỉ là ước lượng; đo lại bằng `do_video.py` trên video thật và chỉnh hằng số khi lệch.

## 5. Kiểm và đo
- `python scripts/kiem_nhip.py --xlsx FILE [--tab "Prompt video T1"]`: in thống kê từng clip (giây truyện, đuôi, số shot, shot trung bình, từ, câu, từ/giây, máy quick) và mã N03 (ERROR, thoát mã 1). Thời lượng truyện không gồm đuôi.
- `python scripts/do_video.py VIDEO.mp4`: đo video thật (điểm cắt bằng ffmpeg, độ dài shot, cú cắt mỗi 10 giây, đoạn lặng từ 2 giây). Chỉ in số liệu để so với mục 1; chuyển cảnh trong cùng bối cảnh có thể bị sót (thử `--cut 0.08`).

## 6. Dựng
Cắt đầu và đuôi mỗi clip khoảng 0,3 đến 0,5 giây, bỏ khoảng lặng giữa lời thoại, L-cut và J-cut, tăng tốc nhẹ 105 đến 110% cho shot không thoại (cẩn thận mặt). Đuôi tham chiếu cắt ở hậu kỳ.


## Đệm giọng trước đuôi (ver 24)
Giờ kết thúc dự kiến của câu = bắt đầu + từ ÷ 2,8 + 0,2 s mỗi chỗ ngắt. Câu cuối của clip phải xong trước (bắt đầu đuôi − 0,8 s) để cắt đuôi ở hậu kỳ không cụt tiếng (N04). Không đủ chỗ: dời câu lên, chuyển lời sang clip sau, thêm shot phản ứng im lặng, hoặc kéo dài clip tới 15 s. Chạy `do_giong.py` trên video thật (D02).
