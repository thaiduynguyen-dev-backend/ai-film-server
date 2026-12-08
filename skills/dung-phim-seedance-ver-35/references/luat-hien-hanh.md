> **Ver 30:** mã E, K, N, P, V (trừ V11), C, B kiểm **bản đầy đủ nội bộ** dựng từ cùng đặc tả (E01 14.500 ký tự cũng vậy). Bản gửi Dreamnia là prompt lean, kiểm bằng L01 đến L10 và V11.

# Luật hiện hành của skill dựng phim (ver 28)

Mọi mức kiểm đều là **ERROR hoặc ĐẠT**: không còn WARN hay INFO. Điều đáng ghi mà chưa chắc là lỗi (từ khóa dễ bị chặn, chỗ kịch bản mơ hồ) ghi vào cột "Rủi ro còn mở" và "Mức rủi ro". Chi tiết: `khung-hinh.md`, `camera.md`, `khung-prompt-video.md` mục 4, `nhip.md`, `dien-xuat.md`.

## Luật
1. Mọi người và vật trong khung có nguồn: khung cuối thật clip trước, hành động kịch bản đưa vào, hoặc ảnh địa điểm; nhân vật đã rời phòng muốn xuất hiện lại phải có cảnh vào (`kiem_noi_clip.py`).
2. `In frame:` chỉ tả cái xuất hiện; từ trung cảnh trở ra mỗi người có `screen-left|center|right`, tầng, LEFT hand, RIGHT hand; cận mặt không cần tay, tay đã vào khung phải nêu bên.
3. Không `NOT in this shot`; điều cấm gom xuống NEGATIVES bằng từ chung.
4. Hướng máy và vị trí máy theo la bàn **không vào prompt**; prompt chỉ có cỡ cảnh, tên ảnh địa điểm và bên khung. **Tọa độ cũng không vào prompt** (K19): chỉ nằm trong trường `xy` của đặc tả và bảng trạm, dùng để tính bên khung.
5. Dùng ảnh địa điểm nào thì đính kèm ảnh đó, không thừa không thiếu.
6. Không thời gian chết: shot dài hơn 3,0 giây phải có sự kiện kèm mốc giây.
7. **Vị trí bám kịch bản (ver 17):** mỗi vị trí có `nguon` (K20); không hai người cùng ô nếu kịch bản không cho họ đứng sát nhau, và khi sát nhau phải ghi quan hệ (K17); đuôi chỉ kế thừa trạng thái cuối của shot kể chuyện (K18); trạng thái đổi giữa hai shot phải có sự kiện (K14); vị trí liền clip khớp theo tab Đặc tả (`kiem_noi_clip.py`). Chỗ kịch bản không nói thì chọn tối thiểu và ghi Phản biện, không để mô hình tự chọn.
8. **Bỏ xoay trạm bắt buộc (G01) ở ver 17:** góc chọn theo cảnh và quyền lực, không theo vòng lặp; shot 1 clip nối vẫn phải khác shot kể chuyện cuối của clip trước cả trạm lẫn cỡ cảnh.
9. Sổ chuẩn ghi bảng "Khung cuối thật" (`add-frame`), mục Hiện diện (`add-presence`), mục "Chưa xác nhận ..." (`xem-video.md` mục 3).
10. Mọi clip có clip sau cùng cảnh kết bằng **đuôi tham chiếu 1 giây** (0,8 đến 1,5 giây, wide, tĩnh, không thoại, không sự kiện truyện, đủ người; bị cắt ở hậu kỳ). Clip cuối cảnh đổi địa điểm hoặc thời điểm và clip cuối phim không cần đuôi (`--last-clip none`).
11. Trạng thái cuối clip ghi ở tab **Khung cuối thật**, nguồn duy nhất; đặc tả vị trí lưu ở tab ẩn **Đặc tả** (`sinh_prompt.py` ghi qua `add-video`).
12. Số shot bám kịch bản, không có trần.
13. **Sổ sự kiện:** mỗi sự kiện đổi trạng thái chỉ diễn một lần trong clip (K13); shot sau kế thừa trạng thái (K14).
14. **Thoại nguyên văn** (`so_thoai.py`); lời dài tách qua nhiều shot hoặc clip, không cắt chữ.
15. **Chữ trên hình** đúng nguyên văn theo bảng Chữ trên hình, ở khối ON-SCREEN TEXT.
16. **Nhịp (ver 21):** không có ngưỡng nhịp; chỉ N03 (shot có thoại phải đủ dài để nói hết lời, từ ÷ 4,0 giây). Số liệu nhịp chỉ để xem (`nhip.md`).
17. Không có luật nội dung chặn trước (chạm người, tuổi, từ nhạy cảm): viết đúng kịch bản, bị chặn mới dùng bản nhẹ (`kiem-duyet.md`).
18. **Bối cảnh theo biến thể (ver 18):** mỗi clip dùng ảnh của đúng một biến thể trong Sổ bối cảnh, Lighting chép nguyên văn từ biến thể (B01, B05); đổi biến thể giữa hai clip liền nhau chỉ khi biến thể sau khai Chuyển từ và clip diễn sự kiện chuyển (B06); trạng thái vật liền clip khớp (B07). Chi tiết: `bo-canh.md`.
19. **Hình học bối cảnh (ver 18):** hành động cần chỗ đứng phải có mặt tiếp cận trong Sổ đồ vật (B02); người không đứng trong vùng cấm hay ở mặt không tiếp cận (B03); vật duy nhất không bị đặt sai chỗ hay nhân đôi (B04); prompt có khối LAYOUT LOCK (quan hệ, không tọa độ) khi sinh bằng `sinh_prompt.py` với `bien_the`.
20. **Truy vết kịch bản (ver 18):** Điểm mơ hồ đã trả lời trước khi viết prompt cảnh (T06); mọi beat hành động có shot chứa từ khóa, đúng thứ tự (T01); mọi vật có nguồn, chi tiết đề xuất phải được duyệt, không cầm vật ngoài sổ (T02); trang phục bắt buộc có, đồ cấm không có (T05); số liệu khớp (T03); vào ra đúng dòng (T04); sau khi chạy có Phiếu đối chiếu từng dòng (T07).
21. **Ưu tiên khi mâu thuẫn:** sự kiện và hành động theo kịch bản; hình dáng và bố cục theo ảnh đã duyệt; hai bên mâu thuẫn nhau thì hỏi người dùng.

