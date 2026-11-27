# Kịch bản chi tiết một tập (định dạng KB-TAP v1)

## Mục lục
1. Định dạng tệp (thẻ, trường, ví dụ)
2. Đếm đơn vị và quy tắc thoại
3. Beat: viết thế nào để người dựng chia clip được
4. Khối khởi tạo và khối thoát, Prop Lock hai tay, vị trí
5. Phản ứng, hồi tưởng, voice-over
6. Thoại tiếng Anh Mỹ
7. Cảnh có giá trị thay đổi, mã chức năng lời thoại
8. Chống câu độn và cụm sáo
9. Viết dễ dựng: bảng cách viết dễ lỗi và cách thay

Mẫu hoàn chỉnh: `assets/mau_tap.md` (qua `kiem_tap.py` 0 lỗi). Đọc nó trước khi viết tập đầu tiên.

## 1. Định dạng tệp
Tệp `.md` UTF-8, mỗi dòng thẻ riêng. Thứ tự: tiêu đề, `[META]`, `[KHOI_TAO]`, một hoặc hai `[CANH]` xen các `[B1]...`, `[THOAT]`, rồi các phần cập nhật (`[SU_KIEN]`, `[BI_MAT_SAU_TAP]`, `[MAM]`, `[TAI_SAN_MOI]`).

```
=== TẬP 2: Tiêu đề ===
[META]
du_an: Reverse
ngon_ngu_thoai: EN                 (EN hoặc VI)
muc_nhay_cam: VUA                  (NHE hoặc VUA)
loai_tap: 04                       (01 đến 12)
cau_treo: TOI_HAU_THU              (6 loại, xem kich-ban-tong.md)
kieu_ket: DONG_BANG_TOI_HAU_THU    (DONG_BANG_HANH_DONG hoặc DONG_BANG_TOI_HAU_THU)
kieu_mo_tap_sau: LIEN_MACH         (LIEN_MACH, CUT hoặc HET)
diem_noi: <trạng thái cuối tập mà tập sau cần>
cao_trao_dau_tap_sau: <ba giây đầu tập sau làm gì>
cho_phep_cham: <chỉ mức VUA: các cách chạm đã có tiền lệ, cách nhau dấu ;>
chu_ngoai_le: <đạo cụ được phép có chữ, cách nhau dấu ;>
thiet_bi_y_te: <bỏ trống, hoặc "cho phep" nếu dự án đã chốt>
cau_hoi_mo: <chỉ tập ngưỡng paywall>
tai_san_moi: <danh sách hoặc "khong">
gia_dinh: <"khong" hoặc liệt kê mọi điều khối khởi tạo dựa vào mà CHƯA xác nhận từ video; nếu khác "khong" thì E23 chặn>
[/META]

[KHOI_TAO]
chung:
  dia_diem: SanhChinh
  thoi_gian: ...
  do_vat: ...            (vật trong cảnh)
  am_thanh: ...
  nguon_sang: ...
Nora:
  xy: 0,-0.3             (mét, hệ tọa độ của địa điểm; dấu chấm cho số lẻ)
  vi_tri: ...
  tu_the: ...
  tay_trai: - ; mô tả    (phần trước dấu ; là mã máy: "-" là tay rỗng, hoặc tên vật CamelCase, hoặc "->Ten" nếu đang giữ người)
  tay_phai: ...
  hien_dien: TRONG                 (hoặc: NGOAI ; ở đâu và vì sao, ví dụ sau cửa đôi phía Nam, cửa đóng; mặc định TRONG)
  khoang_cach: Damian 0.4, Baker 4.17
  trang_phuc: VayCuoiRach
  thuong_tich: ...

[CANH] T2-C1
dia_diem: SanhChinh
thoi_gian: ...
nhan_vat: Nora, Damian, Baker
do_vat: ManhLyVo; XeLan
muc_tieu: ...
tro_ngai: ...
gia_tri: quyen_luc=TANG; thong_tin=TANG; quan_he=GIAM; nguon_luc=KHONG_DOI
cau_noi: NHUNG ... (hoặc VI_VAY ...)

[B1]
<các dòng hành động tiếng Việt>
Damian [THOAI_THU_THACH]:
"Brave words from a bought bride."
(Brave(1) words(2) from(3) a(4) bought(5) bride(6)) -> 6
<dòng hành động xen giữa>
tay: Nora(T=-,P=-) Damian(T=-,P=-)
vi_tri: Nora(0,-0.3) Damian(0,0.1)

[THOAT]
(cùng cấu trúc với [KHOI_TAO])

[SU_KIEN]
- id: T2-E1 | tac_nhan: Nora | hanh_dong: ... | nhan: T1-E9 | qua: ... | rescued_by: SELF
[BI_MAT_SAU_TAP]
- S-01 (tên bí mật): ai biết đến đâu
[MAM]
- id: P-01 | loai: gieo | mo_ta: ... | thu: T10
- id: P-02 | loai: thu | mo_ta: ...
[TAI_SAN_MOI]
- TenAsset: mô tả, có làm ảnh hay không
```
- Nhân vật vào hoặc ra khỏi phòng: dòng `vao: Baker (cửa đôi phía Nam)` hoặc `ra: Baker (cửa đôi phía Nam)` trong beat xảy ra việc đó; nhân vật `hien_dien: NGOAI` ở khối khởi tạo phải có `vao:` trước lần đầu hành động hay nói (E21); nhân vật đã `ra:` không được hành động lại nếu chưa `vao:` (E22). Khối thoát ghi đúng trạng thái hiện diện cuối tập.
- Mỗi beat **kết thúc** bằng `tay:` và `vi_tri:` cho các nhân vật có thay đổi (script giữ trạng thái; nhân vật không nhắc thì coi như không đổi).
- Dòng thoại đúng 3 dòng: dòng người nói và mã, dòng lời trong dấu nháy kép, dòng đánh số. Mã gồm 8 mã chức năng hoặc `VO`. Thêm `|GAP` sau mã nếu là thoại khẩn cấp (trần nhỏ hơn).
- Không dùng ngôn ngữ máy quay. Không ghi thời lượng đoạn.

