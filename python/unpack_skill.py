# -*- coding: utf-8 -*-
"""Giải nén file .skill (zip) vào thư mục skills, an toàn: chặn đường dẫn thoát ra ngoài, một thư mục gốc duy nhất,
phải có SKILL.md và scripts/kiem_prompt.py. In JSON {"id": ...} hoặc {"error": ...}."""
import argparse, json, os, shutil, sys, zipfile


def out(o, code=0):
    sys.stdout.write(json.dumps(o, ensure_ascii=False)); sys.exit(code)


ap = argparse.ArgumentParser()
ap.add_argument("--file", required=True)
ap.add_argument("--dest", required=True)
ap.add_argument("--replace", action="store_true")
a = ap.parse_args()
try:
    z = zipfile.ZipFile(a.file)
except Exception:
    out({"error": "File không phải .skill hợp lệ (không mở được như zip)."}, 2)
names = [n for n in z.namelist() if not n.endswith("/")]
if not names or len(names) > 3000 or sum(i.file_size for i in z.infolist()) > 200 * 1024 * 1024:
    out({"error": "File .skill rỗng hoặc quá lớn."}, 2)
tops = {n.split("/")[0] for n in names}
if len(tops) != 1 or any(".." in n.split("/") or n.startswith("/") or ":" in n.split("/")[0] for n in names):
    out({"error": "File .skill phải có đúng một thư mục gốc và không chứa đường dẫn lạ."}, 2)
sid = tops.pop()
if not all(c.isalnum() or c in "-_." for c in sid):
    out({"error": f"Tên thư mục skill không hợp lệ: {sid}"}, 2)
if f"{sid}/SKILL.md" not in names or f"{sid}/scripts/kiem_prompt.py" not in names:
    out({"error": "Skill thiếu SKILL.md hoặc scripts/kiem_prompt.py, tool chưa nhập được loại skill này."}, 2)
dest = os.path.abspath(a.dest)
target = os.path.join(dest, sid)
if os.path.exists(target):
    if not a.replace:
        out({"error": f"Đã có skill '{sid}'. Chọn 'Ghi đè' nếu muốn thay bằng bản này.", "exists": True}, 2)
    shutil.rmtree(target)
for n in names:
    p = os.path.abspath(os.path.join(dest, n))
    if not p.startswith(dest + os.sep):
        out({"error": "Đường dẫn trong file không an toàn."}, 2)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with z.open(n) as src, open(p, "wb") as dst:
        shutil.copyfileobj(src, dst)
out({"id": sid})
