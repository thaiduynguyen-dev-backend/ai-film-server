# Cấu trúc file xlsx và cách dùng `scripts/xlsx_tools.py`

Một file xlsx cho cả phim, tên `<TenPhim>_v1.xlsx`. Mỗi lần giao là **một file mới** (`_v2`, `_v3`...), giữ nguyên phần cũ và thêm phần mới. Nhãn tiếng Việt, prompt tiếng Anh. Font Arial. Trước khi dùng script đọc `/mnt/skills/public/xlsx/SKILL.md` (quy ước chung, recalc).

## Mục lục
1. Các tab và cột
2. Quy trình thao tác với file
3. Dữ liệu JSON cho từng lệnh
4. Thông tin cố định: những mục cần có
5. Đoạn bàn giao sang chat mới
6. Giao file

## 1. Các tab và cột
| Tab | Nội dung |
|---|---|
| **Ảnh tham chiếu** | Theo đoạn. Mỗi đoạn một dải tiêu đề "TẬP N — TẠO ẢNH", rồi hàng tiêu đề cột, rồi các ảnh. Tập sau cần ảnh mới thì thêm **đoạn riêng ở dưới**, không chèn vào đoạn cũ. Tạo thêm lần nữa cho cùng tập thì tiêu đề thành "BỔ SUNG k". Cột (ver 16 bỏ cột Dùng cho): STT, Loại, Tên asset, Đính kèm khi tạo, Prompt ảnh (EN), Tỉ lệ, Trạng thái (Chưa tạo / Đã duyệt / Cần tạo lại / Cần tạo mới / Không dùng; **ver 28: cả hàng tô xanh = Đã duyệt, hồng = Cần tạo lại hoặc Cần tạo mới, xám = Không dùng**), Dữ liệu ghi từ ảnh, Ghi chú duyệt / Prompt sửa |
| **Voice tham chiếu** | Tên audio, Nhân vật, Mô tả giọng (EN, dán vào ElevenLabs), Câu thoại mẫu (EN), Dùng ở tập, Trạng thái (Chưa tạo / Đã tạo), Ghi chú |
| **Thông tin cố định** | Nhóm, Mục, Nội dung (xem mục 4) |
| **Nhật ký** | Đầu tab: khối **Tình hình hiện tại** (Phiên bản file, Đã xong, Đang chờ, Việc tiếp theo, Đoạn bàn giao sang chat mới). Dưới là nhật ký: Lần, Tập, Mục, Kết quả, Lỗi, Cách sửa, Trạng thái giả thuyết |
| **Phiếu vá T2, T3, ...** | Mỗi tập sắp dựng một tab khi video tập trước lệch kịch bản. Cột: Mục, Nội dung, Nguồn, Trạng thái (Nháp / Đã chốt). Bốn khối (xem `phieu-va.md`) |
| **Đặc tả (ẩn, ver 17)** | Mỗi clip một dòng: cột A mã clip, cột B đặc tả JSON (vị trí từng người ở từng shot, `xy`, `nguon`, `start_xy`, đuôi). `sinh_prompt.py` tạo, `xlsx_tools.py add-video` ghi, `kiem_noi_clip.py` đọc để so vị trí cuối clip trước với đầu clip sau. Không sửa tay; tab giữ ẩn qua `apply-visibility`. Cột "Rủi ro còn mở" (trước là "Cảnh báo"): rủi ro Claude biết mà chưa giải quyết; file cũ còn cột "Cảnh báo" vẫn đọc được |
| **Sổ bối cảnh, Sổ đồ vật, Điểm mơ hồ (hiện, ver 18)** | Biến thể bối cảnh, đồ vật quan trọng, chỗ kịch bản mơ hồ cần duyệt; cổng duyệt của Bước 1.5. Cột và quy ước: `bo-canh.md`, `truy-vet-kich-ban.md`. Lệnh `so_bo_canh.py add|set|show|mau` (tab: `bien-the`, `do-vat`, `mo-ho`) |
| **Sổ trạng thái (ẩn, ver 20)** | Sổ sự kiện nhân quả: mỗi lần vào, rời, ngoài khung, đi chỗ khác, đổi tư thế, cầm, đặt, đưa, hỏng, mở, đóng, phản ứng, biết. Lệnh `so_bo_canh.py --tab trang-thai`, kiểm `kiem_nhan_qua.py` |
| **Sổ hành động, Sổ nhân vật cảnh, Số liệu, Hiện diện (ẩn, ver 18)** | Beat hành động (gán Clip, Shot), trang phục và đồ cấm theo cảnh, con số trong kịch bản, vào ra. Lệnh `so_bo_canh.py` (tab: `hanh-dong`, `nhan-vat`, `so-lieu`, `hien-dien`) |
| **Phiếu đối chiếu (hiện, ver 18)** | Sau khi chạy: mỗi dòng kịch bản một dòng Khớp, Lệch, Thiếu, Thừa, bằng chứng, phân loại lỗi, cách sửa (`truy-vet-kich-ban.md` mục 6). Lệnh `so_bo_canh.py add --tab doi-chieu` |
| **Sổ chuẩn** | Tập, Mục, Nội dung chuẩn theo video, Khác kịch bản gốc, Kịch bản đã biết (Chưa/Rồi). Lệnh `add-canon`, `mark-canon-known` |
| **Tab nguồn (ẩn) và tab đầu vào** | `Nguồn - Kịch bản`, `Nguồn - Hồ sơ nhân vật`, `Nguồn - Tóm tắt tập`, `Nguồn - Thông tin chung` (nguyên văn người dùng dán); `Kịch bản tách` (mã dòng, loại, người nói, kênh, nội dung, Nối tiếp); `Thuật ngữ` (gốc, tên asset EN, loại); tab hiện: `Chữ trên hình` (mã TXT-nn, nguyên văn, cột Chuẩn hóa) và `Báo cáo đầu vào` (CẦN XÁC NHẬN, mặc định, trả lời, trạng thái). Do `doc_kich_ban.py` và các lệnh `add-source`, `add-parsed`, `add-onscreen`, `set-glossary`, `add-report` ghi; không sửa tay |
| **Prompt video T1, T2, ...** | Mỗi tập một tab. Mỗi clip một hàng. Cột: Clip, Cảnh, Thời lượng (s), Số shot, Tham chiếu đính kèm (theo thứ tự), Audio đính kèm, Ảnh đầu, Shot list, Prompt (EN), Số ký tự (công thức LEN), Thoại (EN), Trạng thái đầu clip, Trạng thái cuối clip, Phản biện, Rủi ro còn mở, Mức rủi ro, Trạng thái, Kết quả tạo và lỗi, Cách sửa |

