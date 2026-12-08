#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ghi và sửa các tab của bộ bối cảnh và truy vết kịch bản (ver 18) trong file xlsx.

Dùng:
  python so_bo_canh.py add FILE --tab bien-the --json rows.json [--replace]
  python so_bo_canh.py set FILE --tab hanh-dong --id B012 --json '{"clip":"T1C01","shot":"1"}'
  python so_bo_canh.py show FILE
  python so_bo_canh.py mau --tab do-vat        # in dòng JSON mẫu của tab
  python so_bo_canh.py draft-trang-thai FILE --out nhap.json   # (ver 23) nháp Sổ trạng thái từ tab Đặc tả

Tab (--tab): bien-the = Sổ bối cảnh, do-vat = Sổ đồ vật, hanh-dong = Sổ hành động, nhan-vat = Sổ nhân vật cảnh,
             so-lieu = Số liệu, hien-dien = Hiện diện, mo-ho = Điểm mơ hồ, doi-chieu = Phiếu đối chiếu,
             trang-thai = Sổ trạng thái (ver 20, sổ sự kiện nhân quả).
`add` thêm dòng cuối tab (tạo tab nếu chưa có); --replace xóa dòng cũ trước. `set` sửa một dòng theo giá trị cột đầu (Mã/ID/Cảnh+Nhân vật bằng --id "T1-1|Nora").
Giá trị dict hoặc list trong JSON được ghi thành chuỗi JSON. Không đụng tab nào khác. Các tab này là tab làm việc: giữ hiện hoặc ẩn tùy bạn;
apply-visibility của xlsx_tools.py sẽ ẩn chúng nếu không có trong --show.
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
import bo_canh_lib as L

SHORT = {"bien-the": "Sổ bối cảnh", "do-vat": "Sổ đồ vật", "hanh-dong": "Sổ hành động", "nhan-vat": "Sổ nhân vật cảnh",
         "so-lieu": "Số liệu", "hien-dien": "Hiện diện", "mo-ho": "Điểm mơ hồ", "doi-chieu": "Phiếu đối chiếu",
         "trang-thai": "Sổ trạng thái", "ngoai-le": "Ngoại lệ", "mat-bang": "Sổ mặt bằng"}
FONT = "Arial"
THIN = Side(style="thin", color="BBBBBB")
SAMPLE = {
    "Sổ bối cảnh": {"ma": "PreviewBackstage_Night_Intact", "dia_diem": "PreviewBackstage", "tien_to": "PreviewBackstage", "canh": "T1-1;T2-1",
                    "gio": "night", "hien_trang": "intact", "lighting": "Lighting: ...", "khac": "", "chuyen_tu": "", "kw_chuyen": "",
                    "vung_cam": [[-3.5, -1.4, -3.0, 1.0, "between the worktable and the west wall"]], "loi": "no door; entry from the south",
                    "anh_duyet": "Đã duyệt", "ghi_chu": ""},
    "Sổ đồ vật": {"id": "Worktable", "bien_the": "PreviewBackstage_Night_Intact", "loai": "CO_DINH", "kw": "worktable|wooden table", "so_luong": 1,
                  "duy_nhat": "Có", "hop": "-3.5,-1.4,-2.9,1.0", "mat": "E", "vi_tri_dung": "", "vi_tri_cam": "",
                  "trang_thai": {"T1C01": {"start": "flush against the west wall", "end": "flush against the west wall"}},
                  "nguon": "ANH_DA_DUYET", "duyet": ""},
    "Sổ hành động": {"ma": "B001", "dong": "T1-1.A1", "canh": "T1-1", "chu_the": "Vivian", "hanh_dong": "presses the notice onto the needle box",
                     "vat": "PayrollNotice, NeedleBox", "tay": "RIGHT", "ket_qua": "Nora's reaching hand is blocked",
                     "kw": "presses|pressing + notice + needle box|NeedleBox", "hinh_hoc": {"obj": "Worktable", "side": "E"}, "clip": "", "shot": ""},
    "Sổ nhân vật cảnh": {"canh": "T1-1", "ten": "Nora", "trang_phuc": "worn black shirt|black frayed", "mang": "needle box", "cam": "tape measure",
                         "khac": "ring on LEFT ring finger", "nguon": "HO_SO"},
    "Số liệu": {"ma": "N01", "canh": "T1-1", "noi_dung": "twelve artisans' deductions", "so": 12, "mau": r"(?i)twelve rows|12 rows",
                "clip": "T1C01", "nguon": "T1-1.A2"},
    "Hiện diện": {"canh": "T1-1", "ten": "Caleb", "tu_dau": "Không", "vao": "T1-1.A3", "ra": "", "loi": "walks in from the south", "nguon": "T1-1.A3"},
    "Điểm mơ hồ": {"ma": "M01", "canh": "T1-1", "dong": "T1-1.A1", "mo_ho": "Váy sửa ở bàn hay ở ma-nơ-canh?",
                   "mac_dinh": "Váy ở trên ma-nơ-canh; Nora sửa gấu tại ma-nơ-canh", "tra_loi": "", "trang_thai": "Chưa trả lời"},
    "Sổ trạng thái": {"ma": "S001", "canh": "T1-1", "clip": "T1C01", "shot": "3", "giay": 7.5, "thuc_the": "Caleb", "su_kien": "VAO",
                      "tac_nhan": "Caleb", "nguyen_nhan": "T1-1.A3", "cach": "walks in through the south door",
                      "kw": "steps in|walks in", "nguon": "T1-1.A3"},
    "Ngoại lệ": {"ma_loi": "C20", "vi_tri": "S012", "ly_do": "Kịch bản: Nora nghe tiếng đổ và quay lại sau 3 s vì đang cúi nhặt; người dùng duyệt", "duyet": "Đã duyệt"},
    "Phiếu đối chiếu": {"dong": "T1-1.A1", "clip": "T1C01", "shot": "1", "moc": "0-2.4", "ket_qua": "Lệch",
                        "bang_chung": "khung 1-2 s: tay trái Nora ở gấu váy, chưa vươn tới hộp kim", "phan_loai": "Prompt", "cach_sua": "...", "nhan_qua": "Đổi chỗ"},
}


