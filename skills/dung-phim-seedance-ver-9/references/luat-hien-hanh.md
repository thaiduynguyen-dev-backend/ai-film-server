# Luật hiện hành của skill dựng phim

Danh sách luật cứng đang áp dụng, mỗi luật kèm mã kiểm. Chi tiết: `khung-hinh.md`, `camera.md` mục 9, `khung-prompt-video.md` mục 5, `dien-xuat.md`, `giao-thuc-2-skill.md`.

  1. Mọi người và vật trong khung phải có nguồn (khung cuối thật clip trước, hành động đưa vào, hoặc ảnh địa điểm); nhân vật đã rời phòng muốn xuất hiện lại phải có cảnh vào (`kiem_noi_clip.py`, `nhap_kich_ban.py`).
  2. `In frame:` chỉ tả cái xuất hiện; từ trung cảnh trở ra mỗi người có `screen-left|center|right`, LEFT hand, RIGHT hand; cận mặt không cần tay, tay đã vào khung phải nêu bên (`kiem_khung.py` K02, K03).
  3. Không `NOT in this shot`; điều cấm gom xuống NEGATIVES bằng từ chung (K01, K07).
  4. Hướng máy và vị trí máy theo la bàn **không bao giờ vào prompt** (K09); prompt chỉ có cỡ cảnh, tên ảnh địa điểm và bên của khung. Hướng máy nằm trong bảng trạm (`Thông tin cố định`, `set-stations`) chỉ để tính.
  5. Dùng ảnh địa điểm nào thì đính kèm ảnh đó, không thừa không thiếu (K08).
  6. Không thời gian chết: shot dài hơn 3,0 giây phải có sự kiện kèm mốc giây (K05, K06); khoảnh khắc giữ lâu thì xen shot đổi góc.
  7. Xoay trạm máy bắt buộc (`kiem_goc_may.py`, G01): bộ ba (người, cỡ, trạm) không lặp trong 3 clip liền, kể cả sang tập LIEN_MACH; góc theo quyền lực là mặc định. Đuôi tham chiếu được miễn.
  8. Clip cũ (cột "Quy tắc" khác v7 hoặc không có cột) chỉ làm nền cho cửa sổ, không bị báo lỗi.
  9. Sổ chuẩn ghi thêm bảng "Khung cuối thật" (`add-frame`), mục Hiện diện (`add-presence`), mục "Chưa xác nhận ..." (`references/xem-video.md` mục 3).
  10. **Shot 1 của clip nối bằng ảnh đầu khác khung cuối clip trước ở cả trạm lẫn cỡ cảnh** (`kiem_noi_clip.py` ERROR). Clip có clip sau **kết bằng đuôi tham chiếu 1 giây** (wide, cùng trạm với ảnh đầu, không sự kiện truyện, không thoại, bị cắt ở hậu kỳ; K15).
  11. Shot wide hoặc trung cảnh dài hơn 2,0 giây: mỗi người trong khung có hành động toàn thân có mốc giây (K11), xem `references/dien-xuat.md`; chuyển động máy đa dạng là gợi ý (K12).
  12. Trạng thái cuối clip (ai trong khung, tay trái, tay phải, vị trí) ghi ở tab **Khung cuối thật**, nguồn duy nhất.
  13. **Tối đa 5 shot mỗi clip, đuôi tính vào** (K16).
  14. **Sổ sự kiện:** mỗi sự kiện đổi trạng thái chỉ diễn một lần trong clip; shot sau kế thừa trạng thái (`events` trong đặc tả, `sinh_prompt.py`): K13 (ERROR) khi diễn lại, K14 (WARN) khi tư thế hoặc vị trí đổi không có sự kiện.
