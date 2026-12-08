# Camera: cỡ cảnh, góc máy, chuyển động, và cách đặt máy

Nguồn: ba bảng của skill dựng phim cũ (cỡ cảnh A.1, góc máy A.2, camera thường A.3) cộng flycam (A.4), đã sửa theo kết quả test: thêm cột "Dùng ở", đổi các chữ gây cảm giác chậm ("slow") thành "steady" hoặc "quick", bỏ cho phép ghép hai chuyển động bằng "with" (xem mục 3).

## Mục lục
1. Cỡ cảnh (A.1)
2. Góc máy (A.2)
3. Camera thường (A.3) và luật "một chuyển động mỗi khối"
4. Flycam (A.4)
5. Phòng kín và không gian mở: camera nào dùng ở đâu
6. Cách đặt máy cho từng shot (quy tắc rút từ các lần test)
7. Công cụ tính trái phải và nền sau lưng: `scripts/bo_cuc.py`

## 1. Cỡ cảnh (A.1)
| Cỡ cảnh | Prompt | Khung hình gồm | Dùng khi | Lưu ý với AI |
|---|---|---|---|---|
| Toàn cảnh rất rộng | Extreme wide shot | Cả địa điểm, người rất nhỏ | Giới thiệu địa danh, quy mô, nhân vật cô độc giữa không gian | Mặt người không giữ được; không đặt thoại |
| Toàn cảnh | Wide shot | Toàn bộ không gian cảnh, người thấy toàn thân | Mở cảnh, cho biết ai ở đâu, đám đông | Mặt dễ sai; dùng ngắn |
| Toàn thân | Full shot | Một người từ đầu đến chân | Dáng đứng, trang phục, bước vào, ngã xuống | Ghi rõ "head to toe" |
| Trung cảnh rộng | Medium wide shot | Từ đầu gối trở lên | Hai người tương tác có di chuyển, trao đồ vật | Hợp cảnh có hành động tay chân |
| Trung cảnh | Medium shot | Từ thắt lưng trở lên | Hành động có cử chỉ tay, đối thoại kèm động tác | Cỡ an toàn cho mặt và tay |
| Trung cận | Medium close-up | Từ ngực trở lên | Đối thoại, biểu cảm kèm cử chỉ nhỏ | Khẩu hình và mặt ổn định nhất |
| Cận mặt | Close-up | Khuôn mặt, có thể kèm tay | Biểu cảm thay đổi, phản ứng, câu thoại quan trọng | Bắt buộc khi cảm xúc là trọng tâm |
| Đặc tả | Extreme close-up | Một phần mặt (mắt, môi) | Khoảnh khắc nhận ra, sốc, giọt nước mắt | Ngắn 1–2 giây |
| Cận chi tiết | Insert | Một vật hoặc bàn tay | Đạo cụ quan trọng | Ghi kích thước và cách cầm |
| Hai người | Two-shot | Hai nhân vật cùng khung | Quan hệ, khoảng cách, trao đổi | Ghi rõ ai bên trái, ai bên phải |

## 2. Góc máy (A.2)
| Góc máy | Prompt | Đặt máy | Cảm giác tạo ra | Dùng khi |
|---|---|---|---|---|
| Ngang tầm mắt | Eye level | Ngang mắt nhân vật | Trung tính, gần gũi | Đối thoại thường, đời thường |
| Máy thấp | Low angle | Thấp hơn mắt, nhìn lên | Mạnh, uy quyền, đe dọa | Phản diện, người chiến thắng, quái vật, thần |
| Máy rất thấp | Worm's-eye view | Sát đất nhìn thẳng lên | Khổng lồ, choáng ngợp | Quái vật, tượng thần (tránh khi có vật dựng đứng trên người) |
| Máy cao | High angle | Cao hơn mắt, nhìn xuống | Nhỏ bé, yếu thế, bị dồn | Nạn nhân, trẻ em, người thua cuộc |
| Từ trên xuống | Overhead / Top-down | Thẳng trên đầu | Cô độc, định mệnh, bố cục hình học | Người ngã xuống, hàng quân |
| Góc nhìn nhân vật | POV | Đúng vị trí mắt nhân vật | Người xem nhập vai | Nhân vật thấy điều gây sốc |
| Qua vai | Over the shoulder | Sau vai A nhìn sang B | Đặt người xem vào cuộc đối thoại | Đối thoại giữa hai người |
| Chính diện | Frontal | Thẳng trước mặt | Đối mặt, căng thẳng | Thú nhận, đe dọa trực diện |
| 3/4 phía trước | Three-quarter front | Lệch 30–45 độ trước mặt | Tự nhiên, thấy rõ biểu cảm và chiều sâu | Mặc định cho cận mặt biểu cảm và cho thoại |
| Ngang hông | Profile / side view | Vuông góc với hướng nhìn | Khách quan, quan sát | Hai người đối diện, trao đồ vật |
| Sau lưng | From behind | Phía sau nhân vật | Bí ẩn, theo chân, cô độc | Đi vào không gian mới, rời đi |
| Góc nghiêng | Dutch angle | Nghiêng lệch chân trời | Bất an, mất cân bằng | Thế lực tà ác, choáng váng (dùng ít) |