def style(c, bold=False, fill=None):
    c.font = Font(name=FONT, size=10, bold=bold)
    c.alignment = Alignment(wrap_text=True, vertical="top")
    c.border = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
    if fill:
        c.fill = PatternFill("solid", fgColor=fill)


def ensure(wb, name):
    spec = L.TABS[name]
    if name in wb.sheetnames:
        ws = wb[name]
        have = {ws.cell(3, c).value for c in range(1, ws.max_column + 1)}
        for i, col in enumerate(spec["cols"], start=1):   # ver 24: file cũ thiếu cột mới thì thêm tiêu đề
            if col not in have and ws.cell(3, i).value is None:
                style(ws.cell(3, i, col), bold=True, fill="D9E1F2")
                ws.column_dimensions[get_column_letter(i)].width = spec["w"][i - 1]
        return ws
    ws = wb.create_sheet(name)
    ws["A1"] = name.upper()
    ws["A1"].font = Font(name=FONT, size=12, bold=True)
    ws["A2"] = spec["note"]
    ws["A2"].font = Font(name=FONT, size=9, italic=True)
    for i, col in enumerate(spec["cols"], start=1):
        style(ws.cell(3, i, col), bold=True, fill="D9E1F2")
        ws.column_dimensions[get_column_letter(i)].width = spec["w"][i - 1]
    ws.freeze_panes = "A4"
    return ws


def cell_value(v):
    if isinstance(v, (dict, list)):
        return json.dumps(v, ensure_ascii=False)
    return v


def cmd_add(a):
    name = SHORT[a.tab]
    wb = load_workbook(a.file)
    ws = ensure(wb, name)
    spec = L.TABS[name]
    rows = json.load(open(a.json, encoding="utf-8")) if os.path.exists(a.json) else json.loads(a.json)
    if a.replace and ws.max_row >= 4:
        ws.delete_rows(4, ws.max_row - 3)
    r = max(ws.max_row, 3) + 1
    for row in rows:
        unknown = [k for k in row if k not in spec["keys"]]
        if unknown:
            sys.exit(f"Khóa lạ {unknown} trong tab {name}; khóa hợp lệ: {spec['keys']}")
        for i, k in enumerate(spec["keys"], start=1):
            style(ws.cell(r, i, cell_value(row.get(k, ""))))
        r += 1
    wb.save(a.file)
    print(f"Đã thêm {len(rows)} dòng vào tab '{name}'")


def cmd_set(a):
    name = SHORT[a.tab]
    wb = load_workbook(a.file)
    if name not in wb.sheetnames:
        sys.exit(f"Chưa có tab '{name}'")
    ws = ensure(wb, name)
    spec = L.TABS[name]
    fields = json.loads(a.json)
    want = a.id.split("|")
    found = 0
    for r in range(4, ws.max_row + 1):
        vals = [str(ws.cell(r, i + 1).value or "") for i in range(len(want))]
        if vals == want:
            found += 1
            for k, v in fields.items():
                if k not in spec["keys"]:
                    sys.exit(f"Khóa lạ {k}")
                ws.cell(r, spec["keys"].index(k) + 1, cell_value(v))
    if not found:
        sys.exit(f"Không thấy dòng '{a.id}' trong tab '{name}'")
    wb.save(a.file)
    print(f"Đã sửa {found} dòng trong tab '{name}'")


