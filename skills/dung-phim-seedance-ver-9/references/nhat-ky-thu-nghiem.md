# Nhật ký thử nghiệm (để không phải thử lại)

Đây là kết quả các lần thử trong giai đoạn làm skill, trên Dreamnia (Seedance 2.5). Skill **không** biến chúng thành quy tắc cứng: quy tắc location lấy từ bộ tài liệu Seedance mà người dùng cung cấp. Dùng nhật ký này để biết vì sao một số cách bị bỏ và để ghi tiếp kết quả mới vào Nhật ký của file xlsx.

## Mục lục
1. Đã chạy được
2. Đang thử (chưa kiểm chứng)
3. Đã thử, không chọn
4. Lỗi prompt đã gặp và cách sửa
5. Cách ghi kết quả mới

## 1. Đã chạy được
- Clip 15 giây, 5 shot, 4 cú hard cut trên hành động, 3 nhân vật, thoại ở cận mặt 3/4: chạy được. Chuyển động và nhân vật ổn khi dùng sheet nhân vật (cận mặt bên trái, ba toàn thân bên phải) và prompt theo khung 12 khối.
- Ảnh đạo cụ thường: một ảnh, một góc 3/4, nền xám phẳng (BanhKem, GayKiem, GayKiemRut, TachTra, AmTra, VoanDen, XeLan) được người dùng chốt. Giấy tờ: cũng một ảnh một vật như đạo cụ thường nhưng **chi tiết hơn nhiều** (chất liệu, tuổi, dấu vết, chữ, con dấu); người dùng chốt hướng này.
- Thoại ở shot cận mặt người nói (góc 3/4): người dùng đánh giá "rất ổn"; thành mặc định.
- Giới hạn độ dài prompt: **15.000 ký tự** (hỏi trực tiếp Dreamnia). Prompt đầy đủ 5 shot dài 12.000 đến 13.500 ký tự.
- Dreamnia tạo video **không có trần** khi ảnh tham chiếu là mô hình 3D hoặc ảnh trên xuống bỏ mái (video lộ trời). Ghi vào quy tắc phòng kín.

## 2. Đang thử (chưa kiểm chứng)
- **Bộ 6 ảnh location theo tài liệu Seedance** (Master, cửa, trái, phải, trên xuống, sát sàn) kèm Master khi tạo ảnh còn lại: chưa chạy trọn trong một clip. Ảnh Master một khung không thể thấy hết bốn tường.
- Dòng **Lighting ba lớp** ở cuối prompt, dòng **Materials and texture** ở đầu (35mm, hạt phim, bụi...): chưa chạy. Nếu video chậm, bỏ "35mm film texture" trước.
- **Ảnh đầu = khung cuối clip trước:** người dùng báo Dreamnia **không giữ đúng ảnh làm first frame**, nên bỏ shot 0 (giữ 0,1 s) và cho đầu clip sau dùng **góc máy khác** khung cuối clip trước; ảnh chỉ để định vị trí. Đã có bản dùng cùng góc máy (v22) bị bác. Cách mới chưa chạy lại.
- **Audio ElevenLabs** làm tham chiếu giọng: chưa chạy; chưa biết giới hạn số audio và độ dài.
- **Liền mạch hành động** (trạng thái cuối đang chuyển động, thoại chồng hành động) để hết khoảng dừng khoảng 1,2 giây ở ranh giới khối: đã sửa prompt nhưng chưa có xác nhận kết quả cuối.
- **Tối đa 5 shot** mỗi clip và **tối đa 50 tham chiếu**: 5 shot đã chạy; 50 tham chiếu là con số người dùng ghi, chưa kiểm chứng.
- Flycam và xoay quanh ở không gian mở: chưa test trong video thật.
- **Video làm tham chiếu location** ("moving reference": video máy đi một vòng quanh phòng, dùng làm tham chiếu): chưa thử vì chưa biết Dreamnia nhận video tham chiếu không và giới hạn bao nhiêu giây.

