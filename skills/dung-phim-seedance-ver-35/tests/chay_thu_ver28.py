# -*- coding: utf-8 -*-
"""Thử ver 28: vật tháo được là đạo cụ (kiem_anh A01 đến A03, kiem_lean L08) và màu hàng ảnh (xlsx_tools).
Chạy: python tests/chay_thu_ver28.py (thoát mã 1 nếu có ca hỏng)."""
import os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(HERE, "..", "scripts")
sys.path.insert(0, S)
from openpyxl import load_workbook
import kiem_anh as KA, kiem_lean as KL, bo_canh_lib as L
import kiem_tat_ca  # noqa: F401
FX = os.path.join(HERE, "fixtures", "valois_v10.xlsx")
bad = 0


def case(name, cond, info=""):
    global bad
    print(("OK  " if cond else "HỎNG"), name, "" if cond else str(info)[-300:])
    bad += (not cond)


def xl(*a):
    return subprocess.run([sys.executable, os.path.join(S, "xlsx_tools.py"), *a], capture_output=True, text=True, encoding="utf-8")


def codes(wb):
    return [c for c, _ in KA.check(wb)]


wb = load_workbook(FX)
case("v10 đạt kiem_anh", KA.check(wb) == [], KA.check(wb))
ws = wb["Ảnh tham chiếu"]
row = {str(ws.cell(r, 3).value): r for r in range(1, ws.max_row + 1)}
case("GangTayElena là đạo cụ có hàng ảnh, trạng thái Cần tạo mới", ws.cell(row["GangTayElena"], 2).value == "Đạo cụ" and ws.cell(row["GangTayElena"], 7).value == "Cần tạo mới")
case("Elena (Cần tạo lại) và GangTayElena tô hồng, Butmay tô xanh",
     ws.cell(row["Elena"], 1).fill.fgColor.rgb[-6:] == "FFC7CE" and ws.cell(row["GangTayElena"], 9).fill.fgColor.rgb[-6:] == "FFC7CE" and ws.cell(row["Butmay"], 5).fill.fgColor.rgb[-6:] == "C6EFCE")
# A01: găng quay lại ảnh Elena
wb = load_workbook(FX)
w = wb["Ảnh tham chiếu"]
w.cell(row["Elena"], 5).value += "\nONE black leather glove on the RIGHT hand."
case("A01 bắt găng trong ảnh nhân vật", "A01" in codes(wb))
# A02: đổi trạng thái không tô lại
wb = load_workbook(FX)
wb["Ảnh tham chiếu"].cell(row["Elena"], 7).value = "Đã duyệt"
case("A02 bắt màu hàng sai trạng thái", "A02" in codes(wb))
# A03: xóa hàng ảnh găng
wb = load_workbook(FX)
wb["Ảnh tham chiếu"].cell(row["GangTayElena"], 3).value = "XoaTen"
case("A03 bắt vật DI_DONG thiếu ảnh", "A03" in codes(wb))
# L08: bỏ dòng @GangTayElena khỏi prompt clip 2
wb = load_workbook(FX)
specs = L.specs(wb)
stations = KL.TM.load_stations_wb(wb)
objs = L.sheet_rows(wb, "Sổ đồ vật") or []
cl = {c["clip"]: c for c in L.video_clips(wb)}
p = cl["T1C02"]["prompt"]
ids = {"Elena", "GangTayElena", "Julian", "Chloe", "Butmay", "PhongkyMaster", "PhongkySau", "PhongkyTrai"}
case("L08 đạt khi đủ @", "L08" not in [c for c, _ in KL.check_lean(p, specs["T1C02"], stations, objs, ids)])
p2 = "\n".join(ln for ln in p.splitlines() if not ln.startswith("@GangTayElena"))
case("L08 bắt thiếu @GangTayElena", "L08" in [c for c, _ in KL.check_lean(p2, specs["T1C02"], stations, objs, ids)])
# update-image tự tô hàng
tmp = tempfile.mkdtemp()
f = os.path.join(tmp, "x.xlsx")
shutil.copy(FX, f)
r = xl("update-image", f, "--ten", "GangTayElena", "--trang-thai", "Đã duyệt")
w = load_workbook(f)["Ảnh tham chiếu"]
case("update-image tô cả hàng xanh", r.returncode == 0 and w.cell(row["GangTayElena"], 9).fill.fgColor.rgb[-6:] == "C6EFCE", r.stdout + r.stderr)
r = xl("update-image", f, "--ten", "Butmay", "--trang-thai", "Cần tạo lại")
w = load_workbook(f)["Ảnh tham chiếu"]
case("update-image tô cả hàng hồng", w.cell(row["Butmay"], 3).fill.fgColor.rgb[-6:] == "FFC7CE")
w2 = load_workbook(f)
w2["Ảnh tham chiếu"].cell(row["Hoso"], 7).value = "Không dùng"
w2.save(f)
xl("recolor-images", f)
w = load_workbook(f)["Ảnh tham chiếu"]
case("recolor-images tô xám Không dùng", w.cell(row["Hoso"], 5).fill.fgColor.rgb[-6:] == "D9D9D9")
shutil.rmtree(tmp, ignore_errors=True)
print("=> " + ("ĐẠT" if not bad else f"{bad} ca hỏng"))
sys.exit(1 if bad else 0)