## 2. Đếm đơn vị và quy tắc thoại
- **Tách theo khoảng trắng**, bỏ dấu câu rời. Từ có gạch nối và rút gọn (don't, I'll, forty-two) tính **1**. Định danh CamelCase (BatLuaHuyetLong, C-02) tính 1. Cụm số kèm đơn vị đo ("0.8 m") tính **2** (số và đơn vị). Không được thay cụm chữ thường bằng định danh để giảm số đếm.
- **Trần lượt thoại**: tiếng Anh 12 từ (khẩn cấp 6); tiếng Việt 14 âm tiết (khẩn cấp 7); voice-over 8 từ hoặc 10 âm tiết, tối đa 1 mỗi tập. Mỗi lượt thoại phải **đổi quyền lực hoặc thông tin**; cấm thoại xã giao.
- Danh sách đánh số phải **chép đúng từng chữ** của câu; số sau `->` bằng số cuối. Script E03 so từng từ.
- **Ping-pong:** tối đa 2 khối thoại liên tiếp; giữa chúng phải có dòng hành động riêng.
- **Độ dài tập do cốt truyện quyết định.** Script chỉ đếm đơn vị, không ước lượng giây (ver 7: chưa có số đo thật; hiệu chỉnh sau khi có video); không so với dải nào trừ khi người dùng tự đặt mục tiêu. Thiếu nội dung thì thêm **tình tiết có thông tin mới**, không thêm câu tả cho đủ.

## 3. Beat: viết thế nào để người dựng chia clip được
Beat là đơn vị hành động nhỏ nhất làm đổi một trạng thái nhân quả giữa nhân vật hoặc giữa nhân vật với môi trường: tác nhân, việc làm, **phản ứng nhìn thấy được** của đối phương, trạng thái cuối. Người dựng chia nhiều beat liền kề (cùng một chuỗi nhân quả) vào một clip 4 đến 15 giây; một tập thường 4 đến 8 beat; nhiều hơn 12 beat script cảnh báo. `[SUY LUẬN]` về số beat mỗi clip.
- Một beat một chuỗi nhân quả; không nhét hai việc không liên quan.
- Tối đa **2 nhân vật "chủ động"** mỗi beat. "Chủ động" = **đổi vị trí** (hơn 0,35 m), **đổi vật** trong tay, vào hoặc ra khỏi phòng. Body language nhỏ (đổi trọng tâm, nhịp thở, gõ ngón tay, chỉnh áo) **không tính**: các nhân vật còn lại vẫn phải có body language như vậy, không chỉ đứng yên. Script `kiem_tap.py` cảnh báo W13 khi vượt.
- Beat nhiều rủi ro khi dựng: thao tác tinh vi của bàn tay (cầm hai vật, đồ nhỏ), nhiều người cùng cử động, hai người trao đổi vật. Cách xử lý: tách thành beat nhỏ (A đặt vật xuống; B bước tới; A rời xa; B nhấc lên).
- Beat cuối tập phải **cho thấy đủ** những gì tập sau cần (xem ĐIỂM NỐI) và là diễn biến thật, không phải động tác chờ (skill dựng thêm đuôi tham chiếu 1 giây ở cuối clip để làm ảnh đầu cho clip sau; đuôi bị cắt ở hậu kỳ, nên diễn biến thật phải nằm ở beat này, không nằm ở đuôi).