22. **Nhân quả (ver 20, mở rộng ver 22 và 23):** không có gì tự xuất hiện, tự đổi chỗ, tự đổi trạng thái hay tự biến mất; mỗi thay đổi là một dòng Sổ trạng thái có tác nhân, nguyên nhân, nguồn, và từ khóa EN có trong đoạn Shot hoặc khối TIMELINE của prompt (C01 đến C25). Ngoại lệ có lý do thay cho việc sửa sổ cho qua kiểm (`nhan-qua.md` mục 4). `[GIẢ THUYẾT]` đến khi có video đối chiếu.
23. **Một lệnh kiểm cả bộ (ver 23):** `python scripts/kiem_tat_ca.py --xlsx FILE [--tap N] [--complete] [--last-clip ...]` chạy mọi cổng theo thứ tự và in bảng tổng.

## Bảng mã ERROR
| Mã | Script | Nội dung |
|---|---|---|
| K00 đến K03 | kiem_khung | không nhận ra người từ REFERENCES; còn NOT in this shot; người trong wide không đúng mẫu; tay chưa nêu LEFT, RIGHT |
| K05, K06 | kiem_khung | thời gian chết giữa hai sự kiện; shot dài hơn 3,0 giây không mốc sự kiện |
| K07 | kiem_khung | NEGATIVES thiếu câu chung "No additional people ..." |
| K08, K09 | kiem_khung | ảnh địa điểm thừa hoặc thiếu; hướng nhìn hoặc vị trí máy theo la bàn |
| K15 | kiem_khung | đuôi: phải là shot cuối, duy nhất, 0,8 đến 1,5 giây, không thoại, không "At N s", đủ người |
| K17 | kiem_khung | hai người cùng ô (cùng screen và tầng) không có câu quan hệ |
| K19 | kiem_khung | còn cặp tọa độ "(x, y)" trong prompt (đoạn bản đồ SPATIAL LOCK trước "Shot 1" được miễn) |
| B01 đến B07 | kiem_bo_canh | biến thể và ảnh bối cảnh (B01); hành động cần mặt tiếp cận sổ không cho (B02); đứng trong vùng cấm hoặc mặt không tiếp cận (B03); vật duy nhất sai chỗ hoặc nhân đôi (B04); Lighting không nguyên văn (B05); đổi biến thể không có sự kiện (B06); trạng thái vật liền clip lệch (B07) |
| T01 đến T07 | kiem_truy_vet | beat hành động chưa gán hoặc thiếu từ khóa hoặc sai thứ tự (T01); vật không nguồn, đề xuất chưa duyệt, cầm vật ngoài sổ (T02); số liệu (T03); hiện diện vào ra (T04); trang phục và đồ cấm (T05); điểm mơ hồ chưa trả lời (T06); Phiếu đối chiếu thiếu hoặc sai (T07) |
| C01 đến C12 | kiem_nhan_qua | **ver 20, nhân quả:** người vào, rời, ngoài khung, đổi chỗ, đổi tư thế, vật đổi tay, trạng thái, người nói, tiếng động, hành động thừa đều phải có dòng trong Sổ trạng thái (tác nhân, nguyên nhân, nguồn); chi tiết `nhan-qua.md` |
| C13 đến C25 | kiem_nhan_qua | **ver 22:** C13 trạng thái ĐẦU shot (người VAO, vật CAM hoặc DAT, tư thế) không được là trạng thái SAU sự kiện; C14 rời và vào qua chuyển cảnh cần ROI và VAO; C15 VAO hoặc ROI phải thấy cửa, cửa đóng cần mở; C16 luật đếm người theo từng shot khớp In frame; C17 tầm với (CAM, HONG ≤ 1,3 m, DUA ≤ 2,5 m); C18 vật duy nhất một chủ mỗi shot; C19 vật vào tay phải có nguồn; C20 phản ứng ≤ 2,0 s sau nguyên nhân; C21 mắt không nhìn người ngoài cảnh; C22 người nói ngoài khung phải có vị trí; **ver 23:** C23 trục 180 độ (đảo trái phải khi máy nhảy qua đường nối hai người), C24 đường đi xuyên hộp vật cố định, C25 nguyên nhân PHAN_UNG và BIET cùng cảnh |
| K13, K14 | sinh_prompt | diễn lại sự kiện đã xảy ra; trạng thái đổi giữa hai shot mà không có sự kiện `moves` |
| K18 | sinh_prompt | đuôi đổi hoặc thêm trạng thái mà không có sự kiện; người chưa từng có trạng thái đủ tay mà không khai `add` |
| K20 | sinh_prompt | vị trí thiếu `nguon` hoặc mã dòng không có trong tab Kịch bản tách |
| B01 (spec) | sinh_prompt | file có Sổ bối cảnh mà spec thiếu `bien_the` hoặc `bien_the` không có trong sổ |
| E01 | kiem_prompt | dài hơn 14.500 ký tự (giới hạn cứng 15.000) |
| E26 | kiem_prompt | **ver 23:** file có Sổ bối cảnh mà prompt thiếu khối LAYOUT LOCK (luật 19) |
| E02 đến E14 | kiem_prompt | từ cấm kỹ thuật; luật @; thiếu khối; dòng Lighting; dòng mở đầu và timeline; thiếu End state; thoại không có trong SOUND; No background music; orbit trong phòng kín |
| E15 đến E25 | kiem_prompt | thiếu đuôi; shot 0 hoặc khung đóng băng; thiếu In frame; tọa độ camera hoặc ống kính; Materials sai chỗ; End state thiếu "(in motion)"; (E21 khối thoại ngắn hơn thời gian đọc: ver 23 đã gộp vào N03); hơn một chuyển động máy trong khối; quá số tham chiếu cho phép (50, chỉnh ở `assets/nguong.json`); REFERENCES thiếu mệnh đề; không đọc được "N shots joined by" |
| E27, B08 | kiem_prompt, kiem_bo_canh | **ver 24:** cảnh có cửa: thiếu chiều mở, ảnh phía sau cửa (chưa có, chưa duyệt), `@ảnh` hoặc câu "Beyond the open ..." |
| P01 đến P06 | kiem_vi_tri | **ver 24:** Spacing khác xy (P01), thiếu Spacing (P02), đổi hướng mặt không sự kiện (P03), thiếu cặp xa nhau (P04), nối clip lệch (P05), đuôi nhìn dọc trục hai người xa nhau (P06) |
| V01 đến V10 | kiem_vi_tri | **ver 25:** máy lật (V01), phía của vật neo (V02), câu View (V03), thứ tự trái phải (V04), hướng di chuyển (V05), nối clip cùng phía (V06), đuôi sao chép shot cuối (V07), 'table behind them' (V08), chồng lấn (V09), đường đi cắt vật (V10) |
| L08 | kiem_lean | **ver 28:** vật tháo được (Sổ đồ vật, có ảnh trong tab Ảnh) xuất hiện trong SHOTS hoặc khung cuối thì phải có dòng @ trong REFERENCES |
| A01 đến A03 | kiem_anh | **ver 28:** A01 ảnh nhân vật không chứa vật tháo được (từ khóa trong Sổ đồ vật loại DI_DONG hoặc DAO_CU); A02 màu hàng đúng trạng thái; A03 vật DI_DONG trong Sổ đồ vật có hàng ảnh |
| L10 | kiem_lean | **ver 30:** chữ trên hình: đặc tả có `text_on_screen` thì prompt lean có khối ON-SCREEN TEXT (giữa SHOTS và AUDIO) với đúng từng dòng `mã | vật | "chữ"`; không có chữ thì không có khối |
| L09 | kiem_lean | **ver 29:** dòng mở đầu lean không ghi 9:16 hay số giây; đặc tả có `lean.summary` (≤ 260 ký tự) và câu đó nằm trong dòng mở đầu |
| L01 đến L07, V11 | kiem_lean | **ver 26:** prompt lean (khối, độ dài ≤ 4.500, shot số nguyên, thoại đúng shot, dòng @, im lặng đuôi) và đoạn Khung cuối (V11) |
| B09 đến B11 | kiem_mat_bang | **ver 25:** mặt bằng nhà nhiều phòng: cửa hai đầu, chuyến đi, khối phong cách |
| D03, D05 | do_vi_tri.py | **ver 25 [thấp tin cậy]:** vị trí đo trên video khác dự đoán; không đo được |
| N04 | kiem_nhip | **ver 24:** câu thoại cuối xong muộn hơn (bắt đầu đuôi − 0,8 s) theo 2,8 từ/giây cộng 0,5 s trễ khởi đầu (ver 25) |
| D02 | do_giong.py | **ver 24:** video thật có tiếng trong giây cuối của đuôi (chạy sau khi có video) |
| N03 | kiem_nhip | shot có thoại ngắn hơn số từ ÷ 4,0 giây (N01, N02 đã bỏ ở ver 21; N04 dùng lại ở ver 24 với nghĩa mới, xem dòng N04) |
| K21 | kiem_noi_clip | shot 1 cùng trạm hoặc cùng cỡ với shot kể chuyện cuối clip trước; vị trí cuối clip trước lệch đầu clip sau quá 0,35 m (theo tab Đặc tả); người xuất hiện không nguồn; ảnh đầu không phải khung cuối clip trước |
| D01 | so_thoai | thoại hoặc chữ trên hình không nguyên văn, sai thứ tự, sai người nói; với `--complete`: dòng chưa đọc |
Từ khóa dễ bị nền tảng chặn không phải lỗi: `kiem_prompt.py` in thành dòng "Rủi ro từ khóa"; thêm `--ghi-rui-ro` (với `--xlsx`) để tự ghi vào cột Rủi ro còn mở.