Không có tab Tiến độ riêng; tiến độ nằm ở đầu tab Nhật ký.

**Shot list** (cột trong tab video), mỗi dòng một shot: `S{n} | cỡ cảnh | góc máy | chuyển động | nền: tường nào | ghi chú`. Chọn theo `camera.md`; ghi "không gian: kín" hoặc "mở" để biết có được dùng flycam hay không.
**Tham chiếu đính kèm:** tên asset theo đúng thứ tự đính kèm: nhân vật, đạo cụ, ảnh địa điểm (Master trước), khung cuối clip trước. **Audio đính kèm:** các `<Ten>Voice`.
**Ảnh đầu:** tên ảnh khung cuối (`KhungCuoiT1C03`) hoặc "không".
**Mức rủi ro:** Thấp / Trung bình / Cao (cao khi phản biện còn vấn đề hoặc có điều đang thử).

## 2. Quy trình thao tác với file
1. Có file cũ từ người dùng: `python scripts/xlsx_tools.py show FILE` để xem trạng thái.
2. `python scripts/xlsx_tools.py new-version FILE --outdir /mnt/user-data/outputs` (in đường dẫn bản mới).
3. Chỉ chỉnh **bản mới** bằng các lệnh bên dưới. Không sửa file gốc của người dùng.
4. Sau khi thêm tab video: `python /mnt/skills/public/xlsx/scripts/recalc.py FILE.xlsx 60` rồi `python scripts/kiem_prompt.py --xlsx FILE.xlsx` (thêm `--space open` cho cảnh ngoài trời, `--lighting "..."` để so dòng Lighting).
5. Cập nhật khối "Tình hình hiện tại" bằng `set-status`.
6. Giao file bằng `present_files`.

## 3. Dữ liệu JSON cho từng lệnh
`--json` nhận đường dẫn file JSON hoặc chuỗi JSON.

