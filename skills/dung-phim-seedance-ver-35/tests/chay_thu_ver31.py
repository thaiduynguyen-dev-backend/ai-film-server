#!/usr/bin/env python3
"""Thử ver 31: mẫu vàng đạt, bản dựng từ spec đạt, các ca lỗi cố ý bị bắt."""
import os, subprocess, sys, json, tempfile
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = os.path.join(R, "scripts"); A = os.path.join(R, "assets")
def run(*a):
    p = subprocess.run([sys.executable] + list(a), capture_output=True, text=True); return p.returncode, p.stdout
ok = True
def check(name, cond):
    global ok; print(("OK   " if cond else "FAIL ") + name); ok &= bool(cond)
c, _ = run(os.path.join(S, "kiem_mau_vang.py"), os.path.join(A, "mau_vang_clip1.txt")); check("mẫu vàng v31 đạt", c == 0)
d = tempfile.mkdtemp(); out = os.path.join(d, "p.txt")
run(os.path.join(S, "sinh_prompt_v31.py"), "--spec", os.path.join(A, "mau_vang_spec.json"), "--out", out)
lines = os.path.join(d, "l.json"); json.dump(["Why did you stop the test?", "A real Valois never flinches at cold steel. Why did you?"], open(lines, "w"))
c, o = run(os.path.join(S, "kiem_mau_vang.py"), out, "--lines", lines, "--total", "9"); check("prompt dựng từ spec đạt", c == 0)
t = open(out, encoding="utf-8").read()
for name, bad, code in [("thoại sai", t.replace("Why did you stop", "Why stop"), "M05"), ("có End state", t + "\nEnd state: x", "M09"), ("thiếu khối Sound", t.replace("【Sound】", "【Snd】"), "M01"), ("shot cuối đuôi", t.replace("\n【Sound】", "Shot 4, 1 s, final shot: wide.\n\n【Sound】"), "M03")]:
    p = os.path.join(d, "b.txt"); open(p, "w", encoding="utf-8").write(bad)
    c, o = run(os.path.join(S, "kiem_mau_vang.py"), p, "--lines", lines); check(name + " bị bắt " + code, c != 0 and code in o)
c, o = run(os.path.join(S, "sinh_storyboard.py"), "--spec", os.path.join(A, "storyboard_spec_mau.json")); check("storyboard 16:9", "16:9" in o)
sys.exit(0 if ok else 1)