- **T1C01 phim Reverse** (cổng, 12 giây): ra 10 giây; shot 2 và 3 đạt; shot 1 sai (máy sau lưng Nora nhìn về cổng; Nora ở ngoài cổng, cổng đóng trước mặt). Đã sửa bằng máy trong cổng nhìn ra, chưa chạy lại.
- **T1C02 phim Reverse** (phòng bệnh, 15 giây): bốn bản bị chặn kiểm duyệt rồi một bản qua; bảng đầy đủ ở `kiem-duyet.md` mục 1. Chưa biết yếu tố quyết định.
- **Chạm nhẹ vào mặt, bóp cằm:** người dùng báo vẫn qua được; chưa ghi rõ clip.

- **Camera ghi bằng ảnh địa điểm thay vì hướng nhìn:** shot 4 T1C03 ra đúng sau khi chỉ ghi dùng PhongBenhSau (bản ghi hướng ra sai địa điểm). Mới áp cho T1C04 đến T1C09, chưa chạy.
- **Lỗi T1C03 lần 2:** Elena chỉ tay ở khung 0 (START STATE viết từ kế hoạch), không xoay người đi về cửa, MeNora ngồi dậy cầm giấy (không khóa trạng thái), Nora không cầm xấp giấy khi ký (đồ cầm không nhắc lại). Đã thêm quy tắc nối clip một nguồn, In frame, khóa nhân vật thụ động.

- **T1C04 phim Reverse (người dùng giữ clip):** vị trí và bối cảnh tốt; lỗi logic: thiếu cảnh Baker mở cửa đón Nora, điện thoại lộ to cạnh túi (phải mở túi trước). Khung cuối thật khác kế hoạch (Baker đứng thẳng tay buông, Nora đứng ở cửa đôi) nên START STATE T1C05 lấy theo khung thật.

- **T1C03 phim Reverse, kiểm tra bản quyền:** Dreamnia chặn vì chữ in trên giấy báo nợ và giấy chứng nhận. Sau khi prompt thêm quy tắc không chữ đọc được trên mọi giấy (ảnh tham chiếu giữ nguyên) clip chạy được; chưa biết ảnh hay prompt quyết định (`kiem-duyet.md` mục 7).
- **T1C03 lần 3:** shot 4 ghi hướng nhìn ra sai địa điểm (giường, monitor); chỉ ghi dùng ảnh PhongBenhSau thì ra đúng.
- **T1C04 phim Reverse (người dùng giữ clip):** vị trí và bối cảnh tốt; lỗi logic: thiếu cảnh Baker mở cửa đón Nora, điện thoại lộ to cạnh túi (prompt ghi "phone in its open edge"), Nora đứng yên khi bị lấy túi. Từ đó có `phan-ung.md` và quy tắc thao tác đồ vật.
- **Nhịp tập Reverse:** đo 111 giây, shot trung bình 3,5 giây, 2,1 cú cắt mỗi 10 giây trong clip, 100% khối máy steady, thoại 33% thời lượng; video tham khảo shot trung bình 2,7 giây, 3,5 đến 4,3 cú cắt mỗi 10 giây (`nhip.md`). Chưa thử ngưỡng mới trên Dreamnia.
- **Kết tập:** rút cấu trúc từ video tham khảo (`ket-tap.md`); chưa thử. Ver 4: chia kiểu A (cận mặt, tập sau không cần tham chiếu) và kiểu B (góc rộng sau một cận mặt, tập sau cần tham chiếu); chưa thử.
- **Bỏ mốc 60 đến 90 giây (ver 4):** người dùng bỏ mục tiêu thời lượng tập; biên kịch tự chọn số cảnh, skill không cảnh báo tập dài. Tập 1 dài 111 giây giữ nguyên.
- **Tab Yêu cầu AI kịch bản cũ (ver 4):** thay ở ver 5 bằng tab "Yêu cầu kịch bản" (6 khối) cho skill kich-ban-seedance-ver-9; chưa dùng thật.
- **Ver 5, hai skill dùng chung xlsx:** tab Sổ chuẩn, Kịch bản T{N}, Trạng thái kịch bản; `nhap_kich_ban.py` chọn kiểu kết A hoặc B theo ĐIỂM NỐI và đề xuất gộp beat thành clip (thời lượng ước lượng là suy luận). Thử trên tập 2 Reverse với dữ liệu giả; chưa chạy trên Dreamnia.

