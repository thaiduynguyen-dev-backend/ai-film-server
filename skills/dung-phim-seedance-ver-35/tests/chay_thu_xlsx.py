import re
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
r = run(os.path.join(S, "sinh_prompt.py"), "--world", os.path.join(A, "the_gioi_mau.json"), "--spec", sp, "--xlsx", x, "--full", "--out", out)
case("sinh_prompt sinh 2 clip, kiem_khung 0 lỗi", r.returncode == 0 and "ĐẠT" in r.stdout, r.stdout + r.stderr)
_cl = json.load(open(out, encoding="utf-8")); _cl = _cl if isinstance(_cl, list) else _cl["clips"]
case("ver 22: HARD RULES đếm người theo từng shot, không còn 'Exactly N people' toàn video",
     all("People visible per shot" in c["prompt"] and "Exactly" not in c["prompt"].split("HARD RULES")[1].split("people")[0][-12:] for c in _cl) and
     all(re.search(r"shot 1: \w+", c["prompt"]) for c in _cl), _cl[0]["prompt"][-1500:])
r = run(os.path.join(S, "xlsx_tools.py"), "add-video", x, "--episode", "2", "--json", out)
case("add-video tạo tab Prompt video T2", "Đã tạo tab" in r.stdout, r.stdout + r.stderr)
wb = load_workbook(x)
ws = wb["Prompt video T2"]
hdr = [ws.cell(3, c).value for c in range(1, ws.max_column + 1)]
case("tab video có cột Quy tắc = v18", "Quy tắc" in hdr and ws.cell(4, hdr.index("Quy tắc") + 1).value == "v18")
r = run(os.path.join(S, "kiem_prompt.py"), "--xlsx", x, "--tab", "Prompt video T2", "--space", "closed", "--at-rule", "references")
case("kiem_prompt: 0 lỗi trên prompt sinh ra", "ERROR" not in r.stdout, r.stdout[-500:])
case("add-video ghi tab ẩn Đặc tả", "Đặc tả" in load_workbook(x).sheetnames and load_workbook(x)["Đặc tả"].sheet_state == "hidden")
r = run(os.path.join(S, "kiem_noi_clip.py"), "--xlsx", x)
case("kiem_noi_clip: T2C01 sang T2C02 không ERROR", "ERROR" not in r.stdout, r.stdout[-400:])
# add-frame và apply-visibility
fr = [{"clip": "T2C07", "nhan_vat": "Baker", "khung": "TRONG", "tay_trai": "-", "tay_phai": "-", "xy": "2.2,-3.4", "tu_the": "đứng"}]
fp = os.path.join(tmp, "fr.json"); json.dump(fr, open(fp, "w", encoding="utf-8"), ensure_ascii=False)
r = run(os.path.join(S, "xlsx_tools.py"), "add-frame", x, "--json", fp)
case("add-frame ghi Khung cuối thật", "Đã ghi 1 dòng" in r.stdout, r.stdout + r.stderr)
r = run(os.path.join(S, "xlsx_tools.py"), "apply-visibility", x)
wb = load_workbook(x)
case("apply-visibility: ẩn Nhật ký và Khung cuối thật, hiện Prompt video",
     wb["Nhật ký"].sheet_state == "hidden" and wb["Prompt video T2"].sheet_state == "visible" and wb["Khung cuối thật"].sheet_state == "hidden")
# K13 trong sinh_prompt (diễn lại sự kiện) và đuôi tham chiếu
r = run(os.path.join(S, "sinh_prompt.py"), "--world", os.path.join(A, "the_gioi_mau.json"), "--spec", sp, "--xlsx", x, "--full")
case("sinh_prompt: clip mẫu có đuôi", "(có đuôi)" in r.stdout and "ĐẠT" in r.stdout, r.stdout[-600:])
bad_spec = json.load(open(sp, encoding="utf-8"))
bad_spec[0]["shots"][-1]["action"] += " At 9.0 s he steps through the doorway again."
bp = os.path.join(tmp, "bad.json"); json.dump(bad_spec, open(bp, "w", encoding="utf-8"), ensure_ascii=False)
r = run(os.path.join(S, "sinh_prompt.py"), "--world", os.path.join(A, "the_gioi_mau.json"), "--spec", bp, "--xlsx", x, "--full")
case("sinh_prompt: K13 bắt diễn lại sự kiện cửa mở", "K13" in r.stdout and r.returncode == 1, r.stdout[-500:])
r = run(os.path.join(S, "kiem_nhip.py"), "--xlsx", x, "--tab", "Prompt video T2")
case("kiem_nhip tách đuôi khỏi thời lượng truyện", "đuôi" in r.stdout, r.stdout[-500:])
# kiem_nhip, bo_cuc
r = run(os.path.join(S, "kiem_nhip.py"), "--xlsx", x, "--tab", "Prompt video T2")
case("kiem_nhip in TỔNG shot và thoại", "TỔNG:" in r.stdout, r.stdout + r.stderr)
r = run(os.path.join(S, "bo_cuc.py"), "--room", "N=7.5,S=-7.5,W=-5,E=5", "--cam", "4.5,-0.4", "--look", "0,-0.1", "--lens", "35", "--people", "Nora=0,-0.3;Damian=0,0.1", "--face", "Nora=N;Damian=S")
case("bo_cuc in thứ tự trái đến phải và bên của tay", "Thứ tự trái đến phải" in r.stdout and "Bên khung hình của tay" in r.stdout, r.stdout + r.stderr)

