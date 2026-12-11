# -*- coding: utf-8 -*-
"""Cầu nối nhập kịch bản: đọc file xlsx do skill dựng phim ver 35 xuất (tab "Prompt video T{N}", ảnh, voice...),
kiểm prompt bằng bộ kiểm của skill và trả kết quả dạng JSON cho backend. Logic nằm ở import_v20.py (tên cũ, giữ để khỏi đổi đường dẫn).

Dùng:  python import_tap.py --skills DIR_SKILL_DUNG_PHIM --xlsx FILE.xlsx [--tap N]
Thoát mã 0 và in JSON ở stdout. Lỗi đọc: in {"error": "..."} và thoát mã 2.
"""
import argparse
import json
import os
import sys


def fail(msg, code=2):
    sys.stdout.write(json.dumps({"error": msg}, ensure_ascii=False))
    sys.exit(code)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skills", required=True, help="thư mục skill dung-phim-seedance-ver-35")
    ap.add_argument("--script")
    ap.add_argument("--xlsx")
    ap.add_argument("--tap", type=int)
    ap.add_argument("--level", choices=["NHE", "VUA"])
    ap.add_argument("--no-check", action="store_true", help="chỉ đọc file, không chạy bộ kiểm prompt của skill")
    a = ap.parse_args()
    if not os.path.isdir(os.path.join(os.path.abspath(a.skills), "scripts")):
        fail(f"Không thấy thư mục skill: {a.skills}")
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    if a.script and not a.xlsx:
        import import_md
        import_md.run(a)
        return
    if not a.xlsx:
        fail("Cần --xlsx (file do skill dựng phim ver 35 xuất) hoặc --script (file .md).")
    import import_v20
    import_v20.run(a)


if __name__ == "__main__":
    main()