## 4. Khối khởi tạo và khối thoát, Prop Lock hai tay, vị trí
- **Liền mạch:** khối khởi tạo tập N+1 giống **từng ký tự** khối thoát tập N (E13). **CUT:** khối khởi tạo mới, ghi giờ nhảy.
- Prop Lock theo từng beat bằng dòng `tay:`; mỗi nhân vật hai tay, mỗi tay một vật. Muốn cầm vật mới thì tay đó phải rỗng ở một trạng thái trước đó (đặt xuống, cất túi) (E10). Vật trong tay phải có trong `do_vat` của cảnh hoặc danh mục đạo cụ.
- Vị trí bằng tọa độ mét theo hệ của địa điểm trong gói sản xuất. Bước chuẩn **0,7 m**. Dịch chuyển lớn hơn 0,35 m trong một beat phải có bước đi trong hành động; "một bước" cho phép tối đa 0,95 m (E12, W12). Khoảng cách khai trong `khoang_cach` phải khớp tọa độ (sai số 0,15 m).
- Tầm với: nhân vật chạm vật hoặc người khi khoảng cách tới vật ≤ 0,7 m; xa hơn thì thêm bước.
- Vật đóng khung cuối: khung cuối phải thấy người, tay, đạo cụ then chốt và nguồn sáng.

## 5. Phản ứng, hồi tưởng, voice-over
- Mọi hành động tác động lên chủ thể khác (chỉ tay, ép, ném đồ gần, ra lệnh) phải có **phản ứng nhìn thấy được** của chủ thể đó trong cùng beat hoặc beat sau. Bốn kênh: cơ thể (lùi nửa bước, cứng vai), ánh nhìn (khóa vào đồ vật, hạ mi), hành vi với đồ vật (siết quai túi, đặt bút nằm ngang), giọng (hạ tông, ngừng giữa câu). W10 cảnh báo.
- **Hồi tưởng:** tối đa một lần mỗi tập, tối đa 5 giây, đánh dấu `[KÝ ỨC]` và `[HIỆN TẠI]`; khác biệt chỉ bằng thứ nhìn thấy trong cảnh (ánh lửa đỏ cam, khói, đồ cũ hơn, đạo cụ mỏ neo), không thuật ngữ cắt hoặc chỉnh màu, không trẻ em trong lửa. Cảnh cũ phải có thật.
- **Voice-over:** tối đa 1 mỗi tập, 8 từ hoặc 10 âm tiết, nét mặt tĩnh.

## 6. Thoại tiếng Anh Mỹ
Câu **ngắn, mệnh lệnh đi trước, từ hành động**; rút gọn (I'll, don't) và tính 1 từ; từ vựng quyền lực và tiền (seal, audit, breach, forfeit, void, settle, release, cover, coverage, estate, payout, deadline); tránh vòng vo, từ đệm, "I want you to know that". Mỗi câu đổi quyền lực hoặc thông tin. Ví dụ yếu và mạnh: "If you do not sign this paper today we will take your store." (13 từ) → "Sign the foreclosure, or lose the shop." (7). "Could you please let me work here to pay my brother's bills?" → "My labor clears the debt. Take it or not." Gọi người bằng tên và danh xưng nhất quán một lần cho cả phim (ví dụ "Mr. Vance", "Mrs. Vance"). Thoại có từ đe dọa mạng sống, thiết bị duy trì sự sống, lời lăng mạ nặng: tránh (E09). Dùng từ thanh toán, bảo hiểm, hợp đồng, hạn chót thay cho đe dọa thân thể.

## 7. Cảnh có giá trị thay đổi, mã chức năng lời thoại
Mỗi cảnh (`[CANH]`) có: `muc_tieu`, `tro_ngai`, lựa chọn nhìn thấy được (trong beat), `gia_tri` đổi ít nhất một trong bốn trục (TANG, GIAM, KHONG_DOI), thông tin mới, `cau_noi` (VI_VAY hoặc NHUNG). Bài kiểm "bỏ cảnh này thì sao".
**Tám mã chức năng:** `THOAI_EP` (ép đối phương), `THOAI_MAC_CA` (điều kiện trao đổi hai chiều), `THOAI_TIET_LO` (tung thông tin mới có chủ đích), `THOAI_LAC_HUONG`, `THOAI_THU_THACH` (câu hỏi dồn ép, thử gan), `THOAI_TU_CHOI` (bác bỏ dứt khoát), `THOAI_DE_DOA_TAI_CHINH` (đòn nợ, hợp đồng, tài sản), `THOAI_GIAO_DICH` (chốt thỏa thuận). Gán đúng loại: "Bắt quả tang!" là ép, không phải đe dọa tài chính; lệnh "gọi người đối chất" là ép, không phải thử thách; tối hậu thư là hai lựa chọn nhìn thấy được.

