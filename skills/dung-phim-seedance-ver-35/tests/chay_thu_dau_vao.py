# -*- coding: utf-8 -*-
"""Thử đọc đầu vào (kịch bản Trung-Anh và Anh thuần), nhúng xlsx, so thoại, chữ trên hình: python tests/chay_thu_dau_vao.py"""
import json, os, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(H, "..", "scripts")
bad = 0


def run(*a):
    return subprocess.run([sys.executable] + list(a), capture_output=True, text=True)


def case(name, ok, info=""):
    global bad
    print("OK  " if ok else "HỎNG", name, "" if ok else "\n" + str(info))
    bad += (not ok)


tmp = tempfile.mkdtemp()
# --- Trung-Anh
r = run(os.path.join(S, "doc_kich_ban.py"), "report", "--script", os.path.join(H, "mau", "zh_en.txt"), "--out", os.path.join(tmp, "zh.json"))
case("zh_en: 2 tập, 3 cảnh, 3 dòng thoại người thật + vo", "2 tập, 3 cảnh" in r.stdout and "4 dòng thoại" in r.stdout, r.stdout[:600] + r.stderr)
case("zh_en: nhận ra hành động Trung, thoại Anh", "hành động Trung, thoại Anh" in r.stdout, r.stdout[:400])
case("zh_en: nhận tag vo và cách nói", "'vo': 1" in r.stdout and "压低声音" in r.stdout, r.stdout[:500])
case("zh_en: báo người nói chưa có tên (保安)", "保安" in r.stdout and "CHƯA CÓ TÊN" in r.stdout, r.stdout)
case("zh_en: 1 chữ trong cảnh, 1 thẻ thời gian", "1 chữ trong cảnh, 1 thẻ thời gian" in r.stdout, r.stdout)
case("zh_en: thẻ thời gian làm cảnh sau CAT, tập 2 liền mạch", "T1 → T2: LIEN_TIEP" in r.stdout, r.stdout)
d = json.load(open(os.path.join(tmp, "zh.json"), encoding="utf-8"))["parsed"]
sc = {s["id"]: s for e in d["episodes"] for s in e["scenes"]}
case("zh_en: cảnh 1-2 là CAT (có thẻ thời gian, đổi nơi)", sc["T1-2"]["continuity"] == "CAT" and sc["T1-1"]["continuity"] == "BAT_DAU")
case("zh_en: slug Trung đọc đúng giờ và nội/ngoại", sc["T1-1"]["tod"] == "night" and sc["T1-1"]["int_ext"] == "int" and sc["T1-2"]["int_ext"] == "ext")
# --- Anh
r = run(os.path.join(S, "doc_kich_ban.py"), "report", "--script", os.path.join(H, "mau", "en.txt"), "--out", os.path.join(tmp, "en.json"))
case("en: 2 tập, 3 cảnh, 4 dòng thoại", "2 tập, 3 cảnh" in r.stdout and "4 dòng thoại" in r.stdout, r.stdout[:500])
case("en: nhận V.O., PHONE, O.S.", "V.O." in r.stdout and "PHONE" in r.stdout and "O.S." in r.stdout, r.stdout[:600])
case("en: tập 1 sang tập 2 liền mạch cùng hành lang", "T1 → T2: LIEN_TIEP" in r.stdout, r.stdout)
case("en: không bịa là nội cảnh khi không có INT/EXT", "Tất cả nội cảnh: không" in r.stdout, r.stdout[:300])
r = run(os.path.join(S, "doc_kich_ban.py"), "report", "--script", os.path.join(H, "mau", "en_prompt_format.txt"))
case("en_prompt_format: INT, địa điểm, giờ, cast, thẻ và chữ", "Print Shop" in r.stdout and "tối đa 2 người có tên" in r.stdout and "1 chữ trong cảnh, 1 thẻ thời gian" in r.stdout and "Tất cả nội cảnh: có" in r.stdout, r.stdout)
# --- xlsx + so thoại + chữ
x = os.path.join(tmp, "p.xlsx")
run(os.path.join(S, "xlsx_tools.py"), "init", x, "--title", "Thử")
run(os.path.join(S, "doc_kich_ban.py"), "rows", os.path.join(tmp, "zh.json"), "--out", os.path.join(tmp, "rows.json"))
run(os.path.join(S, "doc_kich_ban.py"), "onscreen", os.path.join(tmp, "zh.json"), "--out", os.path.join(tmp, "txt.json"))
r1 = run(os.path.join(S, "xlsx_tools.py"), "add-parsed", x, "--json", os.path.join(tmp, "rows.json"))
r2 = run(os.path.join(S, "xlsx_tools.py"), "add-onscreen", x, "--json", os.path.join(tmp, "txt.json"))
case("xlsx: add-parsed và add-onscreen", "Đã ghi" in r1.stdout and "Đã ghi 2 dòng" in r2.stdout, r1.stdout + r1.stderr + r2.stdout + r2.stderr)
run(os.path.join(S, "xlsx_tools.py"), "set-glossary", x, "--json", '[{"goc":"保安","en":"SecurityGuard","loai":"Nhân vật"}]')
from openpyxl import load_workbook
wb = load_workbook(x)
ws = wb.create_sheet("Prompt video T1")
for c, h in enumerate(["Clip", "Cảnh", "Thời lượng (s)", "Số shot", "Tham chiếu đính kèm (theo thứ tự)", "Audio đính kèm", "Ảnh đầu", "Shot list", "Prompt (EN)"], 1):
    ws.cell(3, c, h)
good = ("x\n\nTIMELINE\n0-4s | Shot 1, close-up of Lina. Camera: push-in.\nAt 0.5 s Lina says {Open the door.} At 2.0 s Victor Hale says {You don't have the right to be here, and you know it.}\nEnd state (in motion): x\n\n"
        "SOUND\nx\n")
good = good.replace("x\n\nTIMELINE", "ON-SCREEN TEXT\nRender each text below exactly as written.\nTXT-01 | the phone screen | \"Meeting moved to 9 PM. Come alone.\"\n\nTIMELINE", 1)
bad_txt = good.replace("Open the door.", "Open the door right now.").replace("Come alone.", "Come alone!")
ws.cell(4, 1, "T1C01"); ws.cell(4, 9, good)
ws.cell(5, 1, "T1C02"); ws.cell(5, 9, bad_txt)
wb.save(x)
r = run(os.path.join(S, "so_thoai.py"), "--xlsx", x, "--tap", "1")
case("so_thoai: bắt thoại sai nguyên văn ở T1C02", "[ERROR] D01 T1C02" in r.stdout and "Open the door right now" in r.stdout and r.returncode == 1, r.stdout)
case("so_thoai: bắt chữ trên hình sai ở T1C02", "chữ trên hình" in r.stdout and "Come alone!" in r.stdout, r.stdout)
case("so_thoai: T1C01 đúng, không ERROR", "[ERROR] D01 T1C01" not in r.stdout, r.stdout)
case("so_thoai: báo dòng thoại chưa đọc (保安 vo, Lina câu cuối)", "chưa clip nào đọc" in r.stdout, r.stdout)
r = run(os.path.join(S, "doc_kich_ban.py"), "plan", os.path.join(tmp, "zh.json"), "1")
case("plan: in bảng chia thời lượng, mỗi clip 4 đến 15 s", "BẢNG CHIA THỜI LƯỢNG TẬP 1" in r.stdout and "TỔNG:" in r.stdout, r.stdout + r.stderr)
print("\n", "TẤT CẢ ĐẠT" if not bad else f"{bad} CA HỎNG")
sys.exit(1 if bad else 0)
