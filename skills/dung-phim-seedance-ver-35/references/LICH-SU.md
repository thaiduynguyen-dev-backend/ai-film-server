# Lịch sử đổi từng ver

## Ver 32 (từ ver 31)
Nguyên nhân: prompt bàn giao tập kế ở ver 31 thiếu phần khai báo cửa và lối thông (ver 30 có trong prompt kịch bản tổng), tập 3 chỉ ghi một cửa Nam, không có lối vào của Julian.
- `v34-jenova.md`: thêm mục h đến j (bảng cửa và lối thông, chuyến vào ra, cảnh nhìn qua cửa, ánh sáng giữa các nơi) vào định dạng đầu ra bắt buộc, và mục kiểm khi nhận bảng shot về.
- `SKILL.md`: bước 5 nhắc kiểm khai báo cửa trước khi làm ảnh.
- Không đổi script và test.

## Ver 31 (từ ver 30)
Nguyên nhân: thử clip 1 đến 7 ValoisHeir tập 2; prompt gốc của clip 1 (mẫu vàng) cho kết quả tốt nhất, các prompt dài hơn (End state, ảnh vị trí, đuôi) cho kết quả kém.
- Dùng **mẫu vàng** sáu khối, ký hiệu và cấu trúc y nguyên; prompt khoảng 3.000 đến 3.500 ký tự (`v31-mau-vang.md`).
- **Bỏ đuôi 1 s** và mọi quy tắc đuôi, khung cuối, add-frame, `End state`, khung prompt đầy đủ cũ, `lean.summary <= 260`.
- **Storyboard outline** thay KhungViTri và KhungTrangThai ([GIẢ THUYẾT], `v31-storyboard.md`); trạng thái mang sang bằng một câu chữ.
- **Bối cảnh 3 ảnh** (kín: Master, Sau, Trên; mở: Trên) (`v31-bo-canh-3-anh.md`).
- **Follow shot** vào `camera.md`.
- **Body language và biểu cảm** bắt buộc (`v31-bodylanguage.md`).
- **Flow năm bước và prompt cho Jenova** (`v34-jenova.md`); Jenova chọn thời lượng, góc máy, cỡ cảnh.
- Script mới: `sinh_prompt_v31.py`, `kiem_mau_vang.py`, `sinh_storyboard.py`; script đuôi cũ để nguyên, đánh dấu LEGACY.
- Chưa kiểm chứng: storyboard, tường bên không có ảnh, Sổ trạng thái là nguồn duy nhất.


---
## CHANGELOG-16-17.md
# Từ ver 16 sang ver 17

Nguyên nhân: clip T1C01 của bản v11 sinh ra sai chỗ đứng ở shot 6; ver 16 báo 0 lỗi cho cả 6 clip T1. Nhịp T1 cũng chậm so với phim mẫu.

## Điều đã chốt
1. Làm bản mới ver 17 từ ver 16 (không sửa ver 15, 16).
2. Bỏ xoay trạm G01 (xóa `kiem_goc_may.py`).
3. Tab ẩn **Đặc tả** bắt buộc: `sinh_prompt.py` ghi đặc tả mỗi clip, `kiem_noi_clip.py` so vị trí theo đó.
4. Bỏ mã cũ (chế độ legacy theo cột Quy tắc); cột "Cảnh báo" đổi thành **"Rủi ro còn mở"** (file cũ vẫn đọc được).
5. Chỉ có ERROR hoặc ĐẠT: bỏ WARN và INFO ở mọi script.

## Thay đổi chính
- **Vị trí bám kịch bản:** K17 (cùng ô), K18 (đuôi chỉ kế thừa), K19 (không tọa độ trong prompt), K20 (mọi vị trí có nguồn); K14 lên ERROR; thêm "Left to right across the frame" tự động.
- **Nhịp:** `kiem_nhip.py` có mã N01 đến N04, ngưỡng ở `assets/nguong.json` (thoại ít nhất 1,8 từ/giây truyện ở ver 17; nâng lên 2,5 ở ver 18); `do_video.py` đo video thật.
- **Chia thời lượng tập:** `doc_kich_ban.py plan N` và bước 5.0 trong SKILL.md (cổng duyệt).
- **Gọn:** bỏ K11, K12, K16 và các W; mã E15 đến E25 thay cho W cũ; `so_thoai.py` thiếu hoặc sai thứ tự thoại thành ERROR; `xlsx_tools.py add-video` mặc định quy tắc v17.
- **Hồi quy:** `tests/data/T1C01_v11.txt` (ca thật) phải bị K17, K19, N01 bắt.

## Hạn chế
- Ngưỡng nhịp và mô hình thời gian rút từ **hai** video mẫu: là giả thuyết, cần thêm mẫu.
- Công cụ kiểm chỗ trùng ô và nguồn, **không kiểm được ý nghĩa**: vị trí có đúng ý kịch bản hay không vẫn do Claude (Phản biện) và xem khung thật của video.
- Bản v11 T1 (6 clip, 75 giây) sẽ không qua N01, K17, K19; cần chia lại bằng `plan` khi làm lại.


---
## CHANGELOG-17-18.md
# Từ ver 17 sang ver 18

Nguyên nhân: clip T1C01 của bản v11 sai bối cảnh dù ver 17 báo đạt. Bàn tách khỏi tường và người đứng hai bên bàn (ảnh duyệt: bàn sát tường); váy mẫu nhân đôi (câu mở đầu prompt đặt váy ở bàn, kịch bản để trên ma-nơ-canh); hành động chặn tay không có trong shot; vật và tư thế không có nguồn (ống chỉ trong tay Elaine, khoanh tay của Vivian). Mục tiêu: **video đúng kịch bản**, nên ver 18 thêm một chuỗi truy vết từ dòng kịch bản đến sổ, prompt và video.