## 3. Đã thử, không chọn
| Cách | Kết quả |
|---|---|
| Ảnh một tờ nhiều ô (lưới 6 ô, lưới 4 góc) làm tham chiếu phòng | Khi máy đổi hướng, model nhảy giữa các ô như các cảnh riêng |
| Ảnh 3D thu nhỏ xiên cộng một ảnh đối diện | Đỡ hơn lưới ô nhưng phòng vẫn biến đổi khi máy xoay qua nhiều tường |
| Cặp hai ảnh góc 45 độ đối diện (Tây-Nam và Đông-Bắc) | Người dùng báo "góc 45 vẫn chưa ổn" |
| Ảnh trên xuống 3:4 (tường gập) rồi tạo ảnh góc máy cho từng shot | Ở bước ảnh: bốn tường đạt (cửa lật 180 độ được đọc đúng, có trần). Cần mô tả cách đọc tường gập. Không chọn vì tốn nhiều ảnh và vì người dùng chốt theo tài liệu Seedance |
| Outline (nét viền) cho khung đầu hoặc cho từng khối | Kiểm soát vị trí tốt, nhưng outline sai thì video sai theo, và vẽ lâu. Khung đầu video từng mở ra sai hướng so với outline |
| Video máy đi ngang qua phòng để lấy khung tham chiếu | Lỗi: bàn trang điểm bị nhân đôi hoặc nhân ba, máy đi sát giường, khung cuối không phải góc yêu cầu |
| Camera xoay quanh nhóm người trong phòng kín | Không dùng được; chỉ dùng orbit ở không gian mở |
| Ảnh 360 (equirectangular) làm tham chiếu phòng | Đã soạn prompt, chưa có kết quả chạy; có thể chép độ méo của phép chiếu |
| Sheet tham chiếu nhiều panorama và chữ (PhongNgu1) | Chuyển động và nhân vật ổn nhưng bối cảnh chưa đúng; sheet dễ làm lọt chữ, nhãn vào cảnh |
| Ba ảnh tham chiếu phòng (trên xuống, nhìn Bắc, nhìn Nam) | Chất lượng kém hơn dùng một ảnh |
| Sheet bốn ô cho giấy tờ (3/4 lớn, mặt trước phẳng, cạnh, mặt sau) | Tờ giấy trông phẳng, đồ họa, quá đơn giản; người dùng muốn một ảnh một vật nhưng chi tiết hơn |
| Sheet đạo cụ nhiều góc (ô lớn cộng ba ô nhỏ trước, bên, sau) | Người dùng thấy quá phức tạp; đạo cụ chỉ cần một ảnh, một góc 3/4, mỗi trạng thái một ảnh riêng |
| Tạo ảnh góc máy bằng tọa độ phần trăm trên ảnh trên xuống | Model đảo hướng; nói bằng tên tường thì đúng |
| Prompt ảnh góc máy có danh sách "phải có trong khung" | Model dồn đồ vật vào cho đủ (hai cửa sổ dính nhau, tường bị nén) |

## 4. Lỗi prompt đã gặp và cách sửa
Sheet nhân vật ra **nét Đông Á** khi prompt không quy định ngoại hình theo thị trường: skill nay có mặc định châu Âu và châu Mỹ (gốc và nét mặt cụ thể trong `THE PERSON`, kiểm khi duyệt ảnh). Bảng đầy đủ nằm ở `khung-prompt-video.md` mục 8. Tóm tắt các lỗi lớn: khoảng dừng ở ranh giới khối; vai nhân vật che mặt người nói; đồ vật không mong muốn sau lưng người nói; khung đầu sai hướng; mất trần; nhân đôi đồ vật; prompt quá 15.000 ký tự.

