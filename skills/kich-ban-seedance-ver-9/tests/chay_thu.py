# -*- coding: utf-8 -*-
"""Thử script kiểm: python tests/chay_thu.py
Dùng tập mẫu tests/tap_mau_dung.md (sạch lỗi) và cấy 16 loại lỗi, mỗi lần một lỗi; script phải bắt đúng mã.
Thoát mã 1 nếu có ca thử hỏng."""
import os, sys, types, copy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import kb_lib as K
import kiem_tap as KT

GOOD = K.read_text(os.path.join(HERE, "tap_mau_dung.md"))
STATE = {
    "characters": {"Nora": {}, "Damian": {}, "Baker": {}},
    "props": {"ManhLyVo": {}, "XeLan": {}, "NhanBac": {}},
    "locations": {"SanhChinh": {}},
    "costumes": {"Nora": {"1-3": "VayCuoiRach"}, "Damian": {"1-9": "VestDenLan"}, "Baker": {"1-10": "QuanPhuc"}},
    "secrets": {"S-01": {"tu_khoa": ["not paralyzed", "fake legs"], "biet": {"Damian": 1, "Baker": 1}}},
    "promises": {"P-01": {"gieo": 1}},
}
ARGS = types.SimpleNamespace(level=None, paywall=False)


def run(text, prev_text=None, state=STATE, paywall=False):
    a = types.SimpleNamespace(level=None, paywall=paywall)
    tap = K.parse_tap(text)
    prev = K.parse_tap(prev_text) if prev_text else None
    R, _, _ = KT.check(tap, a, prev, state)
    return {x["code"] for x in R.items}, R


def rep(text, old, new, count=1):
    assert old in text, f"ca thử hỏng: không thấy đoạn cần thay: {old[:40]}"
    return text.replace(old, new, count)