def cmd_show(a):
    wb = load_workbook(a.file)
    for name in L.TABS:
        rows = L.sheet_rows(wb, name)
        print(f"{name}: " + ("(chưa có tab)" if rows is None else f"{len(rows)} dòng"))


def cmd_mau(a):
    name = SHORT[a.tab]
    print(json.dumps([SAMPLE[name]], ensure_ascii=False, indent=1))


KIND_GUESS = [("VAO", r"steps? in|enters?|walks? in|comes? in|arrives?|swings? open and .* enters"),
              ("ROI", r"leaves?|walks? out|exits?|steps? out|departs?"),
              ("DUA", r"hands?|gives?|passes?|slides? .* (to|toward)"),
              ("CAM", r"picks? up|takes?|grabs?|lifts?|holds? out|clasps?"),
              ("DAT", r"places?|puts?|sets? down|lays?|drops?|lowers? .* onto"),
              ("DOI_TRANG_THAI", r"opens?|closes?|pulls? .* closed|switches?|lights?|extinguish\w*"),
              ("DOI_TU_THE", r"sits?|stands? up|rises?|kneels?|crouch\w*|bends?"),
              ("DI_CHUYEN", r"walks?|runs?|crosses?|moves?|steps?|goes?")]


def cmd_draft(a):
    """Nháp Sổ trạng thái từ sự kiện `moves` trong tab Đặc tả (ver 23). Chỉ ghi ra file JSON; người dùng điền nguyên nhân, nguồn rồi mới `add`."""
    import re
    wb = load_workbook(a.file)
    specs = L.specs(wb)
    rows, n = [], 0
    for cid in sorted(specs, key=L.clip_order):
        sp = specs[cid]
        for sh in sorted(sp.get("shots", []), key=lambda z: z["n"]):
            for e in sh.get("events") or []:
                for who in e.get("moves") or []:
                    kws = e.get("kw") or []
                    kw = kws[0] if kws else ""
                    kind = next((k for k, rx in KIND_GUESS if re.search(rx, kw, re.I)), "DI_CHUYEN")
                    m = re.search(r"(?i)\bAt\s+([\d.]+)\s*s\b[^.]*?" + re.escape(kw.split()[0]) if kw else r"$^", sh.get("action", ""))
                    giay = float(m.group(1).rstrip(".")) if m else sh.get("t0", 0.0)
                    n += 1
                    rows.append({"ma": f"S{n:03d}", "canh": sp.get("canh", ""), "clip": cid, "shot": str(sh["n"]), "giay": giay, "thuc_the": who,
                                 "su_kien": kind, "tac_nhan": who, "nguyen_nhan": "CAN_BO_SUNG (mã dòng kịch bản hoặc S###)",
                                 "cach": kw, "kw": "|".join(kws), "nguon": "CAN_BO_SUNG (mã dòng kịch bản hoặc de-xuat-toi-thieu)"})
    json.dump(rows, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Đã nháp {len(rows)} dòng vào {a.out}. Kiểm lại Sự kiện đoán theo từ khóa, điền Nguyên nhân và Nguồn (thay CAN_BO_SUNG), rồi: so_bo_canh.py add FILE --tab trang-thai --json {a.out}")
    print("Nháp chỉ phủ sự kiện `moves` của Đặc tả; ROI, NGOAI_KHUNG, PHAN_UNG, BIET, tiếng động vẫn phải tự thêm.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sp = sub.add_parser("add"); sp.add_argument("file"); sp.add_argument("--tab", required=True, choices=SHORT); sp.add_argument("--json", required=True)
    sp.add_argument("--replace", action="store_true"); sp.set_defaults(fn=cmd_add)
    sp = sub.add_parser("set"); sp.add_argument("file"); sp.add_argument("--tab", required=True, choices=SHORT); sp.add_argument("--id", required=True)
    sp.add_argument("--json", required=True); sp.set_defaults(fn=cmd_set)
    sp = sub.add_parser("show"); sp.add_argument("file"); sp.set_defaults(fn=cmd_show)
    sp = sub.add_parser("mau"); sp.add_argument("--tab", required=True, choices=SHORT); sp.set_defaults(fn=cmd_mau)
    sp = sub.add_parser("draft-trang-thai"); sp.add_argument("file"); sp.add_argument("--out", required=True); sp.set_defaults(fn=cmd_draft)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