## Điều đã chốt (người dùng duyệt)
1. Làm ver 18 từ ver 17 (không sửa ver 15, 16, 17).
2. **Biến thể bối cảnh:** giờ và nguồn sáng, hiện trạng, cách xếp đồ, cửa và rèm, dàn dựng, chữ cố định; mỗi biến thể một bộ ảnh và một dòng Lighting.
3. Hai tab mới **Sổ bối cảnh** và **Sổ đồ vật** (mặt tiếp cận, vật duy nhất, trạng thái theo clip, nguồn).
4. **Bước 1.5 Dò bối cảnh từ kịch bản** (cổng duyệt) và danh sách **Điểm mơ hồ** (cách hiểu tối thiểu, người dùng duyệt).
5. Duyệt ảnh có đối chiếu chéo các góc và "Bố cục khóa"; prompt có khối **LAYOUT LOCK** (quan hệ, không tọa độ); Master kèm theo khi cần.
6. Kiểm mới **B01 đến B07** (bối cảnh) và **T01 đến T07** (truy vết).
7. **Phiếu đối chiếu** từng dòng kịch bản với video (Khớp, Lệch, Thiếu, Thừa; phân loại Sổ, Ảnh, Prompt, Mô hình).
8. Thứ tự ưu tiên khi mâu thuẫn: sự kiện theo kịch bản; hình dáng và bố cục theo ảnh đã duyệt; hai bên mâu thuẫn thì hỏi.

## Thay đổi chính
- **Tài liệu mới:** `bo-canh.md`, `truy-vet-kich-ban.md`; cập nhật `luat-hien-hanh.md`, `xlsx-cau-truc.md`, `anh-dia-diem.md`, `khung-hinh.md` mục 14, `phan-bien.md` mục 6, `xem-video.md` mục 4, `nhat-ky-thu-nghiem.md`.
- **Script mới:** `bo_canh_lib.py` (định nghĩa tab), `so_bo_canh.py` (ghi và sửa tab), `kiem_bo_canh.py` (B01 đến B07), `kiem_truy_vet.py` (T01 đến T07), `layout_lock.py` (dựng LAYOUT LOCK).
- **Script đổi:** `sinh_prompt.py` nhận `bien_the` (bắt buộc khi file có Sổ bối cảnh: lỗi B01), chép Lighting biến thể, thêm LAYOUT LOCK và câu NEGATIVES, `world.spatial_relation_only`; quy tắc mặc định `v18`. `xlsx_tools.py`: cột Quy tắc `v18`, `apply-visibility` hiện thêm Sổ bối cảnh, Sổ đồ vật, Điểm mơ hồ, Phiếu đối chiếu.
- **Test mới:** `tests/chay_thu_bo_canh.py` (có ca hồi quy thật T1C01 v11: B04 và T05 phải bắt).

## Hạn chế
- Công cụ kiểm khớp với **sổ**; sổ có đúng ý kịch bản hay không do Claude (Phản biện) và người dùng duyệt; mô hình video làm đúng prompt hay không chỉ biết khi xem video.
- B03 dùng tọa độ của đặc tả: bắt đặc tả tự mâu thuẫn, **không bắt được** việc mô hình tự kéo bàn ra. Hiệu lực LAYOUT LOCK và ảnh Master kèm theo là [CHƯA KIỂM CHỨNG]: thử hai bản T1C01 lại.
- Prompt dài thêm vài trăm ký tự (LAYOUT LOCK): bật `spatial_relation_only` hoặc rút khối lặp nếu quá 14.500.
- Bản v11 T1 vẫn phải dựng lại (chia clip bằng `plan`) và cần Sổ bối cảnh, Sổ đồ vật trước khi tạo prompt.

## Điều chỉnh sau
- **Mật độ thoại tối thiểu nâng từ 1,8 lên 2,5 từ/giây** (người dùng yêu cầu; gần mức đo từ hai phim mẫu 2,5 đến 2,6). Hệ quả: trên phim thử (53 clip) có 41 clip dưới ngưỡng. Cách xử lý đã chốt: clip hành động ít lời được miễn bằng `mien_mat_do_clip` kèm lý do ở cột Phản biện; không kéo dài clip hay cắt chuỗi nhân quả để đủ mật độ.

## Điều chỉnh khi dựng thật T1 (phim 剪掉他的名字)
- `layout_lock.py`: gom các vật cùng mặt tiếp cận thành một câu, câu "đúng một X" gộp một dòng (tiết kiệm khoảng 700 ký tự mỗi clip); `vi_tri_dung` viết kèm giới từ ("on the worktable").
- `sinh_prompt.py`: dòng `@KhungCuoi...` chỉ ghi khi clip có ảnh đầu (clip đầu phim, clip đổi địa điểm không có).
- Kiểm T01 chỉ so từ khóa beat với dòng "Shot n" (mô tả cỡ cảnh và In frame), không so khối TIMELINE: từ khóa beat phải khớp chữ trong In frame (dùng gốc từ: "reach", "walk").
- Ngữ nghĩa K14/K18: `In frame` là trạng thái đầu shot; sự kiện `moves` khai ở shot đang di chuyển; trạng thái cuối đuôi lấy từ `tail.people`.


---
## CHANGELOG-18-20.md
# Đổi gì từ ver 18 (và 19, chỉ đổi tên) sang ver 20