**add-images** (`--episode N`): danh sách
```json
[{"loai":"Nhân vật","ten":"Dante","prompt":"Create ONE image, ...","dinh_kem":"(không)","ty_le":"16:9"}]
```
`loai`: Nhân vật / Trang phục / Đạo cụ / Giấy tờ / Địa điểm. `trang_thai` mặc định "Chưa tạo".

**recolor-images**: tô lại cả hàng theo trạng thái (chạy sau khi sửa tay). **update-image** (tự tô hàng): `--ten Dante --trang-thai "Đã duyệt" --du-lieu "dấu hiệu thực tế: ..." --ghi-chu "..."`. Với "Cần tạo lại", đặt prompt sửa vào `--ghi-chu`.

**add-voices**: `[{"ten_audio":"DanteVoice","nhan_vat":"Dante","mo_ta":"Adult male, ...","thoai_mau":"...","tap":"1"}]`. **set-voice**: `--ten DanteVoice --trang-thai "Đã tạo"`.

**set-fixed**: `[{"nhom":"Địa điểm PhongNgu","muc":"Dòng Lighting","noi_dung":"Lighting: ..."}]` (ghi đè nếu trùng nhóm và mục).

**set-status**: `{"Đã xong":"...","Đang chờ":"...","Việc tiếp theo":"...","Đoạn bàn giao sang chat mới":"..."}` (các khóa: Phiên bản file, Đã xong, Đang chờ, Việc tiếp theo, Đoạn bàn giao sang chat mới).

**add-log**: `[{"tap":"1","muc":"Clip T1C02","ket_qua":"...","loi":"...","cach_sua":"...","gia_thuyet":"Đang thử"}]`.

**add-video** (`--episode N`, thêm `--replace` chỉ khi thật sự thay tab):
```json
[{"clip":"T1C01","canh":"T1-C1","thoi_luong":15,"so_shot":5,"tham_chieu":"Dante, Elena, Luca, PhongNguMaster, ...","audio":"DanteVoice, LucaVoice","anh_dau":"không","shot_list":"S1 | wide | ...","prompt":"...","thoai":"{...}","trang_thai_dau":"...","trang_thai_cuoi":"...","phan_bien":"Vật lý: ...","canh_bao":"","muc_rui_ro":"Thấp"}]
```
**add-next-request** (`--episode M` là tập sắp yêu cầu; `--json` tùy chọn; `--replace` chỉ khi thay tab): tạo tab `Phiếu vá TM` (bốn khối). `--json` là danh sách `[{"muc_id":1,"noi_dung":"...","nguon":"...","trang_thai":"Nháp"}]` (muc_id 1 đến 6); khối chưa có dữ liệu ghi "CẦN ĐIỀN"; khối 5 và 6 điền sẵn theo skill và Đã chốt.
**set-next-request** (`--episode M --muc K --json {"noi_dung":"...","trang_thai":"Đã chốt"}`): sửa khối K (1 đến 6); không còn khối 7.
**add-canon** (`--json [{"tap":"1","muc":"T1C09 Thực tế dựng","noi_dung":"...","khac":"Có"}]`): thêm hoặc cập nhật dòng Sổ chuẩn (upsert theo tập và mục). **mark-canon-known**: đánh dấu mọi dòng "Chưa" thành "Rồi".

**set-clip**: `--episode 1 --clip T1C02 --json '{"Trạng thái":"Đã chạy","Kết quả tạo và lỗi":"..."}'` (khóa là tên cột tiếng Việt hoặc khóa JSON ở trên). Dùng khi người dùng báo kết quả chạy hoặc khi sửa prompt (đặt lại `prompt`).