CASES = [
    ("E06 từ máy quay", lambda t: rep(t, "[B1]\n", "[B1]\nMáy quay cận cảnh lia xuống sàn đá.\n"), "E06"),
    ("E08 chữ trên hình", lambda t: rep(t, "[B2]\n", "[B2]\nNora đọc dòng chữ ghi rõ số tiền trên tờ giấy.\n"), "E08"),
    ("E07 chạm người", lambda t: rep(t, "[B2]\n", "[B2]\nDamian tát vào má Nora.\n"), "E07"),
    ("E10 tay đổi vật không buông", lambda t: rep(t, "tay: Nora(T=ManhLyVo,P=-) Damian(T=XeLan,P=XeLan)", "tay: Nora(T=BatLua,P=-) Damian(T=XeLan,P=XeLan)"), "E10"),
    ("E04 thoại quá dài", lambda t: rep(rep(t, '"Done. Miss one shard before midnight, and the deal is void."',
        '"Done. Miss one shard before midnight, and the whole deal is void, understood Mrs. Vance?"'),
        "(Done(1) Miss(2) one(3) shard(4) before(5) midnight(6) and(7) the(8) deal(9) is(10) void(11)) -> 11",
        "(Done(1) Miss(2) one(3) shard(4) before(5) midnight(6) and(7) the(8) whole(9) deal(10) is(11) void(12) understood(13) Mrs.(14) Vance(15)) -> 15"), "E04"),
    ("E03 số tiêu đề sai", lambda t: rep(t, "(Lift(1) your(2) foot(3)) -> 3", "(Lift(1) your(2) foot(3)) -> 4"), "E03"),
    ("E03 danh sách đánh số lệch câu", lambda t: rep(t, "(Clean(1) my(2) floor(3) Every(4) shard(5)) -> 5", "(Clear(1) my(2) floor(3) Every(4) shard(5)) -> 5"), "E03"),
    ("E05 ba thoại liên tiếp", lambda t: rep(t, "Nora dịch gối thêm một chút, cánh tay phải duỗi ra rồi dừng cách bệ để chân hai gang tay; ánh mắt cô khóa vào mũi tất đen.\n", ""), "E05"),
    ("E09 đe dọa mạng sống", lambda t: rep(rep(t, '"Lift your foot."', '"Lift your foot or I kill your mother."'),
        "(Lift(1) your(2) foot(3)) -> 3", "(Lift(1) your(2) foot(3) or(4) I(5) kill(6) your(7) mother(8)) -> 8"), "E09"),
    ("E11 khối thoát lệch beat cuối", lambda t: rep(t, "tay_trai: ManhLyVo ; lòng bàn tay khum đầy mảnh pha lê", "tay_trai: - ; tay không"), "E11"),
    ("E12 khoảng cách khai sai", lambda t: rep(t, "khoang_cach: Damian 0.4, Baker 4.17", "khoang_cach: Damian 1.2, Baker 4.17"), "E12"),
    ("E02 META sai enum", lambda t: rep(t, "kieu_ket: DONG_BANG_TOI_HAU_THU", "kieu_ket: KET_LUNG_TUNG"), "E02"),
    ("E15 lộ bí mật khi chưa biết", lambda t: rep(rep(t, '"Lift your foot."', '"You are not paralyzed."'),
        "(Lift(1) your(2) foot(3)) -> 3", "(You(1) are(2) not(3) paralyzed(4)) -> 4"), "E15"),
    ("E17 sai trang phục theo lịch", lambda t: rep(t, "  trang_phuc: VayCuoiRach\n  thuong_tich: mu bàn chân phải xước ửng đỏ; khóe môi ửng đỏ nhẹ; chân trần",
        "  trang_phuc: DoLotDen\n  thuong_tich: mu bàn chân phải xước ửng đỏ; khóe môi ửng đỏ nhẹ; chân trần"), "E17"),
    ("E16 thu hoạch khi chưa gieo đủ xa", lambda t: rep(t, "- id: P-02 | loai: gieo | mo_ta: thỏa thuận viện phí đến hết tháng 12 | thu: T6",
        "- id: P-01 | loai: thu | mo_ta: bàn chân phản xạ lộ ra"), "E16"),
    ("E20 tập paywall thiếu câu hỏi mở", lambda t: t, "E20"),
    ("E23 giả định chưa xác nhận", lambda t: rep(t, "gia_dinh: khong", "gia_dinh: Baker đứng cạnh lò sưởi (chưa xác nhận từ video)"), "E23"),
    ("E21 nhân vật bắt đầu ngoài phòng mà xuất hiện không có cảnh vào", lambda t: rep(t, "Baker:\n  xy: -3.6,1.8\n  vi_tri: đứng trước lò sưởi tường Tây\n  tu_the: đứng thẳng, hai tay chắp trước thắt lưng, mắt nhìn xuống góc 45 độ\n  tay_trai: - ; chắp\n  tay_phai: - ; chắp\n  khoang_cach: Nora 4.17, Damian 3.98\n  trang_phuc: QuanPhuc\n  thuong_tich: không\n\n[CANH]",
        "Baker:\n  hien_dien: NGOAI ; sau cửa đôi phía Nam, cửa đã đóng\n  xy: -3.6,1.8\n  vi_tri: ngoài phòng\n  tu_the: đứng\n  tay_trai: - ; chắp\n  tay_phai: - ; chắp\n  khoang_cach: Nora 4.17, Damian 3.98\n  trang_phuc: QuanPhuc\n  thuong_tich: không\n\n[CANH]"), "E21"),
    ("E22 ra rồi hành động lại không vào", lambda t: rep(t, "[B4]\nDamian không rời mắt khỏi Nora", "[B3b]\nra: Baker (cửa đôi phía Nam)\nBaker bước ra khỏi phòng.\n\n[B4]\nDamian không rời mắt khỏi Nora"), "E22"),
    ("W16 beat nhiều hành động hai nhân vật không thoại", lambda t: t, "W16"),
    ("W15 nhân vật có mặt (tay) nhưng không làm gì", lambda t: rep(t, "tay: Nora(T=-,P=-) Damian(T=-,P=-)\nvi_tri: Nora(0,-1.0) Damian(0,0.1) Baker(-3.6,1.8)\n\n[B4]", "tay: Nora(T=-,P=-) Damian(T=-,P=-) Baker(T=-,P=-)\nvi_tri: Nora(0,-1.0) Damian(0,0.1) Baker(-3.6,1.8)\n\n[B4]"), "W15"),
    ("W13 ba nhân vật đổi vị trí trong một beat", lambda t: rep(t, "vi_tri: Nora(0,-1.0) Damian(0,0.1) Baker(-3.6,1.8)\n\n[B4]", "vi_tri: Nora(0,-1.0) Damian(0,0.9) Baker(-2.6,1.8)\n\n[B4]"), "W13"),
    ("W19 cụm sáo", lambda t: rep(t, "[B4]\n", "[B4]\nKhông khí ngưng đọng, tim đập thình thịch.\n"), "W19"),
]


