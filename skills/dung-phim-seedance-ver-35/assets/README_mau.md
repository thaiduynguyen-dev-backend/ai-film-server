# Mẫu đã chạy thật (ValoisHeir tập 4)
- `mau_vang_t4c01.txt` đến `mau_vang_t4c04.txt`: prompt video đã duyệt. T4C01 đã duyệt với camera tĩnh ở vài shot: kiểm bằng `--cho-phep-tinh`. T4C02 đến T4C04 có chuyển động camera mỗi shot (chuẩn ver 33). T4C04 shot 1 theo góc sau vai Chloe (đã duyệt).
- `mau_vang_t4c04_clip_le_4s.txt`: mẫu clip lẻ 4 s để làm lại một shot (Dreamina tối thiểu 4 s); cắt đoạn thừa khi ghép.
- `storyboard_t4c0N_da_duyet.txt`: prompt storyboard bản đã duyệt (viết tay). Từ ver 33, prompt storyboard do `sinh_storyboard_v33.py` sinh từ spec là bản chính.
- `spec_mau_tap4.md`: spec mẫu (clip 4) để thử bộ kiểm: `python tests/chay_thu_ver33.py`.
- Bản gốc ver 31: `mau_vang_clip1.txt`, `mau_vang_clip1_goc.txt` (giữ để đối chiếu).

## Ver 34
- `goi_ngu_canh_valoisheir_den_tap4.md`: gói ngữ cảnh thật (đến hết tập 4) để hỏi Jenova tập 5; dùng `sinh_prompt_jenova.py`.
- `prompt_jenova_mau.md`: mẫu prompt hỏi Jenova (có chỗ điền).
- `spec_mau_tap4.md`: đã nâng lên ver 34 (đủ bảng và cột mới).

## Ver 35
- `mau_bo_cuc_anh_nhan_vat_v35.png`: ảnh mẫu bố cục nhân vật do người dùng chốt. `mau_nv_moi.md`: bảng NV_MOI mẫu (chỉ để thử, không phải bible).
