# Lỗi hay gặp khi AI viết kịch bản (đã xảy ra, có ca thử)

Nguồn: các vòng làm việc thật với AI viết kịch bản trước đây và nhật ký dựng Reverse. Đọc trước khi viết tập đầu tiên; sau mỗi lần script bắt lỗi mới, thêm một dòng vào đây.

| # | Lỗi | Biểu hiện thật | Cách ngăn | Script |
|---|---|---|---|---|
| 1 | Số đếm tiêu đề sai | ghi 13 âm tiết, liệt kê ra 11; câu ghi 13 mà thật 15; hơn một nửa số đếm tự ghi bị lệch | không ghi số tay; script đếm; số sau `->` bằng số cuối danh sách | E03 |
| 2 | Danh sách đánh số không chép đúng câu | thay "Cô" bằng "Anh", "Ai" bằng "Anh" khi đánh số | chép đúng từng chữ; script so từng từ | E03 |
| 3 | Thoại vượt trần | câu 22 âm tiết trong ví dụ khi trần là 14; câu tiếng Anh 15 từ | script đếm trước khi đưa | E04 |
| 4 | Thêm câu để đủ số chữ | thêm "ánh đèn quét qua kệ", "giày dẫm lạo xạo" để vào một dải thời lượng | không có mục tiêu thời lượng; xóa câu độn | W19, đọc |
| 5 | Thay chữ bằng định danh để giảm số đếm | "cuộn vải xám tro" thành "CuonVaiXam" | quy ước đếm; không thay | đọc |
| 6 | Sửa câu thoại đã chốt | đổi 11 âm tiết thành 13; tự đặt danh xưng "Madame Xiao" | câu đã chốt chỉ đổi khi người dùng yêu cầu; danh xưng chốt một lần | đọc |
| 7 | Ngôn ngữ máy quay và hậu kỳ | "FLASH CUT TO", "tông vàng đơn sắc", "tỷ lệ khung hình thu hẹp", "Macro Close-up" | dùng `[KÝ ỨC]` và `[HIỆN TẠI]`, khác biệt bằng thứ nhìn thấy | E06 |
| 8 | Chạm người và vũ khí trong ví dụ | "kéo tay", "nắm cổ tay", "dùi cui điện", "cắt dây điện bằng kéo" | NHE: đồ vật và mặt sàn; VUA: chỉ tiền lệ | E07 |
| 9 | Chữ đọc được trên đạo cụ | nhãn kim loại khắc "ADB", dây đeo "Trợ lý tạm thời", số "50.000 EUR" tẩy xóa, tên khách sạn thật | nhận diện bằng hình, màu, ký hiệu | E08 |
| 10 | Đe dọa mạng sống và thiết bị y tế trong thoại | "rút ống thở chuyển viện lúc này là chết", "đền mạng", "con khốn" | từ thanh toán, bảo hiểm, patient monitor | E09 |
| 11 | Giải quyết ngay tại ngưỡng paywall | T10: nhân vật chính đập vật chứng, phản diện lùi và hợp đồng bị chặn | tập ngưỡng chỉ đặt câu hỏi; `cau_hoi_mo` | E20, B02 |
| 12 | Nhân vật chính được cứu | nam chính giải vây ở T3, T4, T6, T8 | nữ chính tự thoát hoặc tự đổi chác; nam chính tối đa 1 lần mỗi khối | B08 |
| 13 | Tay cầm hai vật, vật rời tay chủ | "rút bật lửa đặt lên bàn" khi nhân vật không được rời vật đó | Prop Lock từng beat; `never_do` | E10, đọc |
| 14 | Tầm với và bước chân | rút vật ở xa 1,2 m không bước; "lùi hai bước" ra 2,5 m | 0,7 m mỗi bước; tọa độ khớp | E12 |
| 15 | Liền mạch nhưng khác địa điểm hoặc giờ | T6 sang T7 liền mạch mà đổi phòng, nhảy 45 phút; một tập chạy 9 giờ | liền mạch = cùng địa điểm, cùng giờ; ngược lại là CUT | B03, E13 |
| 16 | Khối khởi tạo lệch khối thoát | tư thế, vật trong tay, vị trí đổi giữa hai tập liền | chép nguyên văn khối thoát | E13 |
| 17 | Vật biến mất | bật lửa vắng khỏi khối thoát và Prop Lock vài tập sau khi đã nhặt | Prop Lock và danh sách vật đầy đủ | E10, W11 |
| 18 | Mầm gieo chưa đủ xa, hoặc không có trong video | gieo T4 thu T6 ghi "gieo T5"; "gieo ở T1" cho vật không có trong tập đã dựng | khoảng cách tối thiểu 2; `xac_nhan_trong_video` | E16, B07 |
| 19 | Bằng chứng không minh oan | "sợi chỉ chỉ kho nội bộ mới có" trong khi nhân vật chính cũng làm ở kho; trái vật đã chốt là của chính cô | chuỗi bốn mắt xích; so sánh bằng hình | đọc |
| 20 | Mâu thuẫn do vá lỗi | vá lỗ hổng này làm vỡ chỗ khác (gia phả, lịch sử bật lửa, thời điểm biết) | sau mỗi vá, chạy lại kiểm cả phim và đọc ma trận bí mật | B06, đọc |
| 21 | Phân loại sai câu treo và mã thoại | "tối hậu thư" không có hai lựa chọn; "bắt quả tang" gắn mã đe dọa tài chính | định nghĩa ở `kich-ban-tong.md`, `tap-chi-tiet.md` | đọc |
| 22 | Số tuổi trong hồ sơ nhân vật | "26 tuổi", "46 tuổi" | chỉ nhóm tuổi | B10 |
| 23 | Mặc định sai thị trường | đặt mặc định thị trường châu Á và thoại tiếng Việt cho dự án Âu Mỹ | mặc định của người dùng là Âu Mỹ, tiếng Anh Mỹ | đọc |
| 24 | Nhãn nguồn gắn quá tay | gắn [CHẮC] cho điều phụ thuộc khu vực; [TỪ THỰC TẾ NỀN TẢNG] cho quy tắc tự đặt | nhãn nghiêm ngặt (xem `SKILL.md`) | đọc |
| 26 | Nhân vật xuất hiện không có cảnh vào | Baker đã ra khỏi Sảnh chính ở T1C03, tập 2 đặt Baker cạnh lò sưởi, video dựng Baker đứng ngay sau hai nhân vật chính | sổ hiện diện trong Sổ chuẩn; beat `vao:`; không dùng giả định chưa xác nhận | E21, E22, E23 |
| 27 | Ước lượng giây ở cấp tập sai | script in số giây từ đếm chữ (chia 4,5) lệch nhiều so với kế hoạch clip; chưa có số đo thật | bỏ ước lượng giây cấp tập; chỉ đếm đơn vị | `kiem_tap.py` |
| 28 | Cảnh đối đầu ít thoại | T2: 11 lượt thoại (30% thời lượng), nhiều cảnh chỉ hành động; đọc rời rạc | cấu trúc đòn, đỡ, phản đòn; mật độ 40% đến 45% ở cảnh đối đầu | W16 |
| 29 | Wide thiếu body language | nhân vật đứng và nhìn trong shot wide | bảng dien_xuat, dòng dien: mỗi beat | W15 |
| 30 | Diễn lại sự kiện giữa hai shot | T2C01: Damian đã buông cằm ở shot 1, shot 2 viết lại cảnh tay rời; video dựng lại găng ở cằm | sự kiện đổi trạng thái chỉ diễn một lần, trạng thái kế thừa (phía dựng: K13, K14) | `sinh_prompt.py` |
| 25 | Tự mâu thuẫn trong cùng một lượt | tự kiểm ghi "khớp 100%" khi bảng đối chiếu cho thấy lệch | không viết "chuẩn xác" khi chưa chạy script | đọc |

## Cách dùng như bộ thử
`tests/chay_thu.py` cấy 16 loại lỗi vào tập mẫu và yêu cầu script bắt đúng mã. Khi thêm quy tắc mới vào script, thêm một ca thử cho nó.
