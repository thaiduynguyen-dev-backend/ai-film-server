# Skill làm phim Seedance, đọc từ đây

> **Cập nhật:** skill dựng phim đang dùng là **ver 35** (`dung-phim-seedance-ver-35`), tool nhập file xlsx do skill này xuất. Skill dựng phim ver 9 và ver 20 đã gỡ khỏi thư mục này; file `.skill` gốc vẫn còn ở thư mục gốc dự án nếu cần khôi phục (cài lại bằng nút "Thêm skill"). `kich-ban-seedance-ver-9` (skill viết kịch bản) vẫn giữ nguyên. Phần mô tả bên dưới viết cho bản v9 cũ, chỉ còn đúng về nguyên tắc chung.

Hai thư mục này là nội dung đã giải nén từ `kich-ban-seedance-ver-9.skill` và `dung-phim-seedance-ver-9.skill`. Toàn bộ là file `.md`, `.json`, `.py` thường, mở bằng editor là đọc được. Hai file `.skill` gốc vẫn còn ở thư mục ngoài.

## Hiểu nhanh trong 1 phút

Có hai "người" làm việc nối tiếp nhau, dùng chung **một file xlsx**:

```
 SKILL KỊCH BẢN                          SKILL DỰNG PHIM
 viết kịch bản tập N  ───────────────►  làm ảnh, giọng, prompt video,
                                         chạy clip trên Dreamnia
        ▲                                        │
        │                                        ▼
        └────────  Sổ chuẩn + Yêu cầu  ◄──── xem video thật,
                   kịch bản tập N+1             ghi chỗ khác kịch bản
```

- **Kịch bản** chỉ viết kịch bản. Không viết prompt ảnh hay video.
- **Dựng phim** chỉ nhập, kiểm và dựng. Không viết lại kịch bản.
- Quy tắc xuyên suốt: **video thật thắng kịch bản**. Chỗ video khác kịch bản được ghi vào Sổ chuẩn, tập sau viết theo video thật.
- Mỗi bước có một **cổng duyệt** của người. Chỗ mơ hồ thì liệt kê thành danh sách CẦN XÁC NHẬN, không tự bịa.

## Bắt đầu đọc từ đâu

1. `kich-ban-seedance-ver-9/SKILL.md` rồi `dung-phim-seedance-ver-9/SKILL.md`. Đây là phần chính, mô tả quy trình từng bước.
2. `references/giao-thuc-2-skill.md` (có ở cả hai thư mục, nội dung giống hệt nhau): cách hai skill trao đổi qua xlsx.
3. Chỉ đọc các file `references/` khác khi cần, theo bảng bên dưới.

## Thuật ngữ

| Từ | Nghĩa |
|---|---|
| **Clip** | Một lần gọi API, dài 4 đến 15 giây, tối đa 5 shot. Tên dạng `T1C03` (tập 1, clip 3). |
| **Shot** | Một đoạn bên trong clip (có cỡ cảnh, góc máy). Nằm trong prompt, không phải đơn vị gọi API. |
| **KB-TAP v1** | Định dạng một tập kịch bản: beat, thoại tối đa 12 từ, khối khởi tạo, khối thoát, ĐIỂM NỐI. |
| **Khối khởi tạo / khối thoát** | Trạng thái từng nhân vật ở đầu và cuối tập (vị trí, tay trái, tay phải, trong hay ngoài phòng). |
| **ĐIỂM NỐI** | Những gì khung cuối của tập phải cho thấy. Quyết định clip cuối tập kết kiểu A hay B. |
| **Kiểu kết A / B** | A: kết bằng cận mặt. B: cận mặt rồi góc rộng thấy đủ người và vật tập sau cần. |
| **Khung cuối thật** | Khung hình cuối của video đã dựng (không phải kế hoạch). Là nguồn duy nhất cho trạng thái cuối clip. |
| **Sổ chuẩn** | Bảng ghi chỗ video khác kịch bản gốc, kèm khung cuối thật. |
| **Trạm máy** | Ảnh địa điểm dùng làm góc nhìn cho một shot (ví dụ `SanhChinhTrai`). |
| **Đuôi tham chiếu** (mới ở v9) | 1 giây cuối của clip có clip nối sau: góc rộng, tĩnh, không sự kiện, bị cắt ở hậu kỳ. Tính vào giới hạn 5 shot. |
| **Mã E / W / K** | E: lỗi phải sửa (kịch bản). W: cảnh báo, đọc rồi quyết. K: mã kiểm khung hình. |
| **Độ tin cậy** | Mỗi quy tắc gắn nhãn: *đã chạy được* (qua Dreamnia thật), *đang thử*, hoặc *chưa kiểm chứng*. |

