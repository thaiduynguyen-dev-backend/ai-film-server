# Cách kết clip cuối tập (câu treo kịch tính)

**Hai kiểu kết, chọn theo việc tập sau có cần tham chiếu khung cuối tập này hay không** (xem mục 0). Độ tin cậy của phép chọn A/B: **đang thử** (chưa chạy trên Dreamnia).

## 0. Chọn kiểu A hay B
Đọc `kieu_mo_tap_sau`, `tham_chieu_khung_cuoi` và `diem_noi` trong META của tập N (skill kich-ban-seedance-ver-9 ghi; `nhap_kich_ban.py` chọn sẵn A hoặc B; xem `giao-thuc-2-skill.md` mục 4). Hỏi: clip đầu tập N+1 có cần khung cuối của tập N để định vị không? Cần khi tập sau mở liền cùng cảnh, cùng vị trí nhân vật hoặc cùng đạo cụ đang cầm. Không cần khi tập sau mở ở địa điểm hoặc thời điểm khác.

| | Kiểu A: tập sau KHÔNG cần tham chiếu | Kiểu B: tập sau CẦN tham chiếu |
|---|---|---|
| Shot cuối | Cận mặt nhân vật chính, giữ 2 đến 4 giây, cắt cứng, **không có đuôi** | Shot kể chuyện cuối (cận hoặc wide) rồi **đuôi tham chiếu 1 giây** (wide, tĩnh, không sự kiện truyện, bị cắt ở hậu kỳ) thấy đủ mọi thứ tập sau cần |
| Chỗ đặt cận mặt đỉnh cảm xúc | Chính là shot cuối | Shot kể chuyện cuối, ngay trước đuôi |
| Nét mặt đổi trạng thái | Ở khung cuối | Ở shot kể chuyện trước đuôi (đuôi không có sự kiện) |
| Thay đổi 1 đến 1,5 giây cuối | Nét mặt đổi hoặc yếu tố mới xâm nhập | Không có: đuôi chỉ giữ vị trí; sự kiện câu treo nằm ở shot trước đuôi |
| END state | Như luật thường | Bắt buộc ghi đủ mọi thứ trong khung, khớp START STATE tập sau |
| Kiểm | `kiem_prompt.py --clip TnC.. --last-clip close` | `kiem_prompt.py --clip TnC.. --last-clip tail`; `kiem_khung.py` K15 |

**Chưa biết tập sau mở thế nào thì mặc định kiểu B.** Kiểu B chỉ mất nét mặt ở khung cuối; kiểu A có thể làm tập sau mất định vị. Ghi kiểu đã chọn và lý do vào Thông tin cố định (mục Kết tập). Phần mô tả bên dưới (mục 1 đến 4) viết cho kiểu A; kiểu B dùng cùng cấu trúc nhưng đảo hai shot cuối như bảng trên.

Nguồn: phân tích video tham khảo `My F-Rank Bug is the S-Rank Hive Queen ... NetShort.mp4` (dọc 720x1280, 30 fps, dài 185 giây, **một mẫu duy nhất**). Mình xem hình và đo âm lượng, không nghe được lời; phụ đề trong khung là tiếng Anh. Người dùng chốt dùng cách kết này cho tập Reverse, nay chia thành kiểu A và B theo mục 0. Độ tin cậy: **đang thử** (chưa chạy trên Dreamnia).

## 1. Cấu trúc 10 giây cuối [Đã thấy], giây tính theo video tham khảo
| Giây | Cỡ cảnh và nội dung | Vai trò |
|---|---|---|
| Khoảng 158 đến 175 | Kẻ ác nói ba câu leo thang, mỗi câu xen một cận mặt nạn nhân bị thương dưới đất; câu cuối đánh vào vết thương sâu nhất (mẹ nạn nhân đã chết vì quả trứng vô dụng); đám đông cười ở giữa | Dồn áp lực |
| 175,6 đến 179,8 (khoảng 4 giây) | Hành động không đảo ngược: kẻ ác tung quả trứng (insert quả trứng bay, bàn tay nạn nhân duỗi ra không với kịp) | Sự kiện quyết định, nhân vật chính thất bại |
| 179,8 đến 183,7 (khoảng 3,9 giây) | Cận mặt nhân vật chính, máy thấp sát đất, bàn tay duỗi vào ống kính, hét "No!" (một từ) | Đỉnh cảm xúc, giữ lâu |
| 183,7 đến 185,1 (khoảng 1,4 giây) | Ánh sáng vàng và tia lửa bùng từ ngoài khung, ánh sáng chuyển tím, nét mặt đổi từ giận sang mắt mở to kinh ngạc | Yếu tố mới xâm nhập |
| Khung cuối | Cận mặt giữa lúc sự kiện; **cắt cứng**, không fade, không chữ "to be continued", không cho thấy kết quả | Câu treo |

Âm thanh: mức âm giữ cao đến hết (trung bình khoảng -11 đến -17 dB), có đỉnh đúng lúc ánh sáng bùng, không giảm dần. Nhịp cắt 40 giây cuối: cảnh dài 3 đến 6 giây, rồi 1,2 giây, 3 giây, giữ 3,9 giây, bùng nổ 1,4 giây.

