# Nhân quả: không có gì tự xuất hiện, tự đổi chỗ, tự biến mất (ver 23)

**Độ tin cậy:** `[GIẢ THUYẾT]`. Công cụ chỉ kiểm sổ và đặc tả, không xem video. Mọi ngưỡng ở `assets/nguong.json` (khối `nhan_qua`) và chưa hiệu chuẩn ngoài hai clip T1C01, T1C02. Video thật chỉ kiểm bằng Phiếu đối chiếu (cột Nhân quả).

## 1. Ý tưởng
Mọi thay đổi nhìn thấy được trong phim là một **sự kiện** có tác nhân, nguyên nhân và nguồn. Sổ trạng thái liệt kê sự kiện; `kiem_nhan_qua.py` theo dõi từng người xuyên các shot, đuôi và clip trong cùng cảnh với ba trạng thái: **ngoài cảnh** (OUT), **trong cảnh, ngoài khung** (OFF), **trong khung** (IN). Người chỉ đi từ trạng thái này sang trạng thái khác qua một sự kiện.

| Chuyển | Sự kiện bắt buộc |
|---|---|
| OUT sang IN | VAO (lối nào, do đâu) |
| IN sang OUT | ROI (rời cảnh, cách rời) |
| vắng trong shot **toàn cảnh** (kind có wide, establishing, master) khi còn trong phòng | thêm người vào In frame, hoặc khai NGOAI_KHUNG (còn hiệu lực đến lần xuất hiện sau), hoặc ROI. Shot trung và cận chỉ quay một phần cảnh nên không cần khai. Đuôi là toàn cảnh, thừa kế mọi người đang trong cảnh |
| đổi chỗ hơn 0,5 m | DI_CHUYEN (đi hay chạy); tốc độ ≤ 1,8 m/s đi bộ, ≤ 4,5 m/s nếu Cách thức có run, rush, sprint, dash, hurry |
| đổi tư thế (đứng, ngồi, quỳ, cúi, ngồi xổm, nằm) | DOI_TU_THE |
| vật đổi tay hoặc xuất hiện trong tay | CAM, DAT, DUA hoặc HONG của vật đó |
| cửa, đèn, vật đổi trạng thái (Sổ đồ vật, `trang_thai` start khác end) | DOI_TRANG_THAI hoặc HONG |
| phản ứng, biết điều gì | PHAN_UNG hoặc BIET; nguyên nhân là mã sự kiện S### hoặc mã dòng kịch bản (điều đã thấy, đã nghe), cùng cảnh |

## 2. Sổ trạng thái (tab `Sổ trạng thái`, ẩn)
Cột: Mã (S001), Cảnh, Clip, Shot (số hoặc tail), Giây (trong clip), Thực thể (tên người hoặc ID Sổ đồ vật), Sự kiện, Tác nhân, Nguyên nhân, Cách thức (EN), Từ khóa EN (nhóm cách nhau +, trong nhóm cách nhau |), Nguồn.
- Nguồn là mã dòng kịch bản hoặc `de-xuat-toi-thieu`. De-xuat thì cột Phản biện của clip phải nêu **mã sự kiện** và lý do (và hỏi người dùng nếu ảnh hưởng cốt truyện).
- Từ khóa EN phải có trong đoạn **Shot n** hoặc khối **TIMELINE** của shot đó. Nếu từ khóa nằm trong câu có mốc "At X s" thì mốc đó phải gần cột Giây (ngưỡng `tu_khoa_lech_s`). Dùng thân động từ viết thường như `steps in`, `slides the notice out`.
- VAO, ROI đặt ở shot người đó vào hoặc rời, hoặc shot ngay sau; ranh giới clip và đuôi cũng tính.
- **Lập nhanh (ver 23):** `python scripts/so_bo_canh.py draft-trang-thai FILE --out nhap.json` nháp một dòng cho mỗi sự kiện `moves` của tab Đặc tả (đoán Sự kiện theo từ khóa, Giây theo mốc "At X s"). Nguyên nhân và Nguồn ghi `CAN_BO_SUNG`: phải điền (C06 bắt nếu còn sót) rồi mới `add`. Nháp không phủ ROI, NGOAI_KHUNG, PHAN_UNG, BIET và tiếng động.
- Lệnh: `python scripts/so_bo_canh.py add FILE --tab trang-thai --json rows.json`; mẫu: `so_bo_canh.py mau --tab trang-thai`.