## 4. Thông tin cố định: những mục cần có
Ghi bằng `set-fixed`. Nhóm và mục gợi ý:
- **Dự án:** Tên phim, Thị trường mục tiêu (mặc định: châu Âu và châu Mỹ), Thể loại và giọng điệu, Phong cách hình ảnh, Ngôn ngữ thoại, Số tập và thời lượng, Điều cấm, Mức nhạy cảm, Tỉ lệ khung (9:16).
- **Luật thế giới:** Mặc định (vật lý đời thực), Ngoại lệ 1..k (làm được gì, giới hạn, cái giá, ai có, ai biết, trông và nghe ra sao), Điều không bao giờ xảy ra.
- **Nhân vật {Ten}:** Gốc và nét mặt (màu da, màu mắt, tóc), Dấu hiệu duy nhất, Trang phục (theo bộ), Số lần xuất hiện, Trạng thái cơ thể đổi theo tập.
- **Địa điểm {Dia}:** Loại không gian, Số ảnh và tên ảnh, Hướng Master, Kích thước, **Khối mô tả dùng chung** (nguyên văn cho mọi ảnh), **Dòng Lighting** (nguyên văn), Dòng vật liệu (Materials and texture), Tên tường theo vật, Tọa độ (gốc O, các tường, vật chính), Vị trí và hướng máy đã dùng.
- **Đạo cụ {Ten}:** Kích cỡ và chất liệu, Chữ nguyên văn, Ai mang.
- **Quy ước:** tên asset, tên clip (`T1C01`), khung cuối (`KhungCuoiT1C03`), **Luật @** (cố định từ ver 16: bắt buộc trong REFERENCES, không dùng ngoài khối), **Kiểm duyệt nền tảng** (bảng bản đã bị chặn và đã qua, xem `kiem-duyet.md`), thay đổi so với kịch bản gốc.
- **Mục nên thêm từ các lần chạy thật:** **Kiểu phản ứng** (mỗi nhân vật một dòng, xem `phan-ung.md`), **Nhịp mục tiêu** (shot trung bình, cú cắt mỗi 10 giây, giới hạn từ mỗi lượt thoại, xem `nhip.md`; không có mục tiêu thời lượng tập), **Kết tập** (kiểu A hoặc B đã chọn cho clip cuối tập và lý do theo ĐIỂM NỐI, xem `ket-tap.md`), **Mô tả camera** (dự án dùng ảnh địa điểm thay hướng nhìn), **Nối clip bằng một nguồn** và khung cuối thật của từng clip đã chạy.
- Thời lượng thật của clip so với prompt (ví dụ prompt 12 s, ra 10 s): ghi vào cột "Kết quả tạo và lỗi".
Dữ liệu từ ảnh đã duyệt (bố cục thực tế, dấu hiệu duy nhất thực tế) cập nhật vào đây ngay sau khi duyệt, vì prompt video lấy từ đây.

## 5. Đoạn bàn giao sang chat mới
Đặt ở ô "Đoạn bàn giao sang chat mới" của Nhật ký. Ngắn, đủ để chat mới tiếp tục: tên phim và phiên bản file; đã xong gì; ảnh nào đã duyệt, ảnh nào chờ; tập nào đã có tab video; điều đang chờ người dùng; những giả thuyết đang thử; việc kế tiếp. Chat mới chỉ cần đọc `show` của file và đoạn này.

## 6. Giao file
Lưu vào `/mnt/user-data/outputs/<TenPhim>_vN.xlsx`, `present_files`, rồi nhắn 3 đến 5 dòng: đã thêm gì, chờ bạn làm gì, cảnh báo nếu có. Không dán lại toàn bộ file vào chat.


## Ghi chú: tab và cột mới
- Tab **Khung cuối thật** (`add-frame`): mỗi clip mỗi nhân vật một dòng (Trong/Ngoài khung, Tay trái, Tay phải, Vị trí, Tư thế). START STATE của clip nối lấy từ đây (video là chuẩn); `kiem_noi_clip.py` so với prompt.
- **Bảng trạm máy** nằm trong `Thông tin cố định` (nhóm `Trạm máy <Địa điểm>`, lệnh `set-stations`), chỉ để tính.
- Cột **Quy tắc** cuối tab Prompt video (v17 mặc định khi `add-video`).
- `apply-visibility` (ver 21): chỉ hiện **Ảnh tham chiếu, Voice tham chiếu và các tab Prompt video**, các tab khác ẩn (không xóa, vẫn kiểm được). Trong ba loại tab đó chỉ hiện cột người dùng cần xem; cột phụ ẩn: Ảnh giữ Tên asset, Đính kèm khi tạo, Prompt ảnh (EN), Trạng thái, Ghi chú duyệt / Prompt sửa; Voice giữ Tên audio, Nhân vật, Mô tả giọng, Câu thoại mẫu, Trạng thái; Prompt video giữ Clip, Thời lượng (s), Tham chiếu đính kèm, Audio đính kèm, Ảnh đầu, Prompt (EN), Trạng thái, Kết quả tạo và lỗi. `--all-cols` giữ mọi cột; `--show "Tab1,Tab2"` hiện thêm tab. `new-version` tự áp dụng.

