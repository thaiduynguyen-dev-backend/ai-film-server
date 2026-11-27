# -*- coding: utf-8 -*-
"""Thử chuỗi xlsx của skill dựng ver-7: python tests/chay_thu_xlsx.py (thoát mã 1 nếu hỏng)."""
import json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(HERE, "..", "scripts")
A = os.path.join(HERE, "..", "assets")
bad = 0


def run(*args):
    return subprocess.run([sys.executable, *args], capture_output=True, text=True, encoding="utf-8")


def case(name, cond, info=""):
    global bad
    print(("OK  " if cond else "HỎNG"), name, "" if cond else info[-400:])
    bad += (not cond)


tmp = tempfile.mkdtemp()
x = os.path.join(tmp, "p.xlsx")
from openpyxl import Workbook, load_workbook
wb = Workbook(); wb.active.title = "Nhật ký"; wb.create_sheet("Ảnh tham chiếu"); wb.create_sheet("Kịch bản tổng"); wb.create_sheet("Sổ chuẩn"); wb.save(x)
r = run(os.path.join(S, "xlsx_tools.py"), "set-stations", x, "--location", "SanhChinh", "--json", os.path.join(A, "tram_mau_SanhChinh.json"))
case("set-stations ghi 7 trạm", "7 trạm" in r.stdout, r.stdout + r.stderr)
r = run(os.path.join(S, "tram_may.py"), "--xlsx", x, "--station", "SanhChinhCua", "--people", "Nora=0,-0.3:N;Damian=0,0.1:S")
case("tram_may báo Nora và Damian thẳng hàng với máy ở trạm Cua", "thẳng hàng" in r.stdout, r.stdout + r.stderr)
r = run(os.path.join(S, "tram_may.py"), "--xlsx", x, "--station", "SanhChinhTrai", "--people", "Nora=0,-0.3:N;Damian=0,0.1:S")
case("tram_may: trạm Trai nhìn ngang hông, không che nhau", "thẳng hàng" not in r.stdout and "NGANG HÔNG" in r.stdout, r.stdout + r.stderr)
spec = json.load(open(os.path.join(A, "mau_dac_ta.json"), encoding="utf-8"))
sp = os.path.join(tmp, "spec.json"); json.dump(spec, open(sp, "w", encoding="utf-8"), ensure_ascii=False)
out = os.path.join(tmp, "clips.json")
r = run(os.path.join(S, "sinh_prompt.py"), "--world", os.path.join(A, "the_gioi_mau.json"), "--spec", sp, "--xlsx", x, "--out", out)
case("sinh_prompt sinh 2 clip, kiem_khung 0 lỗi", r.returncode == 0 and "0 lỗi" in r.stdout, r.stdout + r.stderr)
r = run(os.path.join(S, "xlsx_tools.py"), "add-video", x, "--episode", "2", "--json", out)
case("add-video tạo tab Prompt video T2", "Đã tạo tab" in r.stdout, r.stdout + r.stderr)
wb = load_workbook(x)
ws = wb["Prompt video T2"]
hdr = [ws.cell(3, c).value for c in range(1, ws.max_column + 1)]
case("tab video có cột Quy tắc = v9", "Quy tắc" in hdr and ws.cell(4, hdr.index("Quy tắc") + 1).value == "v9")
r = run(os.path.join(S, "kiem_prompt.py"), "--xlsx", x, "--tab", "Prompt video T2", "--space", "closed", "--at-rule", "references")
case("kiem_prompt: 0 ERROR trên prompt sinh ra", "ERROR" not in r.stdout, r.stdout[-500:])
r = run(os.path.join(S, "kiem_goc_may.py"), "--xlsx", x)
case("kiem_goc_may: 0 lỗi", "=> 0 lỗi" in r.stdout, r.stdout[-400:])
r = run(os.path.join(S, "kiem_noi_clip.py"), "--xlsx", x)
case("kiem_noi_clip: T2C01 sang T2C02 không ERROR", "ERROR" not in r.stdout, r.stdout[-400:])
# clip cũ (v4) không bị kiểm khung
old = json.load(open(out, encoding="utf-8")); old[0]["quy_tac"] = "v4"; old[0]["prompt"] = old[0]["prompt"].replace("In frame:", "In frame: ").replace("LEFT hand", "hand")
op = os.path.join(tmp, "old.json"); json.dump(old[:1], open(op, "w", encoding="utf-8"), ensure_ascii=False)
r = run(os.path.join(S, "xlsx_tools.py"), "add-video", x, "--episode", "1", "--json", op)
r = run(os.path.join(S, "kiem_prompt.py"), "--xlsx", x, "--tab", "Prompt video T1", "--space", "closed", "--at-rule", "references")
case("clip quy tắc v4: không báo lỗi khung hình (K)", " K0" not in r.stdout and "K02" not in r.stdout and "K03" not in r.stdout, r.stdout[-500:])
# add-frame và apply-visibility
fr = [{"clip": "T2C07", "nhan_vat": "Baker", "khung": "TRONG", "tay_trai": "-", "tay_phai": "-", "xy": "2.2,-3.4", "tu_the": "đứng"}]
fp = os.path.join(tmp, "fr.json"); json.dump(fr, open(fp, "w", encoding="utf-8"), ensure_ascii=False)
r = run(os.path.join(S, "xlsx_tools.py"), "add-frame", x, "--json", fp)
case("add-frame ghi Khung cuối thật", "Đã ghi 1 dòng" in r.stdout, r.stdout + r.stderr)
r = run(os.path.join(S, "xlsx_tools.py"), "apply-visibility", x)
wb = load_workbook(x)
case("apply-visibility: chỉ hiện Ảnh, Voice (nếu có), Kịch bản tổng, Prompt video",
     wb["Nhật ký"].sheet_state == "hidden" and wb["Kịch bản tổng"].sheet_state == "visible" and wb["Prompt video T2"].sheet_state == "visible" and wb["Khung cuối thật"].sheet_state == "hidden")