## 3. Camera thường (A.3)
| Kiểu | Prompt | Dùng khi | Dùng ở |
|---|---|---|---|
| Đứng yên | Static | Chỉ khi thật cần: cận đạo cụ cần đọc chữ, khoảnh khắc lặng | Cả hai |
| Đẩy vào | Steady push-in / Dolly in | Dồn cảm xúc, nhận ra, sốc | Cả hai |
| Kéo ra | Steady pull-out / Dolly out | Lộ bối cảnh, cô độc | Cả hai |
| Lia | Pan | Quét không gian, chuyển ánh nhìn | Cả hai (lia nhỏ trong phòng kín) |
| Ngửa / chúc | Tilt up / down | Lộ chiều cao, theo người ngã | Cả hai |
| Trượt ngang | Truck | Đi song song nhân vật | Cả hai (trượt ngắn trong phòng kín) |
| Nâng / hạ | Pedestal up / down | Theo người đứng dậy, khuỵu xuống | Cả hai |
| Đi theo | Tracking / Follow | Di chuyển, truy đuổi, vật bay | Cả hai |
| **Follow shot (ver 31)** | `Handheld follow shot on X, keeping X centred as X <moves>, ending on <end point>` | **Bắt buộc cho shot có người di chuyển.** Ba kiểu: follow from behind (máy sau lưng), lead shot (máy đi lùi phía trước, thấy mặt), side follow / truck (máy song song). Luôn có "ending on <điểm kết>" (vật mốc hoặc bàn tay) | **Cả hai, kể cả phòng kín** (chỉ Orbit vẫn cấm) |
| Xoay quanh | Orbit / Arc | Khoảnh khắc trọng đại | **Chỉ không gian mở.** Phòng kín: đã thử hai lần, lỗi (phòng bị biến đổi khi máy đi qua nhiều tường) |
| Cần cẩu | Crane up / down | Mở, kết cảnh hoành tráng | Không gian mở; phòng kín chưa kiểm chứng |
| Zoom | Zoom in / out | Nhấn mạnh (dùng ít) | Cả hai |
| Dolly zoom | Dolly zoom | Sốc tâm lý | Cả hai (ít) |
| Cầm tay | Handheld | Hỗn loạn, chiến đấu | Cả hai |
| Chuyển nét | Rack focus | Chuyển chú ý giữa hai người | Cả hai |
| Góc nghiêng | Dutch angle | Bất an (dùng ít) | Cả hai |

**Luật một chuyển động mỗi khối (đã chốt).** Mỗi khối thời gian của timeline có đúng một chuyển động máy; chuyển động của chủ thể tách riêng khỏi chuyển động máy. Ngoại lệ duy nhất: một cụm flycam đã có tên trong A.4 (ví dụ "fly forward and descend") tính là một chuyển động. Các cụm ghép khác (ví dụ "push-in with handheld sway") không được tính là một. Máy cầm tay chỉ ghi chung một lần ở khối CAMERA ("handheld with moderate shake"), không tính là chuyển động của khối.

Chữ chỉ tốc độ: dùng "steady" (đều) hoặc "quick" (nhanh), không dùng "slow", "cinematic", "shallow depth of field" (gây cảm giác chậm, đã chốt).