20. **Vị trí và giọng (ver 24):** mọi shot nhiều người và đuôi có câu Spacing dựng từ xy (P01 đến P06); đuôi dùng trạm nhìn ngang; câu thoại cuối xong trước (bắt đầu đuôi − 0,8 s) và SOUND ghi đuôi im lặng (N04); cửa có sự kiện thì có ảnh phía sau cửa đã duyệt (B08, E27).
21. **Vị trí shot cuối (ver 25):** câu View và Spacing có phía cho mọi shot nhiều người và đuôi (V01 đến V10); đuôi cùng phía máy với shot cuối thấy nhóm; clip đã chạy và duyệt đóng băng (`"frozen": true`).
22. **Prompt lean (ver 26):** mặc định; thời lượng shot số nguyên; trạng thái đầu clip nằm trong dòng @KhungCuoi; đuôi mô tả bằng lời thường kèm "nobody behind it"; V11 kiểm.
23. **SHOTS không dùng @ (ver 27):** @ chỉ ở REFERENCES; shot ghi ảnh địa điểm bằng 'the location image X'; kiem_lean L07 kiểm.
24. **Cố định và tháo được (ver 28):** ảnh nhân vật chỉ có thứ không bị tháo hay cởi trong phim; thứ kịch bản cho tháo, cởi, đưa, đặt, nhặt hoặc làm rơi là đạo cụ có ảnh riêng, dòng @ riêng, dòng DI_DONG trong Sổ đồ vật (`anh.md` mục 1). `kiem_anh.py` A01 đến A03, `kiem_lean.py` L08 kiểm.
25. **Màu hàng ảnh (ver 28, luôn áp dụng):** xanh = Đã duyệt, hồng = Cần tạo lại hoặc Cần tạo mới, xám = Không dùng; tô cả hàng.
