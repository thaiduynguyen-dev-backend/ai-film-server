# Đổi gì từ ver 18 (và 19, chỉ đổi tên) sang ver 20

- **Mật độ thoại tối thiểu hạ từ 2,5 xuống 2,0 từ/giây** (người dùng yêu cầu: nhịp "hơi nhanh quá"). Đổi ở `assets/nguong.json`, mặc định trong `doc_kich_ban.py` và `kiem_nhip.py`, `references/nhip.md`.
- Ver 19 chỉ là đổi tên của ver 18 (để khỏi lẫn file), không đổi nội dung.
- **[GIẢ THUYẾT]** 2,0 là mức người dùng thấy hợp lý sau khi xem ước lượng, chưa đo trên video thật; số liệu hai phim mẫu (2,5 đến 2,6) cao hơn. Kiểm khi có video T1.
- Clip hành động ít lời vẫn có thể miễn qua `mien_mat_do_clip`, kèm lý do ở cột Phản biện.
- **Bộ kiểm nhân quả mới (người dùng yêu cầu):** tab ẩn **Sổ trạng thái**, script `kiem_nhan_qua.py` (C01 đến C12), `references/nhan-qua.md`, test `tests/chay_thu_nhan_qua.py`; Phiếu đối chiếu thêm cột Nhân quả. `[GIẢ THUYẾT]` đến khi có video đối chiếu.
- `sinh_prompt.py` **không** tự sinh câu nhân quả: người viết spec tự viết câu sự kiện, và `kiem_nhan_qua.py` buộc từ khóa của sổ phải có trong đoạn Shot.
- Chưa kiểm: trục 180 độ, eyeline, đường nhìn và đường đi xuyên vật che, ý nghĩa đúng của nguyên nhân (xem `nhan-qua.md` mục 4).