## 4. Flycam (A.4)
| Kiểu | Prompt | Dùng khi | Dùng ở |
|---|---|---|---|
| Bay tới | Drone fly forward / Fly-through | Giới thiệu địa điểm | Không gian mở |
| Bay lùi | Drone pull-back | Kết cảnh, cho thấy quy mô | Không gian mở |
| Bay lên lộ cảnh | Drone rise / Reveal | Lộ thứ phía sau vật cản | Không gian mở |
| Hạ xuống | Drone descend | Từ toàn cảnh vào hành động | Không gian mở |
| Nhìn thẳng xuống | Top-down | Bố cục hình học | Không gian mở |
| Xoay quanh | Drone orbit | Công trình, khoảnh khắc lớn | Không gian mở |
| Bám theo | Drone tracking / Chase | Hành trình, truy đuổi | Không gian mở |
| Lướt ngang | Drone flyby | Lướt qua tường thành, đoàn quân | Không gian mở |
| Bay lên kéo ngửa | Drone rise and tilt up | Mở ra bầu trời | Không gian mở |
| Xoáy lên | Drone spiral up | Cao trào | Không gian mở |

Flycam và xoay quanh chưa được test ngoài trời trong video thật (đang thử).

## 5. Phòng kín và không gian mở
- **Phòng kín và trong nhà lớn:** mỗi shot nhìn về một hướng, máy chỉ di chuyển vừa phải (đẩy vào, kéo ra, trượt ngắn, lia nhỏ, ngửa chúc, cầm tay, đi theo). Muốn sang hướng khác thì **hard cut** sang shot mới. Không orbit, không flyby, không đi một quãng dài qua phòng (lỗi đã gặp: bàn trang điểm bị nhân đôi, máy xuyên đồ).
- **Không gian mở:** được dùng orbit, flycam, crane. Mỗi khối vẫn một chuyển động.
- Camera không bao giờ xuyên người, đồ, tường.

## 6. Cách đặt máy cho từng shot
Các điều dưới đây dùng để **lập kế hoạch** (tính trái phải, cái gì lọt vào khung bằng `bo_cuc.py`). Trong prompt chỉ ghi ảnh địa điểm của shot (mục 8), không ghi tọa độ, độ cao, hướng và ống kính của máy.
1. **Thoại mặc định là cận mặt người nói, góc 3/4 phía trước.** Thỉnh thoảng chuyển sang shot rộng hơn thấy nhiều người, nhưng phần lớn thoại là cận mặt. Mỗi câu thoại nằm trọn trong shot của người nói, và người khác khép môi.
2. **Máy đặt ở phía đối diện với hành động**, để không ai đi qua giữa máy và người nói. Lỗi đã gặp: máy cận Elena đặt cùng phía với Dante, vai Dante quét vào và che mặt cô. Mô tả người ở ngoài khung bằng "completely outside the frame; no body part, coat, sleeve or epaulette enters it". Ngoại lệ phải ghi rõ trong timeline (ví dụ nắm đấm vào từ mép trái).
3. **Chọn tường nằm sau lưng người nói một cách chủ động.** Ống kính cận làm đồ vật ở xa trông như sát lưng người nói (lỗi đã gặp: bàn trang điểm nằm sau lưng Luca). Ghi tường nào nằm sau, và không liệt kê đồ không được xuất hiện trong shot (điều cấm gom xuống NEGATIVES bằng từ chung).
4. **Trái phải trong khung đổi theo từng vị trí máy.** Tính bằng `scripts/bo_cuc.py`, ghi thứ tự trái đến phải của từng shot, hướng nhìn của người nói (nhìn về mép nào của khung), và mép nào một cú đấm hay bàn tay vào khung.
5. **Cỡ cảnh rộng ở phòng kín:** ưu tiên góc 45 độ từ một góc phòng (thấy hai tường, có chiều sâu), tránh máy đứng giữa phòng nhìn thẳng vào một tường (phẳng, như phông).
6. **Hai shot liền nhau** khác rõ cỡ cảnh hoặc lệch góc ít nhất 30 độ, nếu không sẽ thấy giật. Mỗi cú cắt là **cắt trên hành động**: hành động tiếp tục qua cú cắt, không có khoảng dừng, trạng thái cuối của shot trước là đang chuyển động.
7. **Số shot mỗi clip bám kịch bản** (ver 14 bỏ trần 5 shot; ver 17 bỏ cả K16). Clip nhiều shot dày và nhiều người trong khung làm prompt dài (tả hai tay mỗi người, trần 15.000 ký tự) và có thể làm nhân vật kém ổn định `[SUY LUẬN]`: khi quá dày thì tách clip chứ không bỏ shot của kịch bản. Tính cả shot phản ứng (`phan-ung.md` mục 3).
8. **Kết clip bằng đuôi tham chiếu** (người dùng chốt): mọi clip có clip sau cùng cảnh (kể cả clip cuối tập khi tập sau mở liền cùng cảnh) kết bằng **1 giây cuối** là shot wide cho thấy đủ người, vị trí, tư thế, đồ vật clip sau cần, dùng làm ảnh đầu cho clip sau; người dùng **cắt đoạn 1 giây này ở hậu kỳ**. Trừ khi mình chủ động dùng shot wide cuối như một cảnh phim bình thường (khi đó nó là shot kể chuyện, chịu mọi luật). Đuôi: 0,8 đến 1,2 giây, đặt **cùng trạm với ảnh đầu của chính clip đó** (giả thuyết), tĩnh, **không sự kiện truyện, không thoại** (diễn biến thật phải xong ở shot trước), chỉ chuyển động rất nhẹ (thở, lửa); `sinh_prompt.py` tự dựng đuôi từ END STATE (`tail` trong đặc tả); K15 kiểm. Clip cuối tập kiểu A: kết cận mặt, không đuôi (`ket-tap.md`).
9. **Nhân vật đi qua một ngưỡng (cổng, cửa, vạch)** mà hệ quả xảy ra phía sau họ (cổng đóng, cửa sập): **không đặt máy sau lưng nhân vật nhìn về ngưỡng**. Đặt máy ở phía bên kia ngưỡng nhìn lại, hoặc bên hông vuông góc với đường đi, để thấy cả lúc vượt ngưỡng lẫn hệ quả. Lỗi đã gặp (T1C01 phim Reverse): máy sau lưng Nora nhìn về cổng, Nora đứng ngoài cổng và cổng đóng trước mặt cô thay vì sau lưng. Cách sửa (máy trong cổng nhìn ra) chưa chạy lại, nên còn **đang thử**. Câu hỏi kiểm: máy có thấy cả hành động lẫn hệ quả của nó không?
10. **Ống kính:** cận mặt dùng tiêu cự dài (khoảng 85 mm), shot rộng dùng góc rộng (khoảng 24 mm), không dùng mắt cá. Không trộn mặt, bối cảnh rộng và cận chi tiết trong một shot.

