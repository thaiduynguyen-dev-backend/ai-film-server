# Nhịp phim short drama (ver 17)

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

## 3. Quy tắc nhịp
1. **Mật độ thoại:** clip có từ 2 câu thoại trở lên thì số từ thoại chia thời lượng truyện không dưới `mat_do_thoai_toi_thieu_tu_moi_giay` (mặc định 2,0; ver 18 nâng 1,8 lên 2,5, ver 20 hạ về 2,0 vì nhịp video thật bị nhanh). Clip hành động ít lời không thể đạt ngưỡng: khai mã clip vào `mien_mat_do_clip` và ghi lý do ở cột Phản biện (không kéo dài hay cắt chuỗi nhân quả cho đủ mật độ). Dưới ngưỡng là ERROR N01; sửa bằng cách gộp thêm beat hoặc rút clip. Clip cố ý không thoại (cảnh hành động, kết tập) khai trong `mien_mat_do_clip`.
2. **Câu thoại đầu** của clip có thoại ở shot 1 bắt đầu không muộn hơn 1,5 giây (N02).
3. **Shot thoại** không dài hơn số từ chia 2,8 cộng 1,5 giây (N03); lời dài tách qua nhiều shot, xen cận phản ứng khoảng 1 giây.
4. **Không có đoạn chết:** đoạn không thoại không quá khoảng 3 giây mà không có máy chuyển hoặc sự việc (K05, K06 đã chặn trong từng shot).
5. **Máy:** clip từ 3 shot kể chuyện trở lên có ít nhất một khối máy quick hoặc handheld (N04); vẫn một chuyển động máy mỗi khối.
6. **Hook trong 3 giây đầu** của tập: xung đột hoặc hình ảnh có câu hỏi; cảnh dẫn không quá khoảng 5 giây.
7. Thoại **nguyên văn**, không cắt chữ; đổi giọng "low, quiet" sang "sharp, clipped" khi cần nhanh hơn.

## 4. Chia thời lượng tập
`python scripts/doc_kich_ban.py plan bao_cao.json N` ước lượng giây cho từng dòng kịch bản và gom thành clip:
- thoại: 0,314 giây mỗi từ + 0,478 giây mỗi câu (khớp hai phim mẫu); hành động có sự kiện 1,2 đến 3 giây; thẻ thời gian 1 giây; chữ trong cảnh 1,5 giây;
- mỗi cảnh chia cân bằng thành ceil(tổng/14) clip, cắt ở ranh giới dòng (ưu tiên sau câu thoại); cảnh ngắn liền mạch gộp vào clip trước nếu còn chỗ; clip 4 đến 15 giây gồm đuôi 1 giây;
- in từ mỗi giây từng clip, đánh dấu clip dưới ngưỡng. Với kịch bản dự án Reverse (10 tập) bảng cho 43 đến 74 giây mỗi tập, T1 khoảng 51 giây (bản v11 là 81 giây).
Đưa bảng cho người dùng duyệt ("mặc định" là áp dụng) trước khi viết shot list. Mô hình chỉ là ước lượng; đo lại bằng `do_video.py` trên video thật và chỉnh hằng số khi lệch.

## 5. Kiểm và đo
- `python scripts/kiem_nhip.py --xlsx FILE [--tab "Prompt video T1"]`: in thống kê từng clip (giây truyện, đuôi, số shot, shot trung bình, từ, câu, từ/giây, máy quick) và mã N01 đến N04 (ERROR, thoát mã 1). Thời lượng truyện không gồm đuôi.
- `python scripts/do_video.py VIDEO.mp4`: đo video thật (điểm cắt bằng ffmpeg, độ dài shot, cú cắt mỗi 10 giây, đoạn lặng từ 2 giây). Chỉ in số liệu để so với mục 1; chuyển cảnh trong cùng bối cảnh có thể bị sót (thử `--cut 0.08`).

## 6. Dựng
Cắt đầu và đuôi mỗi clip khoảng 0,3 đến 0,5 giây, bỏ khoảng lặng giữa lời thoại, L-cut và J-cut, tăng tốc nhẹ 105 đến 110% cho shot không thoại (cẩn thận mặt). Đuôi tham chiếu cắt ở hậu kỳ.