## 3. Mã kiểm (`kiem_nhan_qua.py`, chỉ ERROR hoặc ĐẠT)
- **C01** biến mất; **C02** xuất hiện; **C03** đổi chỗ và tốc độ; **C04** vật đổi tay (giữ chủ vật xuyên clip và xuyên cảnh); **C05** tư thế và trạng thái vật; **C06** cấu trúc sổ (thiếu tác nhân, nguyên nhân, nguồn, còn `CAN_BO_SUNG`, de-xuat không nêu ở Phản biện, thực thể lạ); **C07** ranh giới clip và đuôi; **C08** Hiện diện khớp VAO, ROI; **C09** người nói phải ở trong cảnh và có người nghe; **C10** thứ tự nhân quả, PHAN_UNG và BIET có nguyên nhân; **C11** mỗi tiếng động có hành động nguồn trong ±`tieng_dong_lech_s`; **C12** hành động thừa, từ khóa không có trong prompt hoặc lệch mốc giây.
- **C13** In frame là trạng thái ĐẦU shot: người có VAO ở shot k không được đứng sẵn trong In frame shot k (bỏ họ khỏi In frame hoặc pose "outside the frame, enters at X s", đặt họ vào shot k+1). Tương tự CAM (tay chưa cầm ở đầu shot), DAT (tay đã cầm ở đầu shot), DOI_TU_THE (In frame shot sau phải là tư thế mới).
- **C14** rời cảnh A cần ROI, vào cảnh B cần VAO. **C15** VAO, ROI qua cửa: shot không phải cận hoặc chèn, đoạn Shot nhắc cửa hoặc lối đi; cửa đóng ở đầu clip cần DOI_TRANG_THAI mở trước.
- **C16** luật đếm người theo từng shot (kể cả đuôi) do `sinh_prompt.py` sinh từ In frame; đừng thêm người vào `refs` chỉ để qua kiểm nối clip.
- **C17** tầm với: CAM, HONG ≤ 1,3 m so với hộp vật; DUA ≤ 2,5 m (bỏ qua khi vật đã dời). **C18** vật `duy_nhat` chỉ một người giữ mỗi shot (trừ shot có DUA). **C19** vật lần đầu nằm trong tay phải có CAM, DUA, DAT hoặc `vi_tri_cam`. **C20** PHAN_UNG cách nguyên nhân cùng clip ≤ 2,0 s. **C21** `eyes` không nhìn người đang ngoài cảnh. **C22** người nói ngoài khung phải từng có vị trí.
- **C23 (ver 23) trục 180 độ:** hai người cùng trong khung ở hai shot liền nhau, không ai đổi chỗ quá 0,5 m, mà thứ tự trái phải bị đảo (máy nhảy qua đường nối hai người). Cần bảng trạm máy; thiếu trạm thì bỏ qua cặp.
- **C24 (ver 23) đường đi xuyên vật cản:** đoạn thẳng giữa hai vị trí của người cắt hộp vật `CO_DINH` trong Sổ đồ vật, mà Cách thức của DI_CHUYEN không có từ đi vòng (around, past, round, skirts, along, beside, over, circles).
- **C25 (ver 23) nguyên nhân cùng cảnh:** PHAN_UNG và BIET không được lấy nguyên nhân là sự kiện S### hoặc dòng kịch bản của cảnh khác.
- `--audit` (sau khi chạy video): Phiếu đối chiếu dòng Lệch, Thiếu, Thừa phải có cột Nhân quả.

## 4. Ngoại lệ có lý do (ver 23)
Luật chỉ có ERROR hoặc ĐẠT, nên ca hợp lý mà luật không hiểu (kịch bản cho phản ứng chậm, đường đi có cửa lọt hộp...) dễ bị đẩy sang chỗ sửa sổ cho qua kiểm. Thay vào đó khai **ngoại lệ**: `--waive MÃ:CHUỖI_VỊ_TRÍ:LÝ_DO` hoặc tab `Ngoại lệ` (`so_bo_canh.py add --tab ngoai-le`). Lý do bắt buộc. Lỗi được bỏ qua in thành `[NGOẠI LỆ]` và phải ghi vào cột Rủi ro còn mở của clip. Không dùng ngoại lệ để bỏ sự kiện khỏi sổ.

## 5. Chưa kiểm tự động
- Eyeline chi tiết giữa các shot (C23 chỉ bắt đảo trái phải); đường nhìn xuyên vật che.
- Nội dung đúng ý kịch bản của nguyên nhân (công cụ chỉ kiểm có khai, có thứ tự, cùng cảnh, có từ khóa).
- Biểu cảm đổi có nguyên nhân (chỉ kiểm cấu trúc qua PHAN_UNG, BIET).
- Gương và kính phản chiếu: không có luật (giao Dreamina tự xử lý).
- Video thật tuân thủ hay không: Phiếu đối chiếu (cột Nhân quả: Vào, Rời, Đổi chỗ, Tư thế, Vật, Trạng thái, Phản ứng, Tiếng, Thừa, Không liên quan). Dùng `trich_khung.py` lấy khung từng shot, đối chiếu số người.
**Giới hạn:** bộ kiểm là linter cho prompt và sổ, không bảo đảm video.

## 6. Khi nào sửa gì
Lỗi C0x là lỗi của sổ hoặc đặc tả: thêm sự kiện còn thiếu, hoặc sửa đặc tả cho khớp kịch bản. Không bỏ sự kiện khỏi sổ chỉ để qua kiểm. Chỗ kịch bản không nói người rời hay vào vì sao: `de-xuat-toi-thieu`, nêu ở Phản biện, hỏi người dùng nếu ảnh hưởng cốt truyện. Ca hợp lý mà luật không hiểu: ngoại lệ có lý do (mục 4).

## Ver 31: C26 đến C29 (kiểm ngoài prompt, bằng mắt/ghi chép)
- **C26** Trạng thái cuối clip khớp Sổ trạng thái.
- **C27** Vật cầm tay (kiểu cầm, tay nào) giữ nguyên giữa clip.
- **C28** Khung cuối từng shot so với Sổ theo vật mốc (trước/sau, đầu bàn, hướng mặt).
- **C29** Đường đi vòng vật cản (không xuyên bàn, ghế).


> **Ver 34:** tài liệu này gốc ver 30/31. Với ver 34 áp dụng thêm: spec một nguồn (`v33-spec.md`), gói ngữ cảnh và hỏi Jenova (`v34-ngu-canh.md`, `v34-jenova.md`), xlsx ver 23 (tab Ngữ cảnh, Spec T{N}, Ghép phim, Lỗi Jenova; xem mục dưới trong `xlsx-cau-truc.md`). Khi mâu thuẫn, ver 34 thắng.