# ver 21: chỉ hiện Ảnh, Voice, Prompt video; ẩn cột phụ
vx = os.path.join(tmp, "vis.xlsx")
wv = Workbook(); wv.active.title = "Nhật ký"
a = wv.create_sheet("Ảnh tham chiếu")
for i, h in enumerate(["STT", "Tên asset", "Loại", "Đính kèm khi tạo", "Prompt ảnh (EN)", "Tỉ lệ", "Trạng thái", "Dữ liệu ghi từ ảnh", "Ghi chú duyệt / Prompt sửa"], 1):
    a.cell(3, i, h)
b = wv.create_sheet("Prompt video T1")
for i, h in enumerate(["Clip", "Cảnh", "Thời lượng (s)", "Số shot", "Tham chiếu đính kèm (theo thứ tự)", "Audio đính kèm", "Ảnh đầu", "Prompt (EN)", "Trạng thái đầu clip", "Trạng thái", "Kết quả tạo và lỗi", "Phản biện"], 1):
    b.cell(3, i, h)
wv.create_sheet("Sổ trạng thái"); wv.create_sheet("Báo cáo đầu vào"); wv.save(vx)
r = run(os.path.join(S, "xlsx_tools.py"), "apply-visibility", vx)
w2 = load_workbook(vx)
vis = [w.title for w in w2 if w.sheet_state == "visible"]
case("apply-visibility: chỉ hiện Ảnh và Prompt video (Voice chưa có)", vis == ["Ảnh tham chiếu", "Prompt video T1"], str(vis))
ha = sorted(k for k, d in w2["Ảnh tham chiếu"].column_dimensions.items() if d.hidden)
hb = sorted(k for k, d in w2["Prompt video T1"].column_dimensions.items() if d.hidden)
case("apply-visibility: ẩn cột phụ của Ảnh (STT, Loại, Tỉ lệ, Dữ liệu ghi từ ảnh)", ha == ["A", "C", "F", "H"], str(ha))
case("apply-visibility: ẩn cột phụ của Prompt video (Cảnh, Số shot, Trạng thái đầu clip, Phản biện)", hb == ["B", "D", "I", "L"], str(hb))

# ver 21: bảng chia clip và shot của Dreamina
parsed = {"episodes": [{"n": 1, "title": "t", "scenes": [{"id": "T1-1", "items": [
    {"type": "dialogue", "id": "T1-1.D1", "text": "Finish this first."}, {"type": "dialogue", "id": "T1-1.D2", "text": "Nora, don't do this."}]}]}]}
pj = os.path.join(tmp, "parsed.json"); json.dump(parsed, open(pj, "w", encoding="utf-8"))
tb = os.path.join(tmp, "bang.txt")
open(tb, "w", encoding="utf-8").write("| Clip | Shot | Giây | Loại shot | Nội dung |\n|---|---|---|---|---|\n| 1 | 1A | 4 | Trung | Vivian: \u201cFinish this first.\u201d |\n| | 1B | 5 | Cận | Caleb: \"Nora, don't do this.\" |\n")
r = run(os.path.join(S, "doc_kich_ban.py"), "dreamina", pj, "1", "--bang", tb)
case("dreamina: bảng đúng nguyên văn thì ĐẠT", r.returncode == 0 and "1 clip, 2 shot" in r.stdout, r.stdout + r.stderr)
open(tb, "w", encoding="utf-8").write("| Clip | Shot | Giây | Loại shot | Nội dung |\n|---|---|---|---|---|\n| 1 | 1A | 0.5 | Trung | Vivian: \"Finish this first.\" |\n| | 1B | 5 | Cận | Caleb: \"Nora do this.\" |\n")
r = run(os.path.join(S, "doc_kich_ban.py"), "dreamina", pj, "1", "--bang", tb)
case("dreamina: bắt thoại sai nguyên văn, thoại thiếu và shot quá ngắn so với lời", r.returncode == 1 and "không có nguyên văn" in r.stdout and "không có trong bảng" in r.stdout and "cần ít nhất" in r.stdout, r.stdout + r.stderr)
print("\n", "TẤT CẢ ĐẠT" if not bad else f"{bad} CA HỎNG")
sys.exit(1 if bad else 0)
