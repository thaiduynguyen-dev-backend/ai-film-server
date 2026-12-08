# -*- coding: utf-8 -*-
"""Thử bộ kiểm bối cảnh và truy vết (ver 18): python tests/chay_thu_bo_canh.py (thoát mã 1 nếu có ca hỏng).
Gồm ca thật T1C01 bản v11 (tests/data/T1C01_v11.txt) làm hồi quy: B04, T05 phải bắt."""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(HERE, "..", "scripts")
sys.path.insert(0, S)
from openpyxl import Workbook, load_workbook
bad = 0


def run(*args):
    return subprocess.run([sys.executable, *args], capture_output=True, text=True, encoding="utf-8")


def case(name, cond, info=""):
    global bad
    print(("OK  " if cond else "HỎNG"), name, "" if cond else info[-600:])
    bad += (not cond)


LIGHT = "Lighting: cool-white LED panels overhead plus a warm tungsten task lamp over the west worktable; matte plasterboard walls."
VID_HDR = ["Clip", "Cảnh", "Thời lượng (s)", "Số shot", "Tham chiếu đính kèm (theo thứ tự)", "Audio đính kèm", "Ảnh đầu", "Shot list", "Prompt (EN)"]
GOOD_PROMPT = ("The video opens on Nora bent over the pinned hem of the sample gown on the black mannequin while Vivian presses a notice onto the needle box on the worktable.\n"
               "Shot 1 (0.0-2.4 s): medium shot. In frame: Nora worn black shirt; Vivian ivory blazer; the sample gown on the mannequin; twelve rows on the notice.\n"
               "Shot 2 (2.4-5.0 s): close-up of Vivian.\n" + LIGHT + "\n")


def build(path, prompt=GOOD_PROMPT, refs="Nora, Vivian, PreviewBackstageTrai", extra_clips=None, spec=None):
    wb = Workbook()
    ws = wb.active
    ws.title = "Prompt video T1"
    ws["A1"] = "PROMPT VIDEO"
    for i, h in enumerate(VID_HDR, start=1):
        ws.cell(3, i, h)
    rows = [("T1C01", "T1-1", 13, 2, refs, "", "không", "", prompt)] + (extra_clips or [])
    for r, row in enumerate(rows, start=4):
        for i, v in enumerate(row, start=1):
            ws.cell(r, i, v)
    if spec:
        w2 = wb.create_sheet("Đặc tả")
        w2["A1"] = "x"
        w2.cell(3, 1, "Clip"); w2.cell(3, 2, "Đặc tả (JSON)")
        for r, (cid, sp) in enumerate(spec.items(), start=4):
            w2.cell(r, 1, cid); w2.cell(r, 2, json.dumps(sp, ensure_ascii=False))
    w3 = wb.create_sheet("Kịch bản tách")
    w3["A1"] = "x"
    for i, h in enumerate(["Tập", "Cảnh", "Mã dòng", "Loại", "Người nói", "Kênh", "Cách nói", "Nội dung", "Nối tiếp"], start=1):
        w3.cell(3, i, h)
    for r, row in enumerate([(1, "T1-1", "T1-1.A1", "Hành động"), (1, "T1-1", "T1-1.D1", "Thoại"), (1, "T1-1", "T1-1.A2", "Hành động")], start=4):
        for i, v in enumerate(row, start=1):
            w3.cell(r, i, v)
    wb.save(path)