---

## `kich-ban-seedance-ver-9/` (viết kịch bản)

| File | Chứa gì |
|---|---|
| `SKILL.md` | Quy trình 7 bước (khởi động, premise, kịch bản cả phim, gói sản xuất, viết tập, sau khi dựng, bàn giao) và các quy ước đã chốt |
| `references/luong-lam-viec.md` | Khởi động dự án, các cổng duyệt, cách hỏi người dùng |
| `references/kich-ban-tong.md` | Premise, chia khối, ma trận bí mật, bản đồ tập, câu treo, sổ mầm |
| `references/nhan-qua.md` | Kiểm tra nhân quả, gieo mầm, cú đảo ngược, phiếu thay đổi 4 cấp |
| `references/tap-chi-tiet.md` | Định dạng một tập: beat, thoại, hồi tưởng, phản ứng |
| `references/kiem-duyet-va-san-xuat.md` | Mức nhạy cảm, từ cấm, chữ trên hình, ràng buộc khi làm bằng AI |
| `references/giao-thuc-2-skill.md` | Giao tiếp với skill dựng phim (tên tab, kiểu kết A/B, Sổ chuẩn) |
| `references/nhan-vat-au-my.md` | Cách đặt tên, dấu hiệu nhận dạng, giọng, thói quen nhân vật |
| `references/phap-ly-tai-chinh.md` | Cơ chế pháp lý và tài chính dùng cho cốt truyện |
| `references/loi-da-gap.md` | Lỗi AI hay mắc khi viết kịch bản, và cách ngăn |
| `assets/mau_tap.md` | Mẫu một tập chuẩn |
| `assets/mau_state.json` | Mẫu file trạng thái dự án |
| `scripts/kiem_tap.py` | Kiểm một tập (mã E / W) |
| `scripts/kiem_ban_do.py` | Kiểm cả phim: khối, bí mật, mầm, bản đồ tập |
| `scripts/state_tool.py`, `state_injection.py` | Tạo, sửa trạng thái trong xlsx; gói trạng thái để viết tập kế |
| `scripts/chia_khoi.py`, `kb_lib.py` | Chia khối paywall; thư viện dùng chung |
| `tests/` | Ca thử cho các script |

## `dung-phim-seedance-ver-9/` (dựng phim)

