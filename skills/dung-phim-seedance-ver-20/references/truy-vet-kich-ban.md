# Truy vết kịch bản (ver 18): từ từng dòng kịch bản đến prompt và video

**Mục đích:** video diễn ra đúng kịch bản. Skill chỉ có giá trị khi mỗi dòng kịch bản tìm được chỗ của nó trong sổ, trong prompt và trong video. Độ tin cậy: *đang thử* (ver 18). Công cụ kiểm tính đầy đủ và nhất quán của sổ với prompt; **không xem video**. Kết quả Khớp/Lệch thật sự do người xem video ghi.

**Thứ tự ưu tiên khi hai nguồn mâu thuẫn:** sự kiện và hành động: **kịch bản** thắng; hình dáng và bố cục: **ảnh đã duyệt** thắng; hai bên mâu thuẫn nhau thì **hỏi người dùng** (Điểm mơ hồ), không tự chọn. Video thật thắng kịch bản chỉ khi người dùng duyệt khác biệt vào Sổ chuẩn (như ver 17).

## 1. Điểm mơ hồ (tab Điểm mơ hồ, `kiem_truy_vet.py` T06)
Đọc từng dòng △ và liệt kê chỗ kịch bản **không nói rõ hoặc mâu thuẫn** ảnh hưởng đến hình: vật ở đâu (váy trên ma-nơ-canh hay trên bàn), ai đứng đâu, vào bằng lối nào, vật nào còn hay đã mất. Mỗi điểm một dòng: Mã, Cảnh, Dòng kịch bản, Điều mơ hồ, **Cách hiểu tối thiểu** (chọn cách ít thêm thông tin nhất so với kịch bản), Trả lời của người dùng, Trạng thái (`Chưa trả lời` hoặc `Đã trả lời`; "mặc định" của người dùng là áp dụng cách hiểu tối thiểu). Chưa trả lời thì chưa viết prompt cảnh đó: cổng `kiem_truy_vet.py --pre --scene T1-1,...`.

## 2. Sổ hành động: beat nhỏ nhất (T01)
Mỗi dòng hành động (A) của Kịch bản tách tách thành beat: **ai, làm gì, với vật nào, bằng tay nào, kết quả**. Ví dụ T1-1.A1: B001 Vivian đè thông báo lên hộp kim (tay phải); B002 tay Nora bị chặn khi lấy kim. Cột Từ khóa EN: nhóm cách nhau `+`, từ đồng nghĩa cách nhau `|` (`presses|pressing + notice + needle box|NeedleBox`). Beat được gán Clip và Shot ở Bước 5; script kiểm: mỗi beat của tập có Clip/Shot (`--complete`); shot đã gán chứa **mọi** nhóm từ khóa; thứ tự beat khớp thứ tự shot. Dòng thoại không cần beat (đã có `so_thoai.py`). Cột Cần hình học (JSON `{"obj":"Worktable","side":"E"}`) dùng cho B02 khi hành động đòi người ở một mặt của nội thất.

## 3. Nguồn của mọi vật và tư thế (T02, T05)
- Mọi vật trong Sổ đồ vật có Nguồn; chi tiết do Claude thêm là `DE-XUAT` và phải được duyệt. Vật chưa duyệt không vào prompt (bài học: ống chỉ trong tay Elaine và khoanh tay của Vivian không có nguồn nào; thước dây ở eo Nora có trong hồ sơ nhân vật nhưng không có trên ảnh nhân vật đã duyệt, nên là Điểm mơ hồ).
- Người "cầm, nắm, mang" một vật mà vật đó không có trong Sổ đồ vật: ERROR (T02, đọc từ tay trái, tay phải trong đặc tả).
- **Sổ nhân vật cảnh** (tab): theo cảnh, mỗi nhân vật có Trang phục bắt buộc (từ khóa EN; ít nhất một từ phải có trong prompt), Đồ mang theo, **Cấm xuất hiện** (từ khóa EN trong các câu nhắc người đó là ERROR; dùng để chặn đồ và tư thế không có nguồn), Trạng thái khác (nhẫn đeo hay tháo, vết thương, túi), Nguồn. Biến thể trang phục (áo đen hay váy cũ) theo cảnh; ảnh nhân vật xem `anh.md`.

## 4. Con số (T03)
Tab Số liệu: mọi con số và số lượng kịch bản nêu (12 thợ, số khách, số ô trên giấy, số tấm gương) với Mẫu EN (regex) và Clip bắt buộc. Prompt của clip phải khớp mẫu.

## 5. Hiện diện: vào và ra (T04)
Tab Hiện diện: theo cảnh, mỗi nhân vật: Có mặt từ đầu (Có/Không), Vào ở dòng, Ra ở dòng, Lối vào ra. T04: người xuất hiện mà chưa khai; xuất hiện **trước** dòng vào (hoặc dòng đó chưa có beat gán clip); xuất hiện **sau** dòng ra. Kết hợp với `kiem_noi_clip.py` (nguồn xuất hiện giữa các clip) và lối vào/ra trong Sổ bối cảnh.

## 6. Phiếu đối chiếu sau khi chạy (T07, thay cho đối chiếu bằng mắt rời rạc)
Sau khi xem video (`xem-video.md`), mỗi dòng kịch bản A, D, C của clip ghi một dòng: Mã dòng, Clip, Shot, Mốc giây, **Kết quả** (`Khớp`, `Lệch`, `Thiếu`, `Thừa`), Bằng chứng (khung hình, mốc giây), **Phân loại lỗi** (`Sổ`: sổ sai ý kịch bản; `Ảnh`: ảnh tham chiếu sai; `Prompt`: prompt mâu thuẫn hoặc thiếu; `Mô hình`: prompt đúng, mô hình làm khác), Cách sửa.
- `Khớp`: có trong video, đúng. `Lệch`: có nhưng khác (sai tay, sai chỗ). `Thiếu`: kịch bản có, video không. `Thừa`: video có thứ kịch bản không có (váy nhân đôi, người hay vật lạ).
- Ví dụ T1C01: T1-1.A1 "Vivian đè thông báo lên hộp kim, chặn tay Nora đang lấy kim": khung 1 đến 2 giây tay Nora ở gấu váy, chưa vươn tới hộp: **Lệch** (Prompt); váy xuất hiện hai chiếc: **Thừa** (Prompt, câu mở đầu đặt váy ở bàn); bàn tách tường: **Lệch** (Mô hình hoặc Ảnh, thử LAYOUT LOCK).
- Phân loại lỗi quyết định cách sửa: `Sổ` và `Ảnh` sửa nguồn trước, `Prompt` đổi **một** khối (`khung-prompt-video.md` mục 8), `Mô hình` đổi cách ràng buộc hoặc chia lại clip rồi ghi Nhật ký.
- Dòng không Khớp nuôi **Phiếu vá** tập sau (`phieu-va.md`) và Sổ chuẩn.
- `kiem_truy_vet.py --audit --tap N` bắt dòng chưa có dòng đối chiếu (chỉ dùng sau khi chạy video).

## 7. Giới hạn
- Kiểm đủ không bảo đảm mô hình video làm đúng: chốt chặn cuối là Phiếu đối chiếu và vòng sửa clip.
- Từ khóa EN do Claude chọn; từ khóa quá lỏng cho qua, quá chặt gây ERROR giả: sửa từ khóa trong sổ, không bỏ kiểm.
- Sổ nhân vật cảnh và Cấm xuất hiện chỉ chặn được những gì đã liệt kê; vật lạ chưa liệt kê chỉ bắt được qua T02 (cầm, nắm) hoặc video.