def main():
    bad = 0
    codes, R = run(GOOD)
    errs = {x["code"] for x in R.errors}
    print(("OK  " if not errs else "HỎNG"), "tập mẫu đúng: lỗi E =", sorted(errs) or "không")
    bad += bool(errs)
    for name, fn, want in CASES:
        paywall = want == "E20"
        c, _ = run(fn(GOOD), state=STATE, paywall=paywall)
        ok = want in c
        print(("OK  " if ok else "HỎNG"), name, "->", want, "| bắt được:", sorted(c))
        bad += (not ok)
    # nối liền mạch: tập sau mở khác khối thoát
    nxt = rep(GOOD, "=== TẬP 2: Every Shard ===", "=== TẬP 3: Test ===")
    nxt = rep(nxt, "tu_the: đứng cúi gập người về phía Damian, cằm đang bị giữ", "tu_the: đứng thẳng, hai tay buông")
    c, _ = run(nxt, prev_text=GOOD)
    ok = "E13" in c
    print(("OK  " if ok else "HỎNG"), "E13 khối khởi tạo khác khối thoát tập trước (LIEN_MACH) | bắt được:", sorted(c))
    bad += (not ok)
    # E21: nhân vật có trong khởi tạo nhưng không có trong THOAT tập trước (liền mạch)
    prev_no_baker = rep(GOOD, "Baker:\n  xy: -3.6,1.8\n  vi_tri: đứng trước lò sưởi tường Tây\n  tu_the: đứng thẳng, hai tay chắp trước thắt lưng, mắt nhìn xuống góc 45 độ\n  tay_trai: - ; chắp\n  tay_phai: - ; chắp\n  khoang_cach: Nora 4.41, Damian 3.98\n  trang_phuc: QuanPhuc\n  thuong_tich: không\n\n[SU_KIEN]", "\n[SU_KIEN]")
    nxt2 = rep(GOOD, "=== TẬP 2: Every Shard ===", "=== TẬP 3: Test ===")
    c, _ = run(nxt2, prev_text=prev_no_baker)
    ok = "E21" in c
    print(("OK  " if ok else "HỎNG"), "E21 nhân vật không có trong THOAT tập trước (LIEN_MACH) | bắt được:", sorted(c))
    bad += (not ok)
    # E21 theo Sổ chuẩn: ghi Baker ngoài phòng
    import tempfile
    from openpyxl import Workbook
    wb = Workbook(); ws = wb.active; ws.title = "Sổ chuẩn"
    for i, h in enumerate(["Tập", "Mục", "Nội dung", "Khác", "Biết"], 1):
        ws.cell(row=3, column=i, value=h)
    ws.append([]); ws.cell(row=4, column=1, value=1); ws.cell(row=4, column=2, value="Hiện diện Baker T1C03"); ws.cell(row=4, column=3, value="NGOAI: rời SanhChinh qua cửa đôi phía Nam, đã đóng cửa")
    p = os.path.join(tempfile.mkdtemp(), "t.xlsx"); wb.save(p)
    a = types.SimpleNamespace(level=None, paywall=False, state=p)
    R2, _, _ = KT.check(K.parse_tap(GOOD), a, None, None)
    codes2 = {x["code"] for x in R2.items}
    ok = "E21" in codes2
    print(("OK  " if ok else "HỎNG"), "E21 Sổ chuẩn ghi Baker ngoài phòng mà tập khởi tạo ở trong | bắt được:", sorted(codes2))
    bad += (not ok)
    print("\n", "TẤT CẢ ĐẠT" if not bad else f"{bad} CA HỎNG")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