| File | Chứa gì |
|---|---|
| `SKILL.md` | Quy trình 8 bước (nhập và kiểm, tài sản, duyệt ảnh, giọng, chia clip và viết prompt, chạy và sửa, tập tiếp, bàn giao) |
| `references/khung-prompt-video.md` | **Khung prompt 12 khối**, ngân sách ký tự, ảnh đầu clip 2+, bảng "triệu chứng, khối cần sửa" |
| `references/khung-prompt-video-mau.md` | Một prompt video hoàn chỉnh làm mẫu |
| `references/khung-hinh.md` | Khung hình, tay trái phải, thời gian chết, sinh prompt từ đặc tả |
| `references/camera.md` | Cỡ cảnh, góc máy, chuyển động máy |
| `references/phan-ung.md` | Phản ứng qua lại giữa các nhân vật |
| `references/dien-xuat.md` | Diễn xuất toàn thân |
| `references/nhip.md` | Nhịp phim (ngưỡng là giả thuyết, chỉ cảnh báo) |
| `references/ket-tap.md` | Kết clip cuối tập, chọn kiểu A hoặc B |
| `references/anh.md`, `anh-dao-cu.md`, `anh-dia-diem.md` | Prompt ảnh nhân vật, đạo cụ, bộ ảnh địa điểm; cách duyệt ảnh |
| `references/giong.md` | Mô tả giọng cho ElevenLabs |
| `references/chong-nhua.md` | Từ cấm, dòng Lighting, dòng Materials |
| `references/kiem-duyet.md` | Kiểm duyệt của Dreamnia, bản nhẹ, khi clip bị chặn |
| `references/phan-bien.md` | Cột Phản biện: kiểm vật lý, logic, nhân quả… |
| `references/xem-video.md` | Cách xem video người dùng gửi và mô tả khung cuối thật |
| `references/yeu-cau-kich-ban.md` | Tab Yêu cầu kịch bản và Sổ chuẩn |
| `references/xlsx-cau-truc.md` | **Cấu trúc các tab và cột trong xlsx**, các lệnh `xlsx_tools.py` |
| `references/luat-hien-hanh.md` | **14 luật cứng** đang áp dụng, mỗi luật có mã kiểm (luật 13: tối đa 5 shot kể cả đuôi; luật 14: sổ sự kiện) |
| `references/nhat-ky-thu-nghiem.md` | Đã thử gì, kết quả ra sao (nguồn của nhãn độ tin cậy) |
| `references/giao-thuc-2-skill.md` | Giống hệt bản bên kịch bản |
| `assets/vi_du_clip.txt` | Ví dụ prompt clip hoàn chỉnh |
| `assets/mau_dac_ta.json`, `the_gioi_mau.json`, `tram_mau_SanhChinh.json` | Mẫu đặc tả để sinh prompt, mẫu luật thế giới, mẫu bảng trạm máy |
| `assets/mau_tap_kich_ban.md` | Mẫu tập kịch bản (giống hệt `mau_tap.md` bên kịch bản) |
| `scripts/kiem_prompt.py` | Kiểm prompt: ký tự, từ cấm, khối bắt buộc, End state, thoại |
| `scripts/kiem_khung.py`, `kiem_goc_may.py`, `kiem_noi_clip.py`, `kiem_nhip.py` | Kiểm khung hình, xoay trạm máy, nối clip, nhịp |
| `scripts/nhap_kich_ban.py`, `kb_tap_reader.py` | Nhập và kiểm kịch bản tập (`kb_tap_reader.py` là bản sao của bộ đọc bên kịch bản) |
| `scripts/sinh_prompt.py`, `bo_cuc.py`, `tram_may.py` | Sinh prompt từ đặc tả JSON; tính trái phải và cái gì lọt vào khung |
| `scripts/xlsx_tools.py` | Tạo và cập nhật file xlsx |
| `tests/` | Ca thử, gồm `dong_bo.py` kiểm hai bản dùng chung giữa hai skill còn khớp (`giao-thuc-2-skill.md` và `kb_tap_reader.py` so với `kb_lib.py`) |

## Lưu ý khi đối chiếu với tài liệu tool (PDF `tool_request.pdf`)

- PDF viết theo **v8**, còn đây là **v9**. v9 thêm "đuôi tham chiếu" và các mã kiểm K15, K16; bản kịch bản thêm các cảnh báo W13, W15, W16. Phụ lục C của PDF liệt kê 12 luật, còn `luat-hien-hanh.md` bản v9 có 14 (thêm luật 13 và 14). PDF chưa nhắc đến những điều này.
- Tiêu đề trong `dung-phim-seedance-ver-9/SKILL.md` ghi "ver 7" dù tên và nội dung là v9 (có vẻ gõ nhầm).
- `SKILL.md` của skill dựng phim gọi `recalc.py` và `/mnt/skills/public/xlsx/SKILL.md`, nhưng gói không chứa hai file này (có vẻ thuộc skill xlsx công khai của Claude).
