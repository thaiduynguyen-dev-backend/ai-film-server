# Kịch tính, nhịp, âm thanh, ghép phim (ver 33)

## Ý đồ clip (bảng KICHTINH, mỗi clip một dòng)
muc_tieu (nhân vật muốn gì) · tro_ngai (cái cản) · buoc_ngoat (khoảnh khắc đổi hướng) · bi_lo (người xem biết thêm gì) · canh_cuoi (nhịp cuối, đọng lại) · am_thanh_moc (tiếng động gắn vào sự kiện). Thiếu cột nào kiem_kich_tinh.py báo lỗi.

## Chức năng kịch tính → shot
| Chức năng | Cỡ cảnh | Máy |
|---|---|---|
| Thiết lập, ai đứng đâu | wide hoặc medium rộng | pull-out chậm hoặc push-in nhẹ |
| Đối đầu hai người | qua vai, luân phiên | slow push-in ending on mặt người nói |
| Bị dồn, lộ yếu | close-up | push-in chậm, kết ở mắt hoặc môi |
| Vật chứng, tin quan trọng | insert tay + vật | push-in ending on vật |
| Hoảng loạn, sốc | medium close | handheld nhẹ |
| Quyền lực đảo chiều | thấp hơn mắt người thắng, hoặc cao hơn người thua | push-in |
| Kết clip, treo | close-up khuôn mặt hoặc vật | push-in rồi tĩnh cuối ≤ 1.5 s |

## Nhịp và móc
- Sự kiện đầu tiên ≤ 1.5 s (`su_kien_dau_s`).
- Khoảng lặng cuối ≤ 1.5 s.
- Không dùng cùng một cỡ cảnh ba shot liên tiếp.
- Trung bình 2 đến 5.5 s mỗi shot; thoại cắt vào ngay.
- Mỗi clip có một câu hoặc khoảnh khắc người xem muốn xem tiếp.

## Âm thanh có mốc
Giữ "(No music)". Mỗi sự kiện chính có một tiếng động thật trong cảnh (ghế kéo, nắp ví, giấy, chuông), ghi trong `am_thanh_moc` và đặt trong prompt dạng `<chair scrape>`. Không đệm nhạc, không SFX không có nguồn.

## Quản lý thông tin người xem
Mỗi clip trả lời: người xem biết gì mà nhân vật chưa biết (hoặc ngược lại)? Không để lộ bí mật sớm hơn bản kịch bản; không giấu thứ người xem cần để hiểu hành động.

## Tab xlsx "Ghép phim"
Thứ tự clip, file video, cắt đầu/đuôi (giây), điểm nối, ghi chú. Dùng `xlsx_tools.py add-ghep`. Clip lẻ thay một shot: ghi đoạn cắt.

## Vòng phản hồi
Mỗi lỗi mới gặp khi chạy video (người dùng báo) → ghi nguyên nhân → thêm một quy tắc hoặc một dòng kiểm (script hoặc danh mục) → ghi `references/LICH-SU.md` và `nhat-ky-thu-nghiem.md`. Không sửa riêng prompt đó rồi bỏ qua.

## Cổng 10 dòng trước khi chạy (`kiem_v33.py`)
1 spec đủ bảng · 2 hình học (H01 đến H06) · 3 ma trận (T01 đến T05) · 4 diễn xuất (D01 đến D06) · 5 kịch tính · 6 storyboard (S01+) · 7 prompt mẫu vàng (M01 đến M19) · 8 tổng giây và ký tự ≤ 4000 · 9 prompt phòng (P01 đến P05) · 10 xlsx đồng bộ.
Cổng ĐẠT chưa có nghĩa video đúng: người xem video vẫn duyệt (`v33-xem-video.md`).

## Ver 34
- **DUONGCAMXUC**, **AMTHANH** (mỗi shot), **BIMAT/BIMAT_SERIES** (không lộ sớm; người xem biết thêm gì sau mỗi clip) là bảng bắt buộc, kiểm E01–E04, A01–A03, S01–S03.
- **Cổng trước khi chạy:** `kiem_v33.py` (dòng 1 đến 10 như ver 33, thêm dòng 11 = bộ kiểm chi tiết ver 34). Bảng tổng cả tập: `kiem_tong_the.py`.