## 2. Công thức [Đề xuất]
1. **Leo thang theo bậc:** ba nhịp đòn, mỗi nhịp mạnh hơn, nhịp cuối đánh vào nỗi đau sâu nhất. Mỗi nhịp có phản ứng của nạn nhân (theo `phan-ung.md`).
2. **Một hành động không đảo ngược** ngay trước khung cuối (vật bị ném, cửa đóng, tờ giấy bị ký). Nhân vật chính cố ngăn hoặc đáp trả và thất bại hoặc bị chặn.
3. **Giữ cận mặt nhân vật chính ở đỉnh cảm xúc** khoảng 2 đến 4 giây (cỡ cảnh Cận mặt; góc máy theo quyền lực lệch).
4. **Một thay đổi trong 1 đến 1,5 giây cuối:** hoặc yếu tố mới xâm nhập (ánh sáng, âm thanh, tiếng chuông, người xuất hiện), hoặc đổi trạng thái nét mặt (từ chống cự sang quyết đoán, từ giận sang kinh ngạc).
5. **Cắt cứng giữa sự kiện:** không fade, không chữ, không kết quả, âm thanh còn lớn.
6. **Nhịp co lại về cuối rồi giữ:** shot trước ngắn dần, shot cận mặt đỉnh giữ lâu hơn, shot cuối ngắn nhất.

## 3. Quy tắc ngoại lệ cho clip cuối tập
- **Kiểu A** (không đuôi): shot cuối tập là Cận mặt hoặc Đặc tả, không cần cho thấy đủ mọi thứ vì tập sau không dùng khung cuối. **Kiểu B** (có đuôi): kết bằng đuôi tham chiếu 1 giây; sự kiện câu treo xảy ra ở shot kể chuyện ngay trước đuôi.
- **Luật "không dừng, không giữ" của HARD RULES** áp cho cú cắt giữa các shot. Ở shot cận mặt cuối tập, nhân vật **giữ ánh nhìn** nhưng vẫn có chuyển động nhỏ (hơi thở, chớp mắt, mắt đổi hướng, môi run), không phải tư thế đông cứng.
- Chạy `kiem_prompt.py --clip <clip cuối tập> --last-clip close` (kiểu A: bỏ W04, bật W11) hoặc `--last-clip wide` (kiểu B: kết bằng đuôi tham chiếu). Luôn kèm `--clip` để cờ không áp cho cả tab.

## 4. Ví dụ áp dụng (dự án Reverse, T1C09, hướng 1, đã chốt)
**Kiểu A** (nếu tập 2 mở ở nơi khác). Không thêm tình tiết. Bảng nhịp cho clip 12 giây (co từ mẫu tham khảo):
| Giây | Cỡ cảnh, góc máy | Diễn biến | Phản ứng |
|---|---|---|---|
| 0 đến 4,5 | Cận Nora, 3/4 trước, push-in | Nora đáp câu treo của Damian | Môi và hàm siết, mắt không rời Damian |
| 4,5 đến 6 | Cận Damian, 3/4 trước | Damian nghe | Đồng tử co lại, nụ cười lạnh méo đi một chút |
| 6 đến 7,5 | Two-shot ngang hông | Hành động không đảo ngược: Damian buông cằm, hất mặt Nora sang bên | Đầu Nora giật sang bên, tóc ướt hất theo, lảo đảo nửa bước nhưng giữ vững |
| 7,5 đến 11 | Cận Nora, 3/4 trước, push-in, giữ khoảng 3 giây | Nora quay mặt lại nhìn thẳng Damian, môi rớm máu | Nét mặt đổi từ chống cự sang quyết đoán ở khung cuối |
| Khung cuối | Cận mặt hoặc đặc tả mắt ở 1 giây cuối | Giữ ánh mắt, cắt cứng | Âm thanh còn lớn (nhịp thở, tiếng bánh xe) |
**Kiểu B** (nếu tập 2 tiếp tục ngay cảnh này; **mặc định cho T1C09** khi chưa biết). Giữ phần Nora đáp, Damian nghe, hất mặt; đổi hai shot cuối: cận Nora giữ khoảng 2,5 giây, nét mặt đổi sang quyết đoán ở đây; rồi shot cuối wide khoảng 1,5 giây thấy cả Nora và Damian (vị trí, tóc ướt, tay Damian vừa buông, hai người nhìn nhau), cắt cứng, âm thanh còn lớn. Lưu ý: ở bản v26 của dự án, T1C09 đã kết bằng wide two-shot, tức đã gần với kiểu B.

Lưu ý: "hất mặt" là chi tiết mới ở mức hành động, cần báo AI kịch bản; Dreamnia nhạy với động tác tác động lên mặt (xem `kiem-duyet.md`).

## 5. Giới hạn
Một video mẫu dài 3 phút, không cùng nhịp tập Reverse; con số giây cần điều chỉnh theo độ dài tập. "Yếu tố mới" trong video mẫu suy từ hình, không biết trong cốt truyện là gì.