- **Mật độ thoại tối thiểu hạ từ 2,5 xuống 2,0 từ/giây** (người dùng yêu cầu: nhịp "hơi nhanh quá"). Đổi ở `assets/nguong.json`, mặc định trong `doc_kich_ban.py` và `kiem_nhip.py`, `references/nhip.md`.
- Ver 19 chỉ là đổi tên của ver 18 (để khỏi lẫn file), không đổi nội dung.
- **[GIẢ THUYẾT]** 2,0 là mức người dùng thấy hợp lý sau khi xem ước lượng, chưa đo trên video thật; số liệu hai phim mẫu (2,5 đến 2,6) cao hơn. Kiểm khi có video T1.
- Clip hành động ít lời vẫn có thể miễn qua `mien_mat_do_clip`, kèm lý do ở cột Phản biện.
- **Bộ kiểm nhân quả mới (người dùng yêu cầu):** tab ẩn **Sổ trạng thái**, script `kiem_nhan_qua.py` (C01 đến C12), `references/nhan-qua.md`, test `tests/chay_thu_nhan_qua.py`; Phiếu đối chiếu thêm cột Nhân quả. `[GIẢ THUYẾT]` đến khi có video đối chiếu.
- `sinh_prompt.py` **không** tự sinh câu nhân quả: người viết spec tự viết câu sự kiện, và `kiem_nhan_qua.py` buộc từ khóa của sổ phải có trong đoạn Shot.
- Chưa kiểm: trục 180 độ, eyeline, đường nhìn và đường đi xuyên vật che, ý nghĩa đúng của nguyên nhân (xem `nhan-qua.md` mục 4).


---
## CHANGELOG-20-21.md
# Ver 20 sang ver 21
- **Bỏ mọi ngưỡng nhịp** (người dùng: nhịp phải theo kịch bản, ví dụ cảnh cãi nhau). N01 (mật độ), N02 (câu đầu), N04 (máy quick) không còn; `assets/nguong.json` chỉ còn `shot_thoai_toi_thieu_tu_moi_giay` 4,0. N03 đổi nghĩa: không cho shot quá dài so với lời nữa, mà chặn shot quá **ngắn** để nói hết lời (từ ÷ 4,0 giây). `doc_kich_ban.py plan` không còn cờ "thưa".
- **Nhận bảng chia clip và shot của Dreamina** (`doc_kich_ban.py dreamina`): đối chiếu thoại nguyên văn và thứ tự, giây mỗi clip, một clip một cảnh, shot đủ dài; in số liệu không ngưỡng.
- **C04 xuyên cảnh:** vật không tự chuyển tay giữa hai clip khác cảnh (ca thông báo từ Caleb sang Elaine).
- **xlsx chỉ hiện Ảnh, Voice, Prompt video**, ẩn cột phụ trong ba loại tab đó.
- Hồi quy: ca T1C01 v11 chỉ còn bị chặn lỗi vật lý; test mới cho dreamina, ẩn cột, C04 xuyên cảnh.
- **Sửa sau khi dựng thật tập 1 (9 clip):** C04 chỉ coi là "cầm vật" khi từ khóa vật không đứng sau `into`, `onto`, `wearing`, `beside`, `near` (cắm kim vào hộp, đeo nhẫn không còn bị báo vật chuyển tay); `apply-visibility` ẩn cột theo tên cột đúng (không còn giữ nhầm "Trạng thái đầu clip", "Trạng thái cuối clip").


---
## CHANGELOG-21-22.md
# Ver 21 sang ver 22

Lý do: video T1C01 và T1C02 (tập 1 "Cut His Name Out") có người xuất hiện vô lý dù ver 21 báo ĐẠT: Caleb hiện từ sau lưng Nora, Vivian xuất hiện ở shot không có cô, người thứ năm phản chiếu ở đuôi.

## Thay đổi
- `kiem_nhan_qua.py`: thêm C13 đến C22 (xem `nhan-qua.md`).
- `sinh_prompt.py`: HARD RULES thay "Exactly N people" (cả video, lấy từ refs) bằng "People visible per shot, no more and no fewer: shot 1: two (A, B); ...; the reference tail: ..." tính từ In frame từng shot; CAST RULES không còn nêu tổng số người. Thêm hàm `visible_names`.
- `kiem_noi_clip.py`: không đổi (đọc End state và START STATE từ prompt, không cần thêm người vào `refs`).
- Mới `trich_khung.py` (khung từng shot để đối chiếu video).
- Không làm: kiểm gương và kính (Dreamina tự xử lý).

## Việc cần làm với xlsx cũ
Chạy lại `sinh_prompt.py` để có luật đếm theo shot; C16 báo ERROR với prompt còn "Exactly N people". Sửa các chỗ C13 báo (In frame đầu shot).

## Độ tin cậy
Mọi ngưỡng (1,3 m, 2,5 m, 2,0 s) là giả thuyết `[CHƯA KIỂM CHỨNG]`. Bộ kiểm chỉ lint prompt và sổ; video vẫn phải đối chiếu bằng khung trích.


---
## CHANGELOG-22-23.md
# Ver 22 sang ver 23

Nguồn: rà soát skill khi dựng ValoisHeir (Jenova viết kịch bản, ảnh Master và Cua trùng nhau) và rà bộ kiểm nhân quả và prompt video.

## Bộ ảnh địa điểm
- **Bỏ ảnh `Cua`.** Ảnh đứng ở cửa nhìn vào gần như trùng Master. `Sau` (nhìn ngược từ điểm sâu nhất về phía cửa) thành ảnh bắt buộc và gánh vai trò nhìn tường có cửa. Số ảnh: phòng nhỏ 6, trong nhà lớn 7, ngoài trời hẹp 6, ngoài trời rộng 4. Đánh số lại: Master 0, Trai 1, Phai 2, Tren 3, San 4, Sau 5, Goc 6, GocDoi 7. `kiem_bo_canh.py` vẫn nhận tên Cua cho dự án cũ.
- Duyệt Master trước, rồi mới phát prompt các góc còn lại (Bước 3).

