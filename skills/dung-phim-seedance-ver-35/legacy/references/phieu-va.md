> **LEGACY (ver 30):** không dùng cho ver 31 (không đuôi, không khung cuối). Xem `v31-mau-vang.md`.

# Phiếu vá: khi video thật lệch kịch bản (thay tab "Yêu cầu kịch bản")

Kịch bản do người dùng đưa (viết cả bộ một lần) nên các tập sau có thể trở thành bản nháp khi video của tập trước lệch. **Video thật thắng kịch bản.** Mình không viết lại kịch bản; mình lập **phiếu vá** cho tập kế và dựng theo bản vá đã duyệt.

## Khi nào lập
Sau khi người dùng chạy hết tập N và feedback xong:
1. Ghi **Sổ chuẩn** (`add-canon`): mỗi chỗ video khác kịch bản gốc một dòng (tập, mục, nội dung chuẩn theo video, Khác = Có), kèm khung cuối thật của clip cuối tập (`add-frame`).
2. Lập tab **Phiếu vá T{N+1}** (`add-next-request --episode N+1`), bốn khối:
   - **1.** Video thật của tập N khác kịch bản ở đâu (mã dòng, hành động, vật, người).
   - **2.** Trạng thái cuối tập N theo khung cuối thật (ai ở đâu, tư thế, đồ cầm tay nào, đồ vật).
   - **3.** Tập N+1 cần vá: **dòng nào bị ảnh hưởng** (mã `T{N+1}-{cảnh}.A/D{k}`) và đề xuất đoạn thay ngắn nhất. Giữ nguyên thoại gốc nếu không buộc đổi.
   - **4.** Yêu cầu riêng của người dùng.
3. Khối 3 chỉ **Đã chốt** khi người dùng duyệt. Người dùng có thể (a) đưa phiếu lại cho phần mềm viết kịch bản để sinh tập bản vá rồi dán lại, hoặc (b) duyệt để mình dựng tập N+1 theo bản vá. Cập nhật tab Kịch bản tách cho các dòng đã vá (đánh dấu trong cột Cách nói hoặc thêm dòng) để `so_thoai.py` so với bản đã duyệt; thoại vá phải được người dùng duyệt trước.
4. Sau khi tập N+1 đã dựng theo bản vá: `mark-canon-known` (đánh dấu đã vá).

## Nguyên tắc
- Không vá ngầm: mọi dòng đổi nằm trong khối 3, người dùng thấy trước.
- Chỉ vá cái video đã chốt buộc phải đổi (vị trí, vật, thông tin ai biết, trang phục); không "cải thiện" kịch bản.
- Tập sau mở liền (LIEN_TIEP): START STATE clip đầu lấy từ **khung cuối thật**, không từ kịch bản.
- Phiếu vá khối 1 và 2 ở **Nháp** khi giao file cùng tab video tập N (chưa có video thật).