## Ghi chú: quy ước mục trong Sổ chuẩn
- `Khung cuối <clip>`: `Trong khung: ... Ngoài khung: ... Tay: ... Vị trí: ...` (nguồn START STATE cho clip nối).
- `Hiện diện <Tên> [<clip>]`: `NGOAI: <ở đâu, qua cửa nào, cửa đóng hay mở>` hoặc `TRONG: ...`. Lệnh `add-presence`. Dòng sau thắng dòng trước.
- `Chưa xác nhận ...`: điều chưa nhìn rõ từ video; không được dùng làm điều kiện đầu cảnh.
- Bảng **Khung cuối thật** có thêm cột **Bên khung**, **Hướng mặt**, **Nền sau lưng** (`add-frame --json` với `ben_khung`, `huong_mat`, `nen`); bảng cũ được thêm cột khi ghi lần đầu. Cột **Quy tắc** mặc định `v9` (nhận `v7` đến `v9`; clip khác hoặc không cột là clip cũ).


## 7. Lệnh bổ sung của ver 18 (`so_bo_canh.py`)
- `python so_bo_canh.py mau --tab do-vat`: in dòng JSON mẫu của tab; `add FILE --tab <tab> --json rows.json [--replace]`: thêm dòng (tạo tab nếu chưa có); `set FILE --tab hanh-dong --id B012 --json '{"clip":"T1C01","shot":"2"}'`: sửa một dòng theo cột đầu (`--id "T1-1|Nora"` cho tab hai cột khóa); `show FILE`: số dòng từng tab.
- Kiểm: `kiem_bo_canh.py --xlsx F [--tab ...] [--clip ...]`; `kiem_truy_vet.py --xlsx F [--tap N --complete] [--audit]`; cổng trước prompt: `kiem_truy_vet.py --xlsx F --pre --scene T1-1,T1-2`.
- Đặc tả clip có thêm `bien_the` (mã trong Sổ bối cảnh); xem trước khối khóa: `layout_lock.py --xlsx F --variant MA`.


> **Ver 34:** tài liệu này gốc ver 30/31. Với ver 34 áp dụng thêm: spec một nguồn (`v33-spec.md`), gói ngữ cảnh và hỏi Jenova (`v34-ngu-canh.md`, `v34-jenova.md`), xlsx ver 23 (tab Ngữ cảnh, Spec T{N}, Ghép phim, Lỗi Jenova; xem mục dưới trong `xlsx-cau-truc.md`). Khi mâu thuẫn, ver 34 thắng.

## Ver 34: tab và lệnh xlsx mới (xlsx ver 23)
| Tab | Lệnh | Nội dung |
|---|---|---|
| Context | `add-context --md GOI.md` | 14 bảng gói ngữ cảnh (series, bible, tóm tắt tập, bí mật, trạng thái cuối tập, mâu thuẫn, lỗi Jenova) |
| Spec T{N} | `add-spec --episode N --spec spec.md` | SHOT, MATRAN, DIENXUAT, KICHTINH, DIPCHUYEN, DUONGCAMXUC, AMTHANH, TRANGPHUC, BIMAT, NOITAP, NHANVAT_DAOCU, VATMOC, PHONG_ANH, NV_BIBLE, BIMAT_SERIES |
| Assembly | `add-ghep --json` | thứ tự clip, file video, cắt đầu/đuôi, điểm nối |
| Jenova errors, Handoff, Secrets ... | `add-tab --name TÊN --json` | bảng tự do |
| Ảnh tham chiếu | `recolor-images`, `update-image` | xanh Đã duyệt, hồng Cần tạo lại, xám Không dùng |
Mọi file xlsx giao người dùng phải qua `kiem_tong_the.py` (spec) và `recalc.py` (công thức) trước khi gửi.

**Ngôn ngữ xlsx ver 34:** file mới (v23 trở đi) viết hoàn toàn tiếng Anh: tên tab, tiêu đề cột, nội dung ô. File cũ (tab tiếng Việt) giữ nguyên cho tới khi dựng v23; khi dựng v23 đổi tên tab/cột sang tiếng Anh và ghi bảng ánh xạ cũ→mới trong tab Log.