## Nhân quả
- Mới: **C23** trục 180 độ (đảo trái phải khi máy nhảy qua đường nối hai người), **C24** đường đi xuyên hộp vật cố định, **C25** nguyên nhân PHAN_UNG và BIET cùng cảnh. C12 siết thêm mốc giây của từ khóa. C06 bắt dòng nháp còn `CAN_BO_SUNG`.
- Ngưỡng (tốc độ, tầm với, độ trễ phản ứng, độ lệch tiếng động và từ khóa, số tham chiếu tối đa) chuyển sang `assets/nguong.json`.
- **Ngoại lệ có lý do:** `--waive MÃ:VỊ_TRÍ:LÝ_DO` hoặc tab Ngoại lệ; in `[NGOẠI LỆ]`, không tính lỗi.
- `so_bo_canh.py draft-trang-thai` nháp Sổ trạng thái từ Đặc tả.
- `nhan-qua.md` và `luat-hien-hanh.md` viết lại liền mạch (hết trùng số luật 21, hết tiêu đề ver 20).

## Prompt video
- `kiem_tat_ca.py`: một lệnh chạy mọi cổng, in bảng tổng (Bước 5 mục 6).
- E21 gộp vào N03 (một luật, một nơi tính). Mới E26: có Sổ bối cảnh mà prompt thiếu LAYOUT LOCK. `kiem_prompt.py --ghi-rui-ro` ghi Rủi ro từ khóa vào xlsx.
- Mã cho hai cổng trước đây không có mã: **K21** (kiem_noi_clip), **D01** (so_thoai).
- `doc_kich_ban.py`: so tên Cast với người nói không phân biệt hoa thường.
- `assets/prompt_dreamina.md` thay bằng prompt đặt hàng short drama (Jenova).

## Bản vá sau lần dựng thật (ValoisHeir tập 1, 7 clip)
- `sinh_prompt.py`: clip đầu phim không có `frame` không còn KeyError; cận mặt viết `in` là chuỗi ("Nora's face ...") được tính là một người trong "People visible per shot".
- `kiem_nhan_qua.py`: C16 đọc được số 0 và `in` dạng chuỗi (trước đó báo sai "-1"); C19 không đòi CAM khi Sổ đồ vật đã khai trạng thái đầu cảnh của vật trong tay người đó (cột `vi_tri_cam` là Vị trí CẤM ở B04, không phải vị trí cầm: đừng dùng để qua C19).
- `bo_canh_lib.shots_of`: gộp cả đoạn TIMELINE của shot (nơi sinh_prompt đặt hành động) nên T01 thấy từ khóa hành động.
- `kiem_truy_vet.py` T05: từ khóa CẤM khớp theo từ nguyên ("hat" không khớp "that", "ring" không khớp "hovering").
- `layout_lock.py`: bỏ câu rỗng cho vật có đủ 4 mặt tiếp cận (tiết kiệm khoảng 130 ký tự mỗi clip).
- Bài học dựng: khung 15.000 ký tự rất chặt với clip 6 shot trở lên (phần lặp cố định khoảng 8.500 ký tự). Mô tả ảnh trạm ngắn, `desc` cận mặt ngắn, `in` cận mặt viết một chuỗi. Luật mở clip (K21) so LỚP cỡ cảnh: cận, cận vừa và cận đặc cùng một lớp, nên đầu clip sau không được cùng lớp "close" với shot kể chuyện cuối clip trước.
- Mốc "At X s" trong `action` là giây TUYỆT ĐỐI trong clip (không tính từ đầu shot).

## Chưa làm trong ver 23 (đã đề xuất, chờ dữ liệu hoặc quyết định)
- Kiểm trang phục so với hành động (cần thêm cột dữ liệu trong Sổ nhân vật cảnh).
- `update-image --prompt` và sửa hoặc xóa dòng Sổ đồ vật bằng lệnh; quét vật thiếu trong Sổ đồ vật.
- Mọi ngưỡng nhân quả vẫn là [GIẢ THUYẾT]: cần video đối chiếu để hiệu chuẩn và đo tỷ lệ báo nhầm.


---
## CHANGELOG-23-24.md
# Đổi gì từ ver 23 sang ver 24

Nguồn: hai clip chạy thật của ValoisHeir tập 1 (mạch, camera, chuyển động đạt) lộ hai lỗi mà bộ kiểm ver 23 không bắt: (1) vị trí người ở shot cuối clip 1 sai so với cảnh Elena bước vào; (2) giọng clip 2 lọt sang đuôi 1 giây (đo được tiếng đến 12,1 s, đuôi bắt đầu 12,0 s). Cộng một góp ý: cảnh mở cửa cần ảnh phía sau cánh cửa. Mọi hiệu lực với Seedance của phần mới là **[CHƯA KIỂM CHỨNG]** đến khi có video đối chiếu.

## 1. Vị trí nhân vật (P01 đến P06, `vi_tri.py`, `kiem_vi_tri.py`)
- `sinh_prompt.py` dựng câu **Spacing** từ tọa độ xy: khoảng cách mỗi người tới vật neo (vật cố định gần nhất, hoặc `anchor` trong đặc tả) và giữa các cặp từ 1,5 m, làm tròn 0,5 m, bằng chữ ("two metres from the signing table with empty floor between"). Chèn vào In frame của mọi shot có tọa độ, kể cả đuôi, và vào START STATE (từ `start_xy`). Tọa độ vẫn **không** vào prompt, chỉ số mét.
- P01 Spacing khác hình học trong Đặc tả; P02 shot nhiều người hoặc đuôi thiếu Spacing (đuôi thiếu một người); P03 đổi hướng mặt trên 60 độ mà không có sự kiện `moves`; P04 cặp từ 1,5 m thiếu trong Spacing; P05 đầu clip sau lệch cuối clip trước quá 0,5 m về khoảng cách tới vật neo, hoặc START STATE thiếu Spacing; P06 đuôi nhìn dọc trục nối hai người xa nhau (góc dưới 60 độ, hai người cách từ 1,5 m).
- **Đuôi dùng trạm nhìn ngang** (Trai hoặc Phải) khi có người xếp theo chiều sâu; trạm góc hoặc dọc trục làm dẹt độ sâu (nguyên nhân ước đoán của lỗi clip 1).
- `trich_khung.py` và Phiếu đối chiếu: so vị trí khung cuối thật với Spacing của đuôi (xem `xem-video.md`).
- Thí nghiệm ảnh sơ đồ mặt bằng kèm theo: **chỉ làm nếu Spacing chưa đủ**; [CHƯA KIỂM CHỨNG], chưa cài.