def add(path, tab, rows):
    p = path + "." + tab + ".json"
    json.dump(rows, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    r = run(os.path.join(S, "so_bo_canh.py"), "add", path, "--tab", tab, "--json", p)
    assert r.returncode == 0, r.stdout + r.stderr


def base_ledger(path):
    add(path, "bien-the", [{"ma": "PB_Night_Intact", "dia_diem": "PreviewBackstage", "tien_to": "PreviewBackstage", "canh": "T1-1", "gio": "night",
                            "hien_trang": "intact", "lighting": LIGHT, "vung_cam": [[-3.5, -1.4, -3.0, 1.0, "between the worktable and the wall"]],
                            "anh_duyet": "Đã duyệt"},
                           {"ma": "PB_Night_Wrecked", "dia_diem": "PreviewBackstage", "tien_to": "PreviewBackstageWrecked", "canh": "T1-1", "gio": "night",
                            "hien_trang": "wrecked", "lighting": LIGHT, "chuyen_tu": "PB_Night_Intact", "kw_chuyen": "smashes|overturns", "anh_duyet": "Đã duyệt"}])
    add(path, "do-vat", [
        {"id": "Worktable", "bien_the": "PB_Night_Intact", "loai": "CO_DINH", "kw": "worktable", "so_luong": 1, "duy_nhat": "Có", "hop": "-3.5,-1.4,-2.9,1.0",
         "mat": "E", "nguon": "ANH_DA_DUYET"},
        {"id": "SampleGown", "bien_the": "", "loai": "DI_DONG", "kw": "sample gown", "so_luong": 1, "duy_nhat": "Có", "vi_tri_dung": "mannequin",
         "vi_tri_cam": "worktable|table", "nguon": "T1-1.A3"},
        {"id": "NeedleBox", "bien_the": "", "loai": "DAO_CU", "kw": "needle box", "so_luong": 1, "duy_nhat": "Có", "nguon": "T1-1.A1"}])


tmp = tempfile.mkdtemp()


def fresh(name, **kw):
    p = os.path.join(tmp, name + ".xlsx")
    build(p, **kw)
    base_ledger(p)
    return p


def bo_canh(p, *extra):
    return run(os.path.join(S, "kiem_bo_canh.py"), "--xlsx", p, *extra)


def truy_vet(p, *extra):
    return run(os.path.join(S, "kiem_truy_vet.py"), "--xlsx", p, *extra)


# ---- ca đạt ---------------------------------------------------------------------------------------------------
p = fresh("ok")
r = bo_canh(p)
case("kiem_bo_canh: bộ sổ đúng thì ĐẠT", r.returncode == 0 and "ĐẠT" in r.stdout, r.stdout + r.stderr)

# ---- B01 ------------------------------------------------------------------------------------------------------
p = fresh("b01a", refs="Nora, Vivian")
case("B01 bắt clip không đính kèm ảnh bối cảnh", "B01" in bo_canh(p).stdout)
p = fresh("b01b", refs="Nora, PreviewBackstageTrai, PreviewBackstageWreckedTrai")
case("B01 bắt ảnh của hai biến thể lẫn trong một clip", "lẫn ảnh" in bo_canh(p).stdout)
p = fresh("b01c")
add(p, "bien-the", [{"ma": "Hall_Day", "dia_diem": "PreviewHall", "tien_to": "PreviewHall", "canh": "T1-2", "lighting": "L", "anh_duyet": "Đã duyệt"}])
p2 = os.path.join(tmp, "b01c2.xlsx"); build(p2, refs="Nora, PreviewHallCua"); base_ledger(p2)
add(p2, "bien-the", [{"ma": "Hall_Day", "dia_diem": "PreviewHall", "tien_to": "PreviewHall", "canh": "T1-2", "lighting": "L", "anh_duyet": "Đã duyệt"}])
case("B01 bắt ảnh biến thể không dùng cho cảnh này", "chỉ được dùng" in bo_canh(p2).stdout)

# ---- B02 ------------------------------------------------------------------------------------------------------
p = fresh("b02")
add(p, "hanh-dong", [{"ma": "B001", "dong": "T1-1.A1", "canh": "T1-1", "chu_the": "Nora", "hanh_dong": "stands behind the table", "kw": "table",
                      "hinh_hoc": {"obj": "Worktable", "side": "W"}}])
r = bo_canh(p)
case("B02 bắt hành động cần mặt W khi bàn chỉ cho mặt E (đề xuất tách biến thể bố cục)", "B02" in r.stdout and "tách biến thể" in r.stdout, r.stdout)

# ---- B03 (đặc tả) ---------------------------------------------------------------------------------------------
def spec_with(xy, pose="standing"):
    return {"T1C01": {"shots": [{"n": 1, "in": [{"person": {"name": "Elaine", "pose": pose, "lh": "empty", "rh": "empty", "xy": xy, "nguon": "T1-1.A1"}}]}]}}


p = os.path.join(tmp, "b03a.xlsx"); build(p, spec=spec_with([-3.2, 0.0])); base_ledger(p)
r = bo_canh(p)
case("B03 bắt người đứng trong vùng cấm giữa bàn và tường", "B03" in r.stdout and "vùng cấm" in r.stdout, r.stdout)
p = os.path.join(tmp, "b03b.xlsx"); build(p, spec=spec_with([-4.0, 0.2])); base_ledger(p)
r = bo_canh(p)
case("B03 bắt người ở mặt W của bàn (sổ chỉ cho mặt E)", "mặt W" in r.stdout, r.stdout)
p = os.path.join(tmp, "b03c.xlsx"); build(p, spec=spec_with([-2.2, 0.2])); base_ledger(p)
case("B03 cho người đứng ở mặt E của bàn", bo_canh(p).returncode == 0, bo_canh(p).stdout)

# ---- B04 (vật nhân đôi / sai chỗ) ----------------------------------------------------------------------------
bad_open = GOOD_PROMPT.replace("sample gown on the black mannequin", "sample gown at the worktable")
p = fresh("b04", prompt=bad_open)
r = bo_canh(p)
case("B04 bắt váy duy nhất bị đặt ở bàn thay vì ma-nơ-canh", "B04" in r.stdout and "SampleGown" in r.stdout, r.stdout)

# ---- B05 ------------------------------------------------------------------------------------------------------
p = fresh("b05", prompt=GOOD_PROMPT.replace("warm tungsten task lamp", "warm lamp"))
case("B05 bắt dòng Lighting không nguyên văn", "B05" in bo_canh(p).stdout)

# ---- B06 và B07 -----------------------------------------------------------------------------------------------
c2 = [("T1C02", "T1-1", 10, 2, "Nora, PreviewBackstageWreckedTrai", "", "KhungCuoiT1C01", "", GOOD_PROMPT)]
p = fresh("b06a", extra_clips=c2)
case("B06 bắt đổi biến thể mà prompt không diễn sự kiện chuyển", "B06" in bo_canh(p).stdout, bo_canh(p).stdout)
c2 = [("T1C02", "T1-1", 10, 2, "Nora, PreviewBackstageWreckedTrai", "", "KhungCuoiT1C01", "", GOOD_PROMPT + "At 3 s Caleb smashes the mirror.\n")]
p = fresh("b06b", extra_clips=c2)
r = bo_canh(p)
case("B06 cho đổi biến thể khi có sự kiện chuyển và Chuyển từ đúng", "B06" not in r.stdout, r.stdout)
c2 = [("T1C02", "T1-1", 10, 2, "Nora, PreviewBackstageTrai", "", "KhungCuoiT1C01", "", GOOD_PROMPT)]
p = fresh("b07", extra_clips=c2)
add(p, "do-vat", [{"id": "Notice", "loai": "DAO_CU", "kw": "notice", "nguon": "T1-1.A1",
                   "trang_thai": {"T1C01": {"start": "on the needle box", "end": "in Nora's hands"}, "T1C02": {"start": "on the needle box", "end": "in Nora's hands"}}}])
case("B07 bắt trạng thái cuối clip trước khác đầu clip sau", "B07" in bo_canh(p).stdout, bo_canh(p).stdout)

# ---- T01 ------------------------------------------------------------------------------------------------------
p = fresh("t01")
add(p, "hanh-dong", [{"ma": "B001", "dong": "T1-1.A1", "canh": "T1-1", "chu_the": "Vivian", "hanh_dong": "presses the notice onto the needle box",
                      "kw": "presses|pressing + notice + needle box", "clip": "T1C01", "shot": "1"},
                     {"ma": "B002", "dong": "T1-1.A2", "canh": "T1-1", "chu_the": "Nora", "hanh_dong": "pulls the notice free", "kw": "pulls|pulling + notice",
                      "clip": "T1C01", "shot": "2"},
                     {"ma": "B003", "dong": "T1-1.A3", "canh": "T1-1", "chu_the": "Caleb", "hanh_dong": "walks in", "kw": "walks in|enters"}])
r = truy_vet(p)
case("T01 shot 1 thiếu động từ 'presses' trong shot (prompt có ở câu mở đầu) bị bắt, shot 2 thiếu 'pulls' bị bắt", "B001" in r.stdout and "B002" in r.stdout, r.stdout)
r = truy_vet(p, "--complete", "--tap", "1")
case("T01 --complete bắt beat chưa gán clip", "B003" in r.stdout and "chưa gán" in r.stdout, r.stdout)

# ---- T02 ------------------------------------------------------------------------------------------------------
p = fresh("t02", spec={"T1C01": {"shots": [{"n": 1, "in": [{"person": {"name": "Elaine", "lh": "holding a spool of indigo thread", "rh": "on the table edge", "xy": [-2.4, -1.2], "nguon": "x"}}]}]}})
add(p, "do-vat", [{"id": "Tape", "loai": "DAO_CU", "kw": "tape measure", "nguon": "DE-XUAT", "duyet": ""}])
r = truy_vet(p)
case("T02 bắt vật đề xuất chưa duyệt", "đề xuất của Claude chưa được" in r.stdout, r.stdout)
case("T02 bắt Elaine cầm ống chỉ không có trong Sổ đồ vật", "spool" in r.stdout and "T02" in r.stdout, r.stdout)

# ---- T03 ------------------------------------------------------------------------------------------------------
p = fresh("t03")
add(p, "so-lieu", [{"ma": "N01", "canh": "T1-1", "noi_dung": "twelve artisans", "so": 12, "mau": "(?i)twelve rows", "clip": "T1C01"},
                   {"ma": "N02", "canh": "T1-1", "noi_dung": "three mirror panels", "so": 3, "mau": "(?i)three-panel mirror", "clip": "T1C01"}])
r = truy_vet(p)
case("T03 bắt số liệu thiếu (gương ba tấm) và cho qua số liệu có (twelve rows)", "N02" in r.stdout and "N01" not in r.stdout, r.stdout)

# ---- T04 ------------------------------------------------------------------------------------------------------
p = fresh("t04", refs="Nora, Caleb, PreviewBackstageTrai")
add(p, "hien-dien", [{"canh": "T1-1", "ten": "Nora", "tu_dau": "Có"}, {"canh": "T1-1", "ten": "Caleb", "tu_dau": "Không", "vao": "T1-1.A3"}])
add(p, "do-vat", [])
r = truy_vet(p)
case("T04 bắt Caleb xuất hiện khi dòng vào chưa có beat gán clip", "T04" in r.stdout and "Caleb" in r.stdout, r.stdout)

# ---- T05 (hồi quy thật T1C01 v11) -----------------------------------------------------------------------------
real = open(os.path.join(HERE, "data", "T1C01_v11.txt"), encoding="utf-8").read()
light = [ln for ln in real.splitlines() if ln.startswith("Lighting:")][0]
p = os.path.join(tmp, "real.xlsx")
build(p, prompt=real, refs="Nora, Vivian, Elaine, NeedleBox, PayrollNotice, SampleGown, PreviewBackstageTrai, PreviewBackstagePhai")
add(p, "bien-the", [{"ma": "PB_Night_Intact", "dia_diem": "PreviewBackstage", "tien_to": "PreviewBackstage", "canh": "T1-1", "lighting": light, "anh_duyet": "Đã duyệt"}])
add(p, "do-vat", [{"id": "SampleGown", "loai": "DI_DONG", "kw": "sample gown", "so_luong": 1, "duy_nhat": "Có", "vi_tri_dung": "mannequin",
                   "vi_tri_cam": "worktable|table", "nguon": "T1-1.A5"}])
add(p, "nhan-vat", [{"canh": "T1-1", "ten": "Nora", "trang_phuc": "worn black shirt", "cam": "tape measure", "nguon": "T1-1.A1"},
                    {"canh": "T1-1", "ten": "Vivian", "trang_phuc": "ivory blazer", "cam": "arms crossed", "nguon": "T1-1.A1"}])
r = bo_canh(p)
case("HỒI QUY T1C01 v11: B04 bắt câu mở đầu đặt váy ở bàn trong khi kịch bản để váy trên ma-nơ-canh", "B04" in r.stdout and "SampleGown" in r.stdout, r.stdout)
r = truy_vet(p)
case("HỒI QUY T1C01 v11: T05 bắt từ khóa CẤM khai trong Sổ nhân vật cảnh ('tape measure' của Nora, 'arms crossed' của Vivian)", "tape measure" in r.stdout and "arms crossed" in r.stdout, r.stdout)

# ---- T06 -----------------------------------------------------------------------------------------------------
p = fresh("t06")
add(p, "mo-ho", [{"ma": "M01", "canh": "T1-1", "dong": "T1-1.A1", "mo_ho": "Váy ở bàn hay ma-nơ-canh?", "mac_dinh": "ma-nơ-canh", "trang_thai": "Chưa trả lời"}])
case("T06 bắt điểm mơ hồ chưa trả lời khi cảnh đã có prompt", "T06" in truy_vet(p).stdout)
r = truy_vet(p, "--pre", "--scene", "T1-1")
case("T06 --pre (cổng trước prompt) bắt điểm mơ hồ chưa trả lời", r.returncode == 1 and "M01" in r.stdout, r.stdout)
run(os.path.join(S, "so_bo_canh.py"), "set", p, "--tab", "mo-ho", "--id", "M01", "--json", '{"trang_thai":"Đã trả lời"}')
case("T06 hết lỗi sau khi người dùng trả lời", truy_vet(p, "--pre", "--scene", "T1-1").returncode == 0)

# ---- T07 -----------------------------------------------------------------------------------------------------
p = fresh("t07")
add(p, "doi-chieu", [{"dong": "T1-1.A1", "clip": "T1C01", "shot": "1", "moc": "0-2.4", "ket_qua": "Lệch", "bang_chung": "khung 1-2 s", "phan_loai": "", "cach_sua": ""},
                     {"dong": "T1-1.D1", "clip": "T1C01", "shot": "2", "moc": "2.4-5", "ket_qua": "Khớp", "bang_chung": "nghe đúng câu"}])
r = truy_vet(p, "--audit", "--tap", "1")
case("T07 bắt Lệch thiếu phân loại và cách sửa", "phân loại lỗi" in r.stdout and "cách sửa" in r.stdout, r.stdout)
case("T07 --audit bắt dòng kịch bản chưa đối chiếu (T1-1.A2)", "T1-1.A2" in r.stdout, r.stdout)
r = truy_vet(p, "--complete", "--tap", "1")
case("T07 không chạy phần đủ dòng khi chỉ --complete (chưa chạy video)", "chưa có dòng trong Phiếu" not in r.stdout, r.stdout)

# ---- tab mới ghi đúng ----------------------------------------------------------------------------------------
r = run(os.path.join(S, "so_bo_canh.py"), "show", p)
case("so_bo_canh show liệt kê tab", "Sổ bối cảnh: 2 dòng" in r.stdout and "Phiếu đối chiếu: 2 dòng" in r.stdout, r.stdout)


# ---- sinh_prompt + LAYOUT LOCK ---------------------------------------------------------------------------------
A = os.path.join(HERE, "..", "assets")
x = os.path.join(tmp, "gen.xlsx")
wbg = Workbook(); wbg.active.title = "Nhật ký"; wbg.create_sheet("Ảnh tham chiếu"); wbg.create_sheet("Kịch bản tổng"); wbg.create_sheet("Sổ chuẩn"); wbg.save(x)
run(os.path.join(S, "xlsx_tools.py"), "set-stations", x, "--location", "SanhChinh", "--json", os.path.join(A, "tram_mau_SanhChinh.json"))
add(x, "bien-the", [{"ma": "Hall_Night", "dia_diem": "SanhChinh", "tien_to": "SanhChinh", "canh": "T2-C1", "lighting": "Lighting: VARIANT-LINE only warm firelight.", "anh_duyet": "Đã duyệt"}])
add(x, "do-vat", [{"id": "Fireplace", "bien_the": "Hall_Night", "loai": "CO_DINH", "kw": "fireplace", "hop": "-5,0.8,-4.2,2.8", "mat": "E", "nguon": "ANH_DA_DUYET"},
                  {"id": "Clock", "bien_the": "Hall_Night", "loai": "DAO_CU", "kw": "pendulum clock", "duy_nhat": "Có", "vi_tri_dung": "above the fireplace", "nguon": "ANH_DA_DUYET"}])
spec = json.load(open(os.path.join(A, "mau_dac_ta.json"), encoding="utf-8"))
sp = os.path.join(tmp, "spec_nobien.json"); json.dump(spec, open(sp, "w", encoding="utf-8"), ensure_ascii=False)
r = run(os.path.join(S, "sinh_prompt.py"), "--world", os.path.join(A, "the_gioi_mau.json"), "--spec", sp, "--xlsx", x, "--full")
case("sinh_prompt: file có Sổ bối cảnh mà spec thiếu bien_the thì B01 ERROR", "B01" in r.stdout and r.returncode == 1, r.stdout[-400:])
for c in spec:
    c["bien_the"] = "Hall_Night"
sp2 = os.path.join(tmp, "spec_bien.json"); json.dump(spec, open(sp2, "w", encoding="utf-8"), ensure_ascii=False)
r = run(os.path.join(S, "sinh_prompt.py"), "--world", os.path.join(A, "the_gioi_mau.json"), "--spec", sp2, "--xlsx", x, "--full", "--show", "T2C03")
case("sinh_prompt: có bien_the thì prompt có LAYOUT LOCK, Lighting của biến thể, NEGATIVES thêm", "LAYOUT LOCK" in r.stdout and "VARIANT-LINE" in r.stdout and "No second pendulum clock" in r.stdout, r.stdout[-900:])
case("sinh_prompt: LAYOUT LOCK nói người chỉ đứng ở mặt E của lò sưởi", "people only on the east side" in r.stdout, r.stdout[-900:])

print("\n", "TẤT CẢ ĐẠT" if not bad else f"{bad} CA HỎNG")
sys.exit(1 if bad else 0)