## 8. Chống câu độn và cụm sáo
Câu độn là câu không đổi trạng thái, thông tin, quyền lực hay phản ứng: "ánh đèn quét qua kệ", "giày dẫm lạo xạo", "hai vai hạ thấp ghìm lực", "không khí ngưng đọng", "tim đập thình thịch", "ánh mắt lạnh băng", "hít sâu một hơi". Xóa. W19 bắt cụm quen thuộc; bắt không hết nên phải tự đọc. Khi tập ngắn: để ngắn.

## 9c. Sự kiện đổi trạng thái chỉ diễn một lần
Mỗi sự kiện đổi trạng thái (tay rời cằm, đứng dậy, cầm hay buông vật) xảy ra **đúng một lần** trong chuỗi beat; các beat sau kế thừa trạng thái mới và ghi trong `tay:` và `vi_tri:`, không diễn lại. Khi dựng, skill dựng cắt beat thành shot và cũng giữ nguyên tắc này (kiểm K13 phía dựng); kịch bản ghi trạng thái cuối beat đủ rõ để dựng kế thừa.

## 9a. Cảnh đối đầu: mật độ thoại và nhịp đòn đỡ
Cảnh đối đầu đọc nhanh nhờ thoại, không nhờ hành động dài. Cấu trúc gợi ý cho một cảnh: **đòn** (một bên ép hoặc khiêu khích) → **đỡ** (bên kia bắt lỗi từ ngữ hoặc hỏi lại để đổi thế) → **phản đòn** (đưa điều kiện, đổi chác) → chốt hoặc đẩy sang một đòn mới. Mỗi lượt vẫn dưới 12 từ, vẫn đổi quyền lực hoặc thông tin, ping-pong tối đa 2 khối liên tiếp có hành động xen giữa. Mật độ tham khảo `[SUY LUẬN]`: 40% đến 45% thời lượng có thoại ở cảnh đối đầu; nếu beat có từ 2 nhân vật trở lên mà hơn 60 đơn vị hành động và không có lượt thoại, `kiem_tap.py` cảnh báo W16. Người thứ ba (quản gia, nhân chứng) có thể xen lượt ngắn làm nhịp đếm ngược hoặc áp lực.

## 9b. Diễn xuất toàn thân (dòng `dien:`)
Shot wide cần thấy cả cơ thể làm việc, không chỉ đứng và nhìn. Mỗi nhân vật có mặt trong beat có ít nhất **một** hành động, một lượt thoại, hoặc một dòng `dien:` mô tả body language: `dien: Nora: dồn trọng tâm lên mũi chân, lòng bàn tay trái siết gấu váy | Damian: ngón cái găng gõ một nhịp lên tay vịn`. Lấy từ bảng `dien_xuat` của nhân vật trong trạng thái (tư thế, trọng tâm, nhịp, hành động quen tay, thế thượng, thế hạ); thế thượng và thế hạ đổi theo `gia_tri` của cảnh. W15 báo khi nhân vật có mặt mà không có gì.

## 9. Viết dễ dựng (cách cũ và cách mới)
| Tình huống | Cách viết dễ lỗi | Cách viết thay |
|---|---|---|
| Trao đổi đồ vật hai người | "A giật lấy chìa khóa từ tay B" | beat 1: B đặt chìa khóa xuống mặt bàn; beat 2: B lùi nửa bước; beat 3: A bước tới, nhấc chìa lên |
| Nét mặt đổi dồn dập | "sợ hãi rồi giận dữ rồi bật cười cay đắng" | tách hai phản ứng cơ thể: "khựng, đồng tử co" rồi "hạ cằm, khóe môi nhếch" |
| Nhiều người chuyển động | "ba người cùng lao vào cửa tranh giành" | một người đi qua cửa; hai người đứng áp tường |
| Đạo cụ nhỏ | "rút chiếc USB siêu nhỏ kẹp trong kẽ móng tay" | đạo cụ to hơn gắn trên móc khóa kim loại, lấy từ túi áo ra |
| Chữ trên giấy | "đọc dòng chữ trên hợp đồng" | nhận diện bằng màu bìa, dấu đỏ hình elip, mép giấy; số tiền nói qua thoại |
| Va chạm | "tát vào má" | ném vật xuống sàn sát chân, đóng sập cửa, chắn bằng vị trí đứng |

Nên mô tả một nguồn sáng vật lý cố định trong cảnh (ánh lửa, đèn bàn) để người dựng giữ màu da nhất quán giữa các clip `[SUY LUẬN]`. Âm thanh va chạm viết thành dòng hành động riêng, không lồng trong thoại.