11. **Chọn shot cho phản ứng** theo bảng trong `phan-ung.md` mục 2: phản ứng thân thể dùng trung cảnh rộng hoặc two-shot, nét mặt dùng cận mặt 3/4 push-in, sốc đột ngột dùng đặc tả 1 đến 2 giây, phản ứng với vật dùng insert rồi cận mặt.
12. **Nhịp (ver 21, không ngưỡng):** thoại giữ nguyên văn kịch bản, lời dài thì tách qua nhiều shot hoặc clip; số shot, độ dài shot, số cú cắt do kịch bản quyết (`nhip.md`); shot không quá 3,0 giây không có sự kiện (K05, K06); shot có thoại đủ dài để nói hết lời (N03).

## 7. `scripts/bo_cuc.py`
```
python scripts/bo_cuc.py --room "N=2.2,S=-6.8,W=-3.5,E=3.5" --cam "2.6,-3.2" --look "1.35,-2.1" \
  --lens 85 --people "Luca=-1.3,-2.2;Dante=0.2,-2.4;Elena=1.35,-2.1"
```
In ra: hướng nhìn, mỗi người ở trái hay phải (và có nằm trong khung hay không, theo tiêu cự), và **tường nào nằm sau chủ thể** cùng vị trí chạm tường. Dùng nó cho từng shot trước khi viết SPATIAL LOCK. Quy ước: x tăng về phía Đông, y tăng về phía Bắc, đơn vị mét.

