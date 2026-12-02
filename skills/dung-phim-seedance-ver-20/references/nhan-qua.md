# Nhân quả: không có gì tự xuất hiện, tự đổi chỗ, tự biến mất (ver 20)

**Độ tin cậy:** `[GIẢ THUYẾT]`. Công cụ chỉ kiểm sổ và đặc tả, không xem video. Video thật chỉ kiểm bằng Phiếu đối chiếu (cột Nhân quả).

## 1. Ý tưởng
Mọi thay đổi nhìn thấy được trong phim là một **sự kiện** có tác nhân, nguyên nhân và nguồn. Sổ trạng thái liệt kê sự kiện; `kiem_nhan_qua.py` theo dõi từng người xuyên các shot, đuôi và clip trong cùng cảnh với ba trạng thái: **ngoài cảnh** (OUT), **trong cảnh, ngoài khung** (OFF), **trong khung** (IN). Người chỉ đi từ trạng thái này sang trạng thái khác qua một sự kiện.

| Chuyển | Sự kiện bắt buộc |
|---|---|
| OUT sang IN | VAO (lối nào, do đâu) |
| IN sang OUT | ROI (rời cảnh, cách rời) |
| vắng trong shot **toàn cảnh** (kind có wide, establishing, master) khi còn trong phòng | thêm người vào In frame, hoặc khai NGOAI_KHUNG (ngoài góc máy này, còn hiệu lực đến lần xuất hiện sau), hoặc ROI. Shot trung và cận chỉ quay một phần cảnh nên không cần khai. Đuôi là toàn cảnh, thừa kế mọi người đang trong cảnh |
| đổi chỗ hơn 0,5 m | DI_CHUYEN (đi hay chạy), tốc độ ≤ 1,8 m/s đi bộ, ≤ 4,5 m/s nếu Cách thức có run, rush, sprint, dash, hurry |
| đổi tư thế (đứng, ngồi, quỳ, cúi, ngồi xổm, nằm) | DOI_TU_THE |
| vật đổi tay hoặc xuất hiện trong tay | CAM, DAT, DUA hoặc HONG của vật đó |
| cửa, đèn, vật đổi trạng thái (Sổ đồ vật, `trang_thai` start khác end) | DOI_TRANG_THAI hoặc HONG |
| phản ứng, biết điều gì | PHAN_UNG hoặc BIET, nguyên nhân là mã sự kiện S### hoặc mã dòng kịch bản (điều đã thấy, đã nghe) |

## 2. Sổ trạng thái (tab `Sổ trạng thái`, ẩn)
Cột: Mã (S001), Cảnh, Clip, Shot (số hoặc tail), Giây (trong clip), Thực thể (tên người hoặc ID Sổ đồ vật), Sự kiện, Tác nhân, Nguyên nhân, Cách thức (EN), Từ khóa EN (nhóm cách nhau +, trong nhóm cách nhau |), Nguồn.
- Nguồn là mã dòng kịch bản hoặc `de-xuat-toi-thieu`. De-xuat thì cột Phản biện của clip phải nêu **mã sự kiện** và lý do (và hỏi người dùng nếu ảnh hưởng cốt truyện).
- Từ khóa EN phải có trong đoạn **Shot n** hoặc khối **TIMELINE** của shot đó trong prompt (sự kiện có trong sổ thì phải diễn ra trong prompt). Dùng thân động từ viết thường như `steps in`, `slides the notice out`.
- Sự kiện VAO, ROI đặt ở shot người đó vào hoặc rời, hoặc shot ngay sau; ranh giới clip và đuôi cũng tính.
- Lệnh: `python scripts/so_bo_canh.py add FILE --tab trang-thai --json rows.json`; mẫu: `so_bo_canh.py mau --tab trang-thai`.

## 3. Mã kiểm (`kiem_nhan_qua.py`, chỉ ERROR hoặc ĐẠT)
C01 biến mất; C02 xuất hiện; C03 đổi chỗ và tốc độ; C04 vật đổi tay; C05 tư thế và trạng thái; C06 cấu trúc sổ (thiếu tác nhân, nguyên nhân, nguồn, de-xuat không nêu ở Phản biện, thực thể lạ); C07 ranh giới clip và đuôi; C08 Hiện diện khớp sự kiện VAO, ROI; C09 người nói phải ở trong cảnh, có người nghe; C10 thứ tự nhân quả và PHAN_UNG, BIET có nguyên nhân; C11 mỗi tiếng động có hành động nguồn trong ±1 s; C12 hành động thừa (sự kiện moves trong Đặc tả không có trong sổ; sổ không có từ khóa hoặc từ khóa không có trong prompt). `--audit`: Phiếu đối chiếu dòng Lệch, Thiếu, Thừa phải có cột Nhân quả.

## 4. Chưa kiểm tự động
- Trục 180 độ và eyeline giữa các shot.
- Đường nhìn xuyên vật che, đường đi xuyên vật cản (chỉ có vùng cấm đứng của Sổ bối cảnh).
- Nội dung đúng ý kịch bản của nguyên nhân (công cụ chỉ kiểm có khai, có thứ tự, có từ khóa).
- Biểu cảm đổi có nguyên nhân (chỉ kiểm cấu trúc qua PHAN_UNG, BIET).
- Video thật tuân thủ hay không: Phiếu đối chiếu (cột Nhân quả: Vào, Rời, Đổi chỗ, Tư thế, Vật, Trạng thái, Phản ứng, Tiếng, Thừa, Không liên quan).

## 5. Khi nào sửa gì
Lỗi C0x là lỗi của sổ hoặc đặc tả: thêm sự kiện còn thiếu, hoặc sửa đặc tả cho khớp kịch bản. Không bỏ sự kiện khỏi sổ chỉ để qua kiểm. Chỗ kịch bản không nói người rời hay vào vì sao: `de-xuat-toi-thieu`, nêu ở Phản biện, hỏi người dùng nếu ảnh hưởng cốt truyện.