## 2. Giọng và đuôi im lặng (N04, D02, `giong_lib.py`, `do_giong.py`)
- Giờ kết thúc dự kiến của câu = giờ bắt đầu + số từ ÷ 2,8 + 0,2 s mỗi chỗ ngắt (dấu , . ? ! ... trong câu). Số liệu trong `assets/nguong.json` khối "giong" (đo từ clip 2: Julian chậm nhất khoảng 3 từ/giây).
- **N04 (dùng lại mã đã bỏ ở ver 21, nghĩa mới):** câu thoại cuối phải xong trước (giờ bắt đầu đuôi − 0,8 s). Không đạt thì dời câu lên, chuyển lời sang clip sau, thêm shot phản ứng im lặng, hoặc kéo dài clip.
- SOUND có thêm: "All dialogue is finished by X s. From X s to the end of the clip there is no voice, no breath, no speech and no vocal sound of any kind, only quiet room tone." (X = bắt đầu đuôi − 0,5 s); đuôi mô tả "completely silent".
- **D02 `do_giong.py VIDEO`:** đo hoạt động âm thanh theo cửa sổ 0,1 s, báo đoạn có tiếng, so mốc từng câu với kế hoạch (`--xlsx --clip`), ERROR nếu có tiếng trong `--tail` giây cuối. Không phân biệt giọng với tiếng động; trong đuôi mọi tiếng đều tính. Chạy sau mỗi video.

## 3. Cảnh có cửa (B08, E27, cột mới)
- Sổ đồ vật thêm hai cột: **Chiều mở cửa** (vào trong | ra ngoài) và **Ảnh phía sau cửa** (tên asset). Ảnh `{ĐịaĐiểm}Ngoai{TênCửa}` là ảnh địa điểm bình thường (tab Ảnh tham chiếu), nhìn từ trong phòng qua cửa mở.
- **B08:** cửa có sự kiện VAO, ROI, NGOAI_KHUNG hoặc DOI_TRANG_THAI trong Sổ trạng thái phải có chiều mở, ảnh phía sau cửa, ảnh có trong tab Ảnh tham chiếu và **đã duyệt**.
- **E27:** clip có sự kiện cửa phải có `@ảnh` trong REFERENCES và câu LAYOUT LOCK "Beyond the open <cửa>: exactly as in the reference <ảnh>; nothing else appears there." (do `layout_lock.py` dựng).
- **K22 gộp vào E27** (không làm mã riêng): cùng một kiểm tra, tách ra không thêm thông tin.

## 4. Thay đổi để vừa 15.000 ký tự
Câu Spacing thêm khoảng 300 đến 700 ký tự mỗi clip nhiều người. Bù bằng: LAYOUT LOCK gộp một câu ("Fixed exactly as in the references, with people standing only on the listed sides: ..."), bỏ câu "never on ..." trừ vật đứng riêng một dòng; tay trái và phải giống nhau gộp một mệnh đề; câu đuôi và rule_space ngắn hơn. Hiệu lực của dạng LAYOUT LOCK gộp là [CHƯA KIỂM CHỨNG].

## 5. Kiểm thử
`tests/chay_thu_ver24.py` (Spacing, giọng, D02 trên wav tổng hợp, P01, P04, P06, LAYOUT LOCK cửa); `chay_thu_bo_canh.py` đổi câu mong đợi sang dạng LAYOUT LOCK gộp.

## 6. Prompt đặt hàng kịch bản: mặt bằng nhà nhiều phòng
`assets/prompt_dreamina.md` thêm mục 4e (Jenova tự xác định từ kịch bản có nhà nhiều phòng liên thông hay không), mẫu Mặt bằng và mẫu Mặt bằng (Phần C: bảng phòng, bảng cửa hai đầu khớp hướng, sơ đồ chữ, chuyến đi, khối phong cách chung, cảnh nhìn qua cửa hai chiều, ánh sáng giữa các phòng), trường 'thuộc nhà nào' trong Địa điểm, chuyến đi trong GHI CHÚ, và bước tự kiểm (a đến e) trong Phần D. Chưa có tab Sổ mặt bằng và mã B09-B11 trong skill [ĐỀ XUẤT, chờ duyệt].


---
## CHANGELOG-24-25.md
# Đổi gì từ ver 24 sang ver 25

Nguồn: clip 2 chạy thật (shot cuối sai vị trí dù clip 1 đúng) và nhận xét "bộ kiểm phải thật chặt". Mọi hiệu lực với Seedance là **[CHƯA KIỂM CHỨNG]**.

## Nguyên nhân đã chẩn đoán (giả thuyết từ khung hình)
- Đuôi clip 2 vẫn dùng trạm góc Goc (ver 24 chỉ sửa clip 1).
- Spacing chỉ nói khoảng cách, không nói phía của bàn: mô hình đặt Julian và Chloe phía sau bàn.
- Hướng máy của đuôi lật ngược so với shot cuối thấy nhóm: mô hình xếp lại nhóm khi máy sang phía đối diện. Clip 1 không bị vì máy cùng phía.
- Mô hình bỏ qua ảnh trạm (khung thật không theo trạm ghi trong prompt).
- Julian mất đầu: sheet nhân vật cũ cắt đầu ở ba hình toàn thân.

## 1. Ảnh nhân vật
Ba toàn thân **có đầu**, nền xám sáng (`anh.md`, dòng RIGHT mới). Bản cắt ở cổ bỏ hiệu lực.