## 8. Trong prompt: ghi ảnh địa điểm thay vì hướng nhìn (đang thử)
Người dùng thấy khi prompt ghi tọa độ camera, độ cao, hướng nhìn và ống kính, Dreamnia có thể bỏ qua hướng và vẽ sai chỗ (shot 4 T1C03 ra góc giường và monitor thay vì tường cửa). Khi đổi sang **chỉ ghi shot dùng ảnh địa điểm nào** (ví dụ "wide shot that uses the location image PhongBenhSau as the view of the room") thì ra đúng.
- Trong SPATIAL LOCK, mỗi shot ghi: cỡ cảnh, **ảnh địa điểm dùng làm góc nhìn**, vị trí trái phải của người và đồ trong khung, dòng `In frame:` (xem khung-prompt-video-day-du.md, bản đầy đủ nội bộ) và bỏ `NOT in this shot:`. **Không** ghi tọa độ camera, độ cao, hướng la bàn và ống kính.
- Chọn ảnh theo tường hoặc vùng mà shot nhìn vào: shot nhìn vào tường nào dùng ảnh tường đó; shot rộng chéo góc dùng ảnh góc; shot sát sàn dùng ảnh sát sàn; shot nhìn từ cửa vào dùng ảnh cửa. Cận mặt: ghi ảnh dùng làm nền xa.
- Timeline ghi chuyển động máy không kèm hướng la bàn ("steady push-in", không "push-in north-west").
- Tọa độ camera và `bo_cuc.py` vẫn dùng khi **lập kế hoạch** để biết trái phải và cái gì lọt vào khung, nhưng không đưa vào prompt.
- Mới thử ở một shot; chưa kiểm cho cận mặt và shot chèn. Cập nhật mục này theo kết quả chạy. `kiem_prompt.py` báo lỗi E18 khi còn tọa độ camera hoặc ống kính, K09 khi còn hướng nhìn la bàn.


## 9. Trạm máy
**Trạm máy** của một shot là **ảnh địa điểm dùng làm góc nhìn** (ví dụ `SanhChinhTrai`). Mỗi địa điểm có bảng trạm trong `Thông tin cố định` (nhóm `Trạm máy <Địa điểm>`, lệnh `set-stations`): tọa độ máy, điểm nhìn, chiều cao, mô tả nội dung ảnh. **Hướng máy chỉ để tính** (`tram_may.py`, `bo_cuc.py`); prompt chỉ có tên ảnh địa điểm, cỡ cảnh và bên của khung (`screen-left|center|right`). Mô tả ảnh trong REFERENCES lấy từ trường `mo_ta` (chỉ nội dung nhìn thấy trong ảnh). Mẫu bảng trạm: `assets/tram_mau_SanhChinh.json`.
**Ver 17 bỏ xoay trạm bắt buộc (G01).** Chọn trạm theo cảnh: đổi góc khi người xem cần thấy đúng thứ cần thấy, không xoay chỉ để đổi. Còn ba ràng buộc: shot 1 của clip nối khác shot kể chuyện cuối clip trước cả trạm lẫn cỡ cảnh (`kiem_noi_clip.py`); không chọn trạm làm hai người thẳng hàng với máy mà che nhau; đuôi tham chiếu cùng trạm với ảnh đầu của clip.
**Hình học:** hai người thẳng hàng với máy thì người gần máy che người xa; `tram_may.py` báo cặp thẳng hàng (khoảng ngang dưới 0,25 m). Chọn trạm nhìn ngang hông cho hai người đứng dọc theo một trục, hoặc đổi tư thế (người quỳ hay ngồi che ít hơn).
**Chọn góc theo quyền lực (mặc định):** kịch bản ghi `gia_tri: quyen_luc=TANG|GIAM` mỗi cảnh. Người lên thế: máy thấp (low angle); người bị dồn: máy cao (high angle); trao đổi: ngang tầm mắt hoặc qua vai. Ghi đè được, nêu lý do ở cột Phản biện.
**Khi đổi trạm:** bên trái phải của người và tay đổi theo (quy tắc 180 độ); `tram_may.py --station ... --people "Tên=x,y:hướng"` hoặc `sinh_prompt.py` (tính từ tọa độ và hướng mặt) cho bên mới. Khi tay đang chạm kéo dài qua một cú cắt, giữ cùng trạm hoặc cùng họ bố cục với ảnh đầu.
**Clip nối bằng ảnh đầu:** shot 1 khác khung cuối clip trước ở **cả trạm lẫn cỡ cảnh** (`khung-prompt-video.md` mục 4; `kiem_noi_clip.py`). Không còn ngoại lệ "giữ họ bố cục"; rủi ro đổi bên tay xử lý bằng cách ghi LEFT hand, RIGHT hand và cạnh khung (K03).

## Ver 33
Mặc định chuyển động và hình học: xem `v33-camera-hinh-hoc.md` (mỗi shot có chuyển động; mặc định slow push-in ending on; không la bàn).
