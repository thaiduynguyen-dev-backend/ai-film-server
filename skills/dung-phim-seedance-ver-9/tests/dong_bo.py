# -*- coding: utf-8 -*-
"""Kiểm hai bản sao dùng chung giữa hai skill còn đồng bộ (chạy khi hai thư mục skill nằm cạnh nhau): python tests/dong_bo.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "..")
K = os.path.join(D, "..", "kich-ban-seedance-ver-9")
if not os.path.isdir(K):
    print("Không thấy thư mục kich-ban-seedance-ver-9 cạnh skill này; bỏ qua."); sys.exit(0)
rd = lambda p: open(p, encoding="utf-8").read()
bad = 0
a, b = rd(os.path.join(D, "references", "giao-thuc-2-skill.md")), rd(os.path.join(K, "references", "giao-thuc-2-skill.md"))
print(("OK  " if a == b else "HỎNG"), "giao-thuc-2-skill.md giống nhau"); bad += a != b
ka = rd(os.path.join(K, "scripts", "kb_lib.py")).split("\n", 1)[1].strip()
kb = rd(os.path.join(D, "scripts", "kb_tap_reader.py")).split("\n", 3)[3].strip()
print(("OK  " if ka == kb else "HỎNG"), "kb_tap_reader.py khớp kb_lib.py"); bad += ka != kb
sys.exit(1 if bad else 0)