## 2. Kiểm vị trí (`kiem_vi_tri.py`, `vi_tri.py`)
- **Spacing có phía:** "Julian is half a metre from the signing table on its south side"; cặp người chỉ nêu từ 2 m (PAIR_MIN) để tiết kiệm ký tự.
- **Câu View (V03):** "View: camera on the south side looking north; nearest to farthest: A, B, the signing table." cho mọi shot có từ 2 người và đuôi. K09 và E18 miễn cho câu này.
- V01 máy không lật (đuôi lệch quá 90 độ so với shot cuối thấy nhóm, hoặc sang bên kia trục nối hai người xa nhau, trừ khi máy gần trục dưới 0,5 m); V02 phía của vật neo đúng và nằm trong mặt tiếp cận; V03 câu View đúng; V04 thứ tự trái phải đúng (chỉ bắt buộc khi mọi người ở ô trái-phải khác nhau); V05 'back' hoặc 'forward' đúng chiều xy; V06 nối clip cùng phía của vật neo; V07 đuôi không đổi hướng mặt hoặc xy mà không có moves; V08 không dùng 'table behind them'; V09 hai người thẳng hàng với máy (chồng lấn); V10 đường đi cắt vật cố định.
- P06 ngưỡng 75 độ. Đặc tả `"frozen": true` (clip đã chạy và duyệt) bỏ qua P, V, E27, B08.
- **Lưu ý khi chọn trạm đuôi:** V01, V09 và P06 có thể mâu thuẫn khi nhóm xếp theo hai trục (clip 2: Elena-Chloe dọc bắc-nam, Julian-Chloe dọc đông-tây). Khi đó dùng trạm giống shot cuối và ghi ngoại lệ có lý do (tab Ngoại lệ), rồi kiểm bằng video.

## 3. Giọng
N04 cộng 0,5 s trễ khởi đầu (đo: 0,2 đến 0,9 s). Clip 2 và clip 6 kéo dài thêm 1 s để đủ đệm.

## 4. Đo trên video (`do_vi_tri.py`)
- D03: nhận người bằng màu (Elena=blond, Julian=black, Chloe=green+red; chỉnh bằng `--mau`), so thứ tự trái-phải và gần-xa với dự đoán. D05: không đo được là ERROR, xác nhận tay bằng `--xac-nhan`. Luôn lưu khung ảnh và nhắc xác nhận tay "người đứng trước hay sau bàn".
- **Độ tin cậy [GIẢ THUYẾT, thấp]:** thử trên hai video ValoisHeir, màu cho kết quả sai hoặc không đo được ở nhiều khung (người nhỏ trong khung dọc 9:16, bàn đá đen lẫn áo đen của Julian). Dùng như công cụ trích khung và gợi ý cho Phiếu vị trí thủ công, **không** như bằng chứng tự động. Cần cải tiến (nhận dạng bằng mô hình thị giác) trước khi tin.
- **D04 (chuỗi thời gian): chưa cài.**

## 5. Mặt bằng nhà nhiều phòng
Tab **Sổ mặt bằng** (`so_bo_canh.py add --tab mat-bang`) và `kiem_mat_bang.py` (B09 cửa hai đầu, tường đối nhau, ảnh phía sau cửa đã duyệt; B10 chuyến đi có cửa nối; B11 chung khối phong cách). Prompt kịch bản đã có mục Mặt bằng (ver 24).

## 6. Ký tự
Bù cho các câu mới bằng cách gộp LAYOUT LOCK, bỏ câu lặp, rút câu KhungCuoi, PAIR_MIN 2 m. Clip 3 vẫn sát 14.500.

## 7. Chưa làm (đã nói với người dùng)
Cột "Dấu màu" trong Sổ nhân vật (dùng `--mau`), D04, thí nghiệm A/B ảnh sơ đồ mặt bằng, cổng tự động "khung cuối đạt D03 mới dùng làm ảnh đầu".


---
## CHANGELOG-25-26.md
# Đổi gì từ ver 25 sang ver 26

Nguồn: clip 2 đến 4 của ValoisHeir chạy thật. Hai lần liên tiếp khung đuôi sai vị trí dù prompt đầy đủ (khoảng 13.000 ký tự, 2.000 từ) đạt mọi cổng kiểm. Prompt rút gọn (khoảng 450 từ) cho khung cuối đúng ở clip 2, 3, 4. Hiệu lực với Seedance vẫn **[CHƯA KIỂM CHỨNG]** ngoài 3 clip này; nguyên nhân (prompt quá dài làm mô hình bỏ qua chỉ dẫn quan trọng) là giả thuyết.

## 1. Prompt lean là mặc định (`sinh_prompt.py`, bỏ bằng `--full`)
Thứ tự: dòng phong cách (mở đầu "Live-action film look", 9:16, số giây, số cú cắt) rồi REFERENCES, SHOTS, AUDIO, CONTINUITY. Dài khoảng 2.400 đến 4.100 ký tự.
- Bỏ: SPATIAL LOCK, START STATE, HARD RULES, TIMELINE, NEGATIVES, FINAL CHECK, LAYOUT LOCK, CAST RULES, khối Lighting dài, câu Spacing/View.
- Dòng tham chiếu khung cuối clip trước: "@KhungCuoiTnCnn: reference for the positions and state of the characters: ..." (trạng thái cuối thật của clip trước, thay cho START STATE).
- Đặc tả clip cần khóa `lean`: `ref_state`, `final` (clip có đuôi), `cont`; tùy chọn `effects`, `gstop`. Shot có thể có `lean_head`, `lean_action`.
- Bản đầy đủ cũ vẫn được dựng và lưu nén trong tab Đặc tả (khóa `full_z`); `kiem_tat_ca.py` kiểm bản đầy đủ đó trên bản sao tạm để mọi cổng cũ (K, E, N, P, V, C, B, T) tiếp tục kiểm đặc tả.

