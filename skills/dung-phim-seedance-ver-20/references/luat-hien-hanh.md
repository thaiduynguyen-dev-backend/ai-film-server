# Luật hiện hành của skill dựng phim (ver 20)

Mọi mức kiểm đều là **ERROR hoặc ĐẠT**: không còn WARN hay INFO. Điều đáng ghi mà chưa chắc là lỗi (từ khóa dễ bị chặn, chỗ kịch bản mơ hồ) ghi vào cột "Rủi ro còn mở" và "Mức rủi ro". Chi tiết: `khung-hinh.md`, `camera.md`, `khung-prompt-video.md` mục 5, `nhip.md`, `dien-xuat.md`.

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
16. **Nhịp short drama** (`nhip.md`): mật độ thoại, câu đầu sớm, shot thoại không quá dài, có máy quick (N01 đến N04).
17. Không có luật nội dung chặn trước (chạm người, tuổi, từ nhạy cảm): viết đúng kịch bản, bị chặn mới dùng bản nhẹ (`kiem-duyet.md`).
18. **Bối cảnh theo biến thể (ver 18):** mỗi clip dùng ảnh của đúng một biến thể trong Sổ bối cảnh, Lighting chép nguyên văn từ biến thể (B01, B05); đổi biến thể giữa hai clip liền nhau chỉ khi biến thể sau khai Chuyển từ và clip diễn sự kiện chuyển (B06); trạng thái vật liền clip khớp (B07). Chi tiết: `bo-canh.md`.
19. **Hình học bối cảnh (ver 18):** hành động cần chỗ đứng phải có mặt tiếp cận trong Sổ đồ vật (B02); người không đứng trong vùng cấm hay ở mặt không tiếp cận (B03); vật duy nhất không bị đặt sai chỗ hay nhân đôi (B04); prompt có khối LAYOUT LOCK (quan hệ, không tọa độ) khi sinh bằng `sinh_prompt.py` với `bien_the`.
20. **Truy vết kịch bản (ver 18):** Điểm mơ hồ đã trả lời trước khi viết prompt cảnh (T06); mọi beat hành động có shot chứa từ khóa, đúng thứ tự (T01); mọi vật có nguồn, chi tiết đề xuất phải được duyệt, không cầm vật ngoài sổ (T02); trang phục bắt buộc có, đồ cấm không có (T05); số liệu khớp (T03); vào ra đúng dòng (T04); sau khi chạy có Phiếu đối chiếu từng dòng (T07).
21. **Ưu tiên khi mâu thuẫn:** sự kiện và hành động theo kịch bản; hình dáng và bố cục theo ảnh đã duyệt; hai bên mâu thuẫn nhau thì hỏi người dùng.

21. **Nhân quả (ver 20):** không có gì tự xuất hiện, tự đổi chỗ, tự đổi trạng thái hay tự biến mất; mỗi thay đổi là một dòng Sổ trạng thái có tác nhân, nguyên nhân, nguồn, và từ khóa EN có trong đoạn Shot hoặc khối TIMELINE của prompt (C01 đến C12). `[GIẢ THUYẾT]` đến khi có video đối chiếu.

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
| K13, K14 | sinh_prompt | diễn lại sự kiện đã xảy ra; trạng thái đổi giữa hai shot mà không có sự kiện `moves` |
| K18 | sinh_prompt | đuôi đổi hoặc thêm trạng thái mà không có sự kiện; người chưa từng có trạng thái đủ tay mà không khai `add` |
| K20 | sinh_prompt | vị trí thiếu `nguon` hoặc mã dòng không có trong tab Kịch bản tách |
| B01 (spec) | sinh_prompt | file có Sổ bối cảnh mà spec thiếu `bien_the` hoặc `bien_the` không có trong sổ |
| E01 | kiem_prompt | dài hơn 14.500 ký tự (giới hạn cứng 15.000) |
| E02 đến E14 | kiem_prompt | từ cấm kỹ thuật; luật @; thiếu khối; dòng Lighting; dòng mở đầu và timeline; thiếu End state; thoại không có trong SOUND; No background music; orbit trong phòng kín |
| E15 đến E25 | kiem_prompt | thiếu đuôi; shot 0 hoặc khung đóng băng; thiếu In frame; tọa độ camera hoặc ống kính; Materials sai chỗ; End state thiếu "(in motion)"; khối thoại ngắn hơn thời gian đọc; hơn một chuyển động máy trong khối; quá 50 tham chiếu; REFERENCES thiếu mệnh đề; không đọc được "N shots joined by" |
| N01 đến N04 | kiem_nhip | mật độ thoại thưa; câu đầu muộn; shot thoại quá dài; không có máy quick hoặc handheld |
| (không mã) | kiem_noi_clip | shot 1 cùng trạm hoặc cùng cỡ với shot kể chuyện cuối clip trước; vị trí cuối clip trước lệch đầu clip sau quá 0,35 m (theo tab Đặc tả); người xuất hiện không nguồn; ảnh đầu không phải khung cuối clip trước |
| (không mã) | so_thoai | thoại hoặc chữ trên hình không nguyên văn, sai thứ tự, sai người nói; với `--complete`: dòng chưa đọc |
Từ khóa dễ bị nền tảng chặn không phải lỗi: `kiem_prompt.py` in thành dòng "Rủi ro từ khóa" để ghi vào cột Mức rủi ro.