# K13 trong sinh_prompt (diễn lại sự kiện) và đuôi tham chiếu
r = run(os.path.join(S, "sinh_prompt.py"), "--world", os.path.join(A, "the_gioi_mau.json"), "--spec", sp, "--xlsx", x)
case("sinh_prompt: clip mẫu có đuôi", "(có đuôi)" in r.stdout and "kiem_khung 0 lỗi" in r.stdout, r.stdout[-600:])
bad_spec = json.load(open(sp, encoding="utf-8"))
bad_spec[0]["shots"][-1]["action"] += " At 9.0 s the double door swings inward again."
bp = os.path.join(tmp, "bad.json"); json.dump(bad_spec, open(bp, "w", encoding="utf-8"), ensure_ascii=False)
r = run(os.path.join(S, "sinh_prompt.py"), "--world", os.path.join(A, "the_gioi_mau.json"), "--spec", bp, "--xlsx", x)
case("sinh_prompt: K13 bắt diễn lại sự kiện cửa mở", "K13" in r.stdout and r.returncode == 1, r.stdout[-500:])
r = run(os.path.join(S, "kiem_nhip.py"), "--xlsx", x, "--tab", "Prompt video T2")
case("kiem_nhip tách đuôi khỏi thời lượng truyện", "đuôi" in r.stdout, r.stdout[-500:])
# kiem_nhip, bo_cuc, nhap_kich_ban
r = run(os.path.join(S, "kiem_nhip.py"), "--xlsx", x, "--tab", "Prompt video T2")
case("kiem_nhip in TỔNG shot và thoại", "TỔNG:" in r.stdout, r.stdout + r.stderr)
r = run(os.path.join(S, "bo_cuc.py"), "--room", "N=7.5,S=-7.5,W=-5,E=5", "--cam", "4.5,-0.4", "--look", "0,-0.1", "--lens", "35", "--people", "Nora=0,-0.3;Damian=0,0.1", "--face", "Nora=N;Damian=S")
case("bo_cuc in thứ tự trái đến phải và bên của tay", "Thứ tự trái đến phải" in r.stdout and "Bên khung hình của tay" in r.stdout, r.stdout + r.stderr)
wb = load_workbook(x)
ws = wb.create_sheet("Kịch bản T2")
ws["A1"] = "KỊCH BẢN TẬP 2"
cell = ws.cell(row=3, column=1, value=open(os.path.join(A, "mau_tap_kich_ban.md"), encoding="utf-8").read())
cell.data_type = "s"
wb.save(x)
r = run(os.path.join(S, "nhap_kich_ban.py"), "--xlsx", x, "--tap", "2")
case("nhap_kich_ban có mục 0, 3b, CẦN XÁC NHẬN", "## 0." in r.stdout and "## 3b" in r.stdout and "CẦN XÁC NHẬN" in r.stdout, r.stdout[:500] + r.stderr)
case("nhap_kich_ban đọc Khung cuối thật (Baker vào không cần khung cuối)", "ERROR" not in r.stdout.split("## 1.")[0] or "giả định" in r.stdout.split("## 1.")[0], r.stdout.split("## 1.")[0][:500])
print("\n", "TẤT CẢ ĐẠT" if not bad else f"{bad} CA HỎNG")
sys.exit(1 if bad else 0)