## 2. Quy tắc mới
- Thời lượng shot là **số nguyên**, tiêu đề "Shot 2, 3 s:" (không ghi từ đến). `kiem_khung.py` đọc được cả hai dạng.
- Thoại vào ngay sau cú cắt (0,1 s), nằm trong shot chứa nó; N04 vẫn tính 2,8 từ/giây cộng 0,5 s trễ.
- Đuôi 1 s là shot cuối, mô tả bằng lời thường: máy ở phía nào nhìn hướng nào, thứ tự trái-phải, "nobody behind it". Shot kể chuyện cuối có đệm im lặng; AUDIO ghi "All speech is finished before X s".

## 3. Bộ kiểm mới `kiem_lean.py`
L01 đủ phần và không còn khối cũ; L02 ≤ 4.500 ký tự; L03 tiêu đề shot số nguyên, đúng số shot và tổng; L04 thoại nguyên văn đúng shot; L05 và L07 dòng @ đủ; L06 câu im lặng đuôi; **V11** đoạn Khung cuối: đủ tên, máy đúng phía, thứ tự trái-phải theo xy và trạm, không "behind the table", có "nobody behind it", người đã bước ra (sự kiện moves) mà cách vật neo trên 0,8 m không được ghi "at the table" (lỗi thật ở clip 3).
Tests: `tests/chay_thu_ver27.py`, fixture `tests/fixtures/lean_v8.json`.

## 4. Quy trình video (cổng khung)
- Sau khi chạy clip, Claude xem khung cuối từng shot và đuôi, lập bảng đối chiếu (phía của bàn, thứ tự, mối quan hệ nhân quả) **trước khi** người dùng dùng khung làm tham chiếu clip sau. Đo màu D03 chỉ còn là công cụ trích khung (độ tin cậy thấp), không phải bằng chứng.
- Sổ chuẩn ghi vị trí thật quan sát được (ví dụ Julian bước ra khỏi bàn ở clip 3).

## 5. Mẫu lỗi mới (Nhật ký)
- Prompt quá dài, các khối khóa lặp: mô hình bỏ qua câu quan trọng (khung đuôi sai hai lần).
- Câu khung cuối mâu thuẫn sự kiện shot trước: "steps forward" rồi "at the table's south edge" (mô hình làm đúng câu sai).

## 6. Chưa làm
D04 (chuỗi thời gian), cột dấu màu trong Sổ nhân vật, thí nghiệm A/B lean với ảnh khung đuôi, sinh tự động câu khung cuối từ spec (hiện viết tay trong `lean.final` rồi V11 kiểm).


---
## CHANGELOG-26-27.md
# Đổi gì từ ver 26 sang 27

Người dùng chốt định dạng prompt lean sau khi chạy thử clip 2 đến 5 (nền sai ở clip 4 shot 1: prompt ghi Trai nhưng video ra Phai; nguyên nhân chưa rõ, [CHƯA KIỂM CHỨNG]).
- **REFERENCES** như cũ: có @ trước tên asset; ảnh phòng gộp một dòng "the room as seen from N sides; each shot uses the view named in it".
- **SHOTS không dùng @**: mỗi shot ghi rõ ảnh nào bằng "background: the location image X" hoặc "in the view of the location image X"; đoạn khung cuối cũng vậy. `sinh_prompt.py` đổi @ thành chữ ở SHOTS (hàm `no_at`).
- **kiem_lean.py L07 mới**: SHOTS không còn @; mọi ảnh dùng trong shot phải có dòng @X trong REFERENCES; mọi trạm của đặc tả phải xuất hiện trong SHOTS.
- Dòng @KhungCuoi: trạng thái cuối **thật** của clip trước (xem khung bằng mắt), không dùng trạng thái dự kiến khi đã có video.
- Ghi chú: khung cuối thật của clip 5 khác đặc tả (Chloe không còn nắm tay Julian); kiểm tra các câu CONTINUITY và shot đầu clip sau cho khớp.
- Tests: `tests/chay_thu_ver27.py`.


---
## Ver 27 sang 28
- Luật mới: ảnh nhân vật chỉ có thứ gắn cố định; vật tháo được (găng, áo khoác, mũ...) là đạo cụ riêng (`anh.md` mục 1, luật 24). Trước đó ver 27 xếp găng, khăn, giày vào trang phục.
- Màu hàng ảnh trong xlsx: xanh Đã duyệt, hồng Cần tạo lại hoặc Cần tạo mới, xám Không dùng (luật 25); `xlsx_tools.py` tô cả hàng, thêm lệnh `recolor-images`.
- Script mới: `kiem_anh.py` (A01 đến A03); `kiem_lean.py` thêm L08; `kiem_tat_ca.py` gọi kiem_anh.
- SKILL.md gọn lại: bỏ các đoạn trùng, gom CHANGELOG vào `references/LICH-SU.md`, Bước 5 viết theo prompt lean.
- Chưa kiểm chứng: hiệu lực của việc tách găng ra đạo cụ với Seedance (chờ video).


---
## Ver 29 (2026-12-03): theo Dreamina Seedance 2.5 Prompt Guide
- Prompt lean: **bỏ "vertical 9:16, N seconds"** khỏi dòng mở đầu (guide: không đưa tỉ lệ và thời lượng vào prompt). Giữ số cú cắt. Bản đầy đủ nội bộ (`--full`, chỉ để các cổng cũ kiểm đặc tả) không đổi.
- Prompt lean: **giữ "ignore the background"** ở dòng nhân vật (trước đây `lean_text` cắt bỏ).
- Prompt lean: **thêm câu tóm tắt** sau dòng mở đầu (khóa `lean.summary` trong đặc tả, bắt buộc; ≤ 260 ký tự). Kiểm bằng L09 (`kiem_lean.py`).
- Không đổi: cách nối clip (ảnh khung cuối chỉ tham khảo + đuôi 1 giây), cú pháp @TênAsset, các câu phủ định về hình ảnh.
- Đặc tả clip cũ chưa có `lean.summary` sẽ báo lỗi khi dựng lại prompt lean: thêm khóa này vào đặc tả.
- Fixture `tests/fixtures/lean_v8.json` và `tests/chay_thu_ver27.py` cập nhật (thêm ca L09).