## 5. Cách ghi kết quả mới
Mỗi lần người dùng báo kết quả chạy, ghi một dòng vào Nhật ký của file xlsx (`add-log`): tập, mục (clip hoặc ảnh), kết quả, lỗi, cách sửa, trạng thái giả thuyết (Đang thử / Đã chạy được / Bỏ). Khi một giả thuyết "Đang thử" được xác nhận, cập nhật mục 1 của file này trong lần cải tiến skill sau.


## Bài học thật từ tập 2 Reverse (ver 6 và 7)
- **Nhân vật đã rời phòng xuất hiện lại không có cảnh vào** (Baker ra khỏi Sảnh chính ở T1C03, tập 2 đặt anh đứng cạnh lò sưởi vì một giả định chưa xác nhận): đã gặp thật, video dựng Baker đứng ngay sau hai nhân vật chính. Từ đó: sổ hiện diện, E21 đến E23 phía kịch bản, kiểm nguồn xuất hiện ở `kiem_noi_clip.py`.
- **Bên tay đổi giữa hai clip** (tay phải giữ cằm ở khung cuối T1C09, thành tay trái ở cận đầu T2C01): đã gặp thật. Từ đó: tả LEFT hand và RIGHT hand, giữ họ bố cục với ảnh đầu, ghi bên trong Khung cuối thật.
- **Góc máy lặp** (mọi wide kết clip cùng một trạm từ T1): đã gặp thật. Từ đó: xoay trạm bắt buộc (G01, G02).
- **Hướng máy lọt lại vào prompt** dưới dạng "from the west wall", "looking north": gặp khi viết T2. Từ đó K09 và bảng trạm chỉ để tính.
- Các luật mới (không quá 3 giây, xoay trạm, tay trái phải, bảng trạm) chưa chạy thật trên Dreamnia: vẫn là giả thuyết.

## Ver 8: các quyết định
- **Shot 1 của clip nối bằng ảnh đầu khác khung cuối cả trạm lẫn cỡ cảnh** (người dùng chốt): bỏ ngoại lệ "giữ họ bố cục" thêm ở ver 6; rủi ro đổi bên tay xử lý bằng LEFT hand, RIGHT hand, cạnh khung và Khung cuối thật. Chưa chạy thật.
- **Chẩn đoán nhịp T2** (người dùng chỉnh): xoay trạm và lật phía không phải nguyên nhân; nguyên nhân chính là thoại ít trong cảnh đối đầu và body language nghèo ở shot wide; chuyển động máy đơn điệu chỉ một phần. Từ đó: W15, W16 và `dien_xuat` phía kịch bản, K11 và K12 phía dựng. Chưa kiểm chứng bằng video.
- **Nhịp**: bỏ mục tiêu shot trung bình 2,5 giây và khối quick bắt buộc; còn K05, K06 và gợi ý.
- **Khung cuối thật là nguồn trạng thái duy nhất**; dòng Hiện diện trong Sổ chuẩn chỉ là dự phòng.

## Ver 9: các quyết định
- **Đuôi tham chiếu 1 giây** (người dùng chốt): shot wide cuối clip chỉ để làm ảnh đầu cho clip sau, bị cắt ở hậu kỳ, không sự kiện truyện; mặc định cùng trạm với ảnh đầu của chính clip. Thay chính sách "wide kết clip xoay trạm" (bỏ G02) và luật "shot cuối là diễn biến thật". Đuôi tính vào trần 5 shot. Chưa chạy thật.
- **Sổ sự kiện (K13, K14)** sau lỗi T2C01 shot 2 lặp lại cảnh tay rời cằm.
- **Khung cuối thật** thêm cột Bên khung, Hướng mặt, Nền sau lưng (đã đọc ở cả hai skill; chưa so tự động bên khung với START STATE, chỉ lưu và in).
- Thử nghiệm ba biến thể đuôi (cùng trạm ảnh đầu, trạm đối diện kèm câu neo nền, không đuôi) chưa chạy: đuôi cùng trạm vẫn là giả thuyết.
