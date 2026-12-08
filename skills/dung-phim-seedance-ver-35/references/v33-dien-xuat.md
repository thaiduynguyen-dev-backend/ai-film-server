# Diễn xuất: biểu cảm, chuyển động, body language (ver 33)

Bổ sung cho `v31-bodylanguage.md`, `dien-xuat.md`, `phan-ung.md`. **Nguyên tắc:** prompt video chỉ ghi điều **diễn ra** (mặt, thân, tay, hướng nhìn, thoại); chi tiết dài nằm trong spec. Không viết thêm danh sách điều cấm; nếu cần loại một biểu hiện thì nói thẳng cái nên có ("eyes narrowed, no smile" ngắn gọn một chỗ).

## Bảng DIENXUAT (mỗi dòng thoại một hàng)
| Cột | Nội dung |
|---|---|
| cam_xuc | Cảm xúc nền và ẩn ý (ví dụ lạnh, kiểm soát, đe dọa ngầm) |
| nhin | Đích nhìn: nhân vật hoặc vật mốc có trong spec |
| mat | Mắt, mày, môi, hàm (tiếng Anh, dùng được nguyên trong prompt) |
| than | Vai, tư thế, hơi thở |
| tay | LEFT/RIGHT hand làm gì (khớp ma trận) |
| chuyen_dong | Đứng dậy, lùi nửa bước, nghiêng người... |
| giong | 2 đến 3 tính từ (ví dụ slow, cold, hoarse) |
| bat_dau_s, ket_thuc_s | Giây trong clip; ket_thuc − bat_dau ≥ số từ / 3 |
| phan_ung_nguoi_nghe | Người nghe phản ứng thế nào (dùng cho shot kế) |

Jenova viết bảng này, Claude duyệt và chỉnh. Jenova tự hỏi: "người xem có tin cảm xúc này khi đã biết nhân vật và bối cảnh?"

## Thư viện cảm xúc (gợi ý, không có phần cấm)
| Cảm xúc | Mặt | Thân và tay | Giọng |
|---|---|---|---|
| Lạnh, đe dọa | mắt nheo, mày hạ, môi mỏng | ít cử động, vai chùng nhẹ, tay đặt chắc | thấp, chậm, khàn |
| Hoảng loạn | mắt mở to, hàm run | lùi nửa bước, tay lên cổ hoặc ngực | the thé, gấp |
| Giận dữ bị dồn | hàm siết, mũi phập phồng | chống tay lên bàn, nghiêng người | ngắt quãng, độc địa |
| Thắng thế | môi cong nhẹ, ánh mắt không chớp | thẳng lưng, giơ vật chứng | lạnh, chậm, không vội |
| Sốc | mắt trợn, môi hé | đứng khựng, tay buông | thì thào |
Bổ sung khi có kết quả chạy; ghi nguồn clip.

## Kiểm
`kiem_dien_xuat.py`: đủ cột (D01); `nhin` có trong spec (D02); tay khớp ma trận (D03); thoại nằm trong shot và đủ thời gian đọc (D04); không lặp cảm xúc/giọng ở 3 dòng liên tiếp (D05); đoạn Shot của prompt có thoại nguyên văn và từ khóa mặt/thân/giọng của bảng (D06). **Không kiểm cảm xúc có hợp lời thoại hay không** (người xem video kiểm). Ghi nhận: không nghe được audio nên không duyệt giọng; chỉ kiểm chữ mô tả giọng.

## Ver 34: chi tiết bắt buộc cho mỗi dòng thoại
Ngoài cam_xuc, nhin, mat, than, tay, chuyen_dong, giong, phản ứng người nghe, phải có: **vi_dong** (chớp mắt, nuốt, phập phồng mũi, siết tay, liếc đi), **hanh_dong_giua_thoai** (thân làm gì giữa các từ), **bien_doi_theo_giay** (ít nhất hai mốc giây). Mỗi clip có bảng **DUONGCAMXUC** theo từng nhân vật (cường độ 1–5, phủ cả clip, biến chuyển ≥ 2 bậc). Người không nói vẫn phải phản ứng: mô tả ở phan_ung_nguoi_nghe và ở shot phản ứng. Không dùng danh sách "cấm"; chỉ ghi điều xảy ra. Script kiểm cấu trúc (D01–D09, E01–E04), không thay cho người xem video.
