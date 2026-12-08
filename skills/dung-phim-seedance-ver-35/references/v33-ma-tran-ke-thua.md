# Ma trận kế thừa và bảng nhân quả (ver 33)

Bảng `MATRAN` trong spec (xem `v33-spec.md`) là nguồn duy nhất cho vị trí và trạng thái người, đạo cụ qua các shot. Nó thay Sổ trạng thái theo clip bằng trạng thái theo **shot**.

## Luật
- Mỗi dòng là trạng thái **cuối shot**; ô để trống nghĩa là giữ nguyên.
- Ô đổi (vị trí, hướng, hướng nhìn, tay, trạng thái vật, tư thế) phải có `nguyen_nhan` nhìn thấy được trong shot đó (ai làm gì, lúc mấy giây). Không có nguyên nhân: không đổi.
- Vật ở trong tay người thì đi theo người; vật đặt xuống thì ghi vị trí mới và nguyên nhân.
- Một tay một vật; hai tay cùng một vật hợp lệ.
- Vật không nhìn thấy trong khung của shot thì vẫn ở trong ma trận nhưng không vẽ, không nhắc trong prompt shot đó.
- Shot đầu clip lấy trạng thái cuối clip trước: đặt một dòng SHOT nền (`nen = 1`) cùng bảng MATRAN của shot cuối clip trước.

## Bảng nhân quả 11 mục (chạy cho từng ô storyboard và từng shot trước khi duyệt)
1. Vị trí mỗi người (theo vật mốc, mét).  2. Hướng thân.  3. Hướng nhìn và đích.  4. Tay trái cầm gì.  5. Tay phải cầm gì.  6. Tư thế (đứng, ngồi, cúi).  7. Vị trí và trạng thái từng đạo cụ trong khung.  8. Hậu cảnh sau mỗi người (theo phía máy).  9. Thay đổi so với shot trước.  10. Nguyên nhân nhìn thấy được của thay đổi đó.  11. Người xem thật sự thấy gì từ camera này (cái nào ra ngoài khung).

## Kiểm tự động
`kiem_ma_tran.py` (T01 đổi không nguyên nhân; T02 cầm vật cách xa hoặc độ cao vô lý; T04 một vật hai người cầm; T05 thực thể lạ) và `kiem_hinh_hoc.py` (người, vật mốc trong hoặc ngoài khung). Việc còn lại (ảnh vẽ đúng ma trận hay không) do người duyệt, theo bảng kiểm `sinh_storyboard_v33.py` in ra.

## Ver 34
- **DIPCHUYEN**: mọi di chuyển người trong shot (từ đâu đến đâu, giây nào, kiểu, đường đi, lý do). Điểm đi và điểm đến phải khớp MATRAN shot trước và shot này (M03), không xuyên vật (M04), tốc độ hợp lý (M02), nằm trong khoảng giây của shot (M01); đổi vị trí > 0.3 m mà không có dòng DIPCHUYEN là lỗi (M05).
- **NOITAP**: nối tập; clip đầu của tập mới bắt đầu đúng trạng thái cuối tập trước (N01–N03). Nếu cắt sang chỗ khác phải ghi `ly_do_cat`.
- **TRANGPHUC** theo clip khớp NV_BIBLE (B01); đạo cụ cùng loại phải có `phan_biet_en` (B02); đồ tháo được không nằm trong `net_ve_en` của nhân vật (B03).
