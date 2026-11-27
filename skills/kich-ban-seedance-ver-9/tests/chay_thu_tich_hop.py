# -*- coding: utf-8 -*-
"""Thử cả chuỗi kịch bản trên file xlsx giả: python tests/chay_thu_tich_hop.py (thoát mã 1 nếu hỏng)."""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(HERE, "..", "scripts")
A = os.path.join(HERE, "..", "assets")
sys.path.insert(0, S)
import kb_lib as K
bad = 0


def run(*args):
    return subprocess.run([sys.executable, *args], capture_output=True, text=True, encoding="utf-8")


def case(name, cond, info=""):
    global bad
    print(("OK  " if cond else "HỎNG"), name, info if not cond else "")
    bad += (not cond)


tmp = tempfile.mkdtemp()
x = os.path.join(tmp, "t.xlsx")
r = run(os.path.join(S, "state_tool.py"), "init", x, "--project", "Thu", "--lang", "EN", "--sens", "VUA")
case("state_tool init tạo trạng thái", r.returncode == 0, r.stderr[-200:])
st = json.load(open(os.path.join(A, "mau_state.json"), encoding="utf-8"))
K.save_state(x, st)
r = run(os.path.join(S, "state_tool.py"), "blocks", x, "--n", "80")
case("state_tool blocks chia 80 tập", "(1, 1, 10)" in r.stdout, r.stdout + r.stderr)
r = run(os.path.join(S, "kiem_tap.py"), os.path.join(A, "mau_tap.md"))
case("kiem_tap: tập mẫu 0 lỗi E", "0 lỗi E" in r.stdout, r.stdout)
r = run(os.path.join(S, "state_tool.py"), "add-script", x, "--file", os.path.join(A, "mau_tap.md"))
case("add-script nhúng tập mẫu", "Đã nhúng tập 2" in r.stdout, r.stdout + r.stderr)
st2 = K.load_state(x)
case("add-script ghi ngoai_dau của Baker", st2["episodes"]["2"].get("ngoai_dau") == ["Baker"], str(st2["episodes"]["2"].get("ngoai_dau")))
r = run(os.path.join(S, "state_tool.py"), "export-tabs", x)
case("export-tabs ghi Kịch bản tổng", "Kịch bản tổng" in r.stdout, r.stdout + r.stderr)
from openpyxl import load_workbook
wb = load_workbook(x)
case("tab phụ bị ẩn, Kịch bản tổng hiện", wb["Kịch bản T2"].sheet_state == "hidden" and wb["Kịch bản tổng"].sheet_state == "visible")
r = run(os.path.join(S, "kiem_ban_do.py"), x)
case("kiem_ban_do chạy được", "mục cần xem" in r.stdout, r.stdout + r.stderr)
r = run(os.path.join(S, "state_injection.py"), x, "--tap", "3")
case("state_injection in khối thoát tập trước", "Khối thoát tập 2" in r.stdout and "hien_dien" in r.stdout, r.stdout[:300] + r.stderr)
# B13: LIEN_MACH mà người ngoài phòng lệch
st3 = K.load_state(x)
st3["episodes"]["2"]["ngoai_cuoi"] = ["Baker"]
st3["episodes"]["3"] = {"loai_tap": "03", "cau_treo": "SU_THAT_NUA_VOI", "kieu_mo": "CUT", "ngoai_dau": []}
st3["episodes"]["2"]["kieu_mo"] = "LIEN_MACH"
K.save_state(x, st3)
r = run(os.path.join(S, "kiem_ban_do.py"), x)
case("B13 bắt người ngoài phòng cuối T2 khác đầu T3 (LIEN_MACH)", "B13" in r.stdout, r.stdout)
# E24: khung cuối thật lệch khối khởi tạo
from openpyxl import load_workbook as _lw
wbx = _lw(x)
ws = wbx.create_sheet("Khung cuối thật")
for c_, h in enumerate(["Clip", "Nhân vật", "Trong/Ngoài khung", "Tay trái", "Tay phải", "Vị trí (x,y)", "Tư thế", "Ghi chú"], 1):
    ws.cell(row=3, column=c_, value=h)
rows_ = [["T1C09", "Nora", "TRONG", "BatLua", "-", "0,-0.3", "cúi gập", ""], ["T1C09", "Damian", "TRONG", "-", "->Nora", "0,0.1", "ngồi", ""], ["T1C09", "Baker", "NGOAI", "-", "-", "", "ngoài", ""]]
for r_, row in enumerate(rows_, 4):
    for c_, v in enumerate(row, 1):
        ws.cell(row=r_, column=c_, value=v)
wbx.save(x)
r = run(os.path.join(S, "kiem_tap.py"), os.path.join(A, "mau_tap.md"), "--state", x)
case("E24 tay Nora khối khởi tạo lệch khung cuối thật", "E24" in r.stdout, r.stdout)
r = run(os.path.join(S, "state_injection.py"), x, "--tap", "2")
case("state_injection in Khung cuối thật T1C09 và dien_xuat", "Khung cuối thật T1C09" in r.stdout and "Diễn xuất" in r.stdout, r.stdout[:400])
r = run(os.path.join(S, "chia_khoi.py"), "--test")
case("chia_khoi --test đạt", r.returncode == 0, r.stdout)
print("\n", "TẤT CẢ ĐẠT" if not bad else f"{bad} CA HỎNG")
sys.exit(1 if bad else 0)