---
## Ver 30 (2026-12-03): hoàn thiện sau rà soát ver 29
Bản lean là bản gửi Dreamnia; bản đầy đủ chỉ còn là bản nội bộ cho các cổng kiểm cũ.
- **Chữ trên hình ở bản lean:** `sinh_prompt.py` dựng khối ON-SCREEN TEXT (giữa SHOTS và AUDIO) từ `text_on_screen`. Trước đó bản lean bỏ qua khối này nên `so_thoai.py` không kiểm được chữ. **L10** (`kiem_lean.py`) kiểm khối khớp đặc tả; `so_thoai.py` đọc được khối của lean.
- **AUDIO theo Prompt Guide 2.5 [chưa chạy thật]:** "(No music)"; mỗi hiệu ứng một cặp `< >` (ghi chú cũ: Dreamnia có thể bỏ ký tự `< >`, không ảnh hưởng kết quả đã thấy); khóa tùy chọn `lean.dialogue_language` thêm "Dialogue language: X." khi model nói sai ngôn ngữ hoặc cần giọng vùng.
- **Tài liệu:** `khung-prompt-video.md` viết lại cho bản lean (mẫu, quy tắc, clip 2+ và đuôi, chữ trên hình, bảng sửa lỗi theo REFERENCES/SHOTS/AUDIO/CONTINUITY). Khung 12 khối cũ chuyển thành `khung-prompt-video-day-du.md` và `khung-prompt-video-day-du-mau.md`. `assets/vi_du_clip.txt` là ví dụ lean (ví dụ đầy đủ cũ: `tests/data/vi_du_clip_day_du.txt`). Ghi chú "bản đầy đủ nội bộ" ở `khung-hinh.md` và `luat-hien-hanh.md`.
- **SKILL.md:** gọn hơn (bỏ nhãn "(ver NN)", gộp câu lặp ở Bước 6, đánh số lại Bước 5 từ 1 đến 12), sửa giới hạn ký tự (lean ≤ 4.500), "luôn đưa nguyên văn bản lean", nhãn L01 đến L10.
- **Test:** `tests/chay_thu_ver30.py` (16 ca); fixture `lean_v8.json` cập nhật (hiệu ứng `< >`, "(No music)", khối chữ trên hình ở T1C03).
- **Không đổi:** cách nối clip (ảnh khung cuối chỉ tham khảo + đuôi 1 giây), cú pháp @TênAsset, các câu phủ định về hình ảnh trong lean (giữ theo quyết định của người dùng).

## Ver 33
- Spec một nguồn (SHOT, MATRAN, DIENXUAT, KICHTINH) → sinh storyboard, kiểm hình học, ma trận, diễn xuất, kịch tính, prompt.
- Storyboard line art có nền, tối đa 6 ô/sheet; bối cảnh cặp ảnh A/B; mỗi shot có chuyển động máy; clip lẻ ≥ 4 s để sửa shot.
- Jenova chỉ tham khảo; Claude chốt. Bỏ thư viện "Cấm" biểu cảm.
- Mẫu vàng T4C01 đến T4C04; T4C01 duyệt với shot tĩnh (`--cho-phep-tinh`).
- ver 30 gom vào `legacy/` (chỉ `do_vi_tri.py` được chuyển; các script ver 30 khác còn ở `scripts/` vì `xlsx_tools.py` import).
- Giới hạn: không script nào đọc ảnh/video.

## Ver 34
- Gói ngữ cảnh 14 bảng cho Jenova (`v34-ngu-canh.md`, `assets/goi_ngu_canh_valoisheir_den_tap4.md`), prompt hỏi Jenova sinh tự động (`sinh_prompt_jenova.py`, mẫu `assets/prompt_jenova_mau.md`).
- Spec thêm 6 bảng (DIPCHUYEN, DUONGCAMXUC, TRANGPHUC, AMTHANH, BIMAT, NOITAP) và cột (cỡ cảnh, góc máy, số người, chức năng, lý do; vi_dong, hành động giữa thoại, biến đổi theo giây; phan_biet_en).
- Bộ kiểm chi tiết `kiem_goi_v34.py` (G, K, B, N, S, A, H07–H13, M, E, D07–D09), `kiem_goi_ngu_canh.py` (C01–C12), `kiem_tong_the.py`; `kiem_v33.py` thêm dòng 11; thử đột biến `tests/chay_thu_ver34.py`.
- `doc_goi_jenova.py` kiểm ô trống và cột mới. `xlsx_tools.py` thêm `add-context`, `add-tab`, `add-spec` mở rộng.
- Giới hạn đã biết: không script nào đọc ảnh/video; cỡ cảnh kiểm bằng hình học gần đúng (cao khung = d × 36 / mm); K10/K11 chỉ đối chiếu khi có file kịch bản.

## Ver 35
- Ảnh tham chiếu nhân vật mới (từ tập 6): bố cục 3 ô (cận mặt 3/4 | toàn thân chính diện KHÔNG đầu | toàn thân sau lưng CÓ đầu), nền xám trung tính; ảnh cũ và tập 5 giữ nguyên. `v35-anh-nhan-vat.md`, `sinh_anh_nhan_vat_v35.py`, `kiem_anh_nhan_vat_v35.py` (I01–I09), `tests/chay_thu_ver35.py`, bảng NV_MOI (prompt Jenova, `doc_goi_jenova.py`).
- Rủi ro chưa kiểm chứng: ô 2 không đầu có thể làm video thiếu đầu (bài học ver 25); theo dõi ở video đầu tiên.
- Mẫu prompt ver 35 đã bám prompt tham khảo của người dùng (Kodak Vision3 250D, 'as if photographed with no head at all', 'Only Panel 2 is missing the head', 'face panel WIDEST').
