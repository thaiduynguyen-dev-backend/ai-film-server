# -*- coding: utf-8 -*-
"""Thử các phần ver 24: python tests/chay_thu_ver24.py (thoát mã 1 nếu có ca hỏng).
Spacing và P01-P06, giọng (N04, D02), cửa (B08, E27, LAYOUT LOCK)."""
import json, math, os, subprocess, sys, tempfile, wave
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(HERE, "..", "scripts")
sys.path.insert(0, S)
import vi_tri as VT, giong_lib as GL, kiem_vi_tri as KV, layout_lock as LK
bad = 0


def case(name, cond, info=""):
    global bad
    print(("OK  " if cond else "HỎNG"), name, "" if cond else str(info)[-500:])
    bad += (not cond)


# ---- Spacing
objs = [{"id": "Table", "bien_the": "", "loai": "CO_DINH", "kw": "signing table", "hop": "-1.5,1.6,1.5,3.0", "mat": "WES", "duy_nhat": "", "vi_tri_dung": "", "trang_thai": "", "nguon": ""}]
sent, facts = VT.spacing_facts({"A": (0.3, -0.4), "B": (0.9, 1.0), "C": (0.2, 0.95)}, objs, None)
case("Spacing nêu khoảng cách tới vật neo, làm tròn 0,5 m", "A is two metres from the signing table on its south side with empty floor between" in sent, sent)
rd = VT.read_spacing(sent + " Left to right: A, B.")
case("read_spacing đọc lại đúng số mét", rd and rd["obj"].get("A") == 2.0 and rd["obj"].get("B") == 0.5, rd)
rd2 = VT.read_spacing("Spacing: A is two metres from the signing table; C is half a metre from the table.; Left to right: A.")
case("read_spacing chịu dấu '.;' sau câu", rd2 and rd2["obj"].get("C") == 0.5, rd2)
case("cặp dưới 1,5 m không vào câu (đã có quan hệ beside/behind)", "B is" not in sent.split("; ", 1)[1].replace("B is half", ""), sent)
# ---- giọng
g = GL.load()
case("planned_end dùng 2,8 từ/giây", abs(GL.planned_end(0.0, "one two three four five six seven eight") - 8 / g["tu_moi_giay"]) < 0.01)
case("lines_of đọc 'Dialogue at X s {…}'", GL.lines_of("Dialogue at 1.5 s {Hello there.} A. Dialogue at 4 s {Bye.} B.") == [(1.5, "Hello there."), (4.0, "Bye.")])
case("last_end lấy câu cuối", GL.last_end("Dialogue at 1 s {Hi.} A. Dialogue at 9 s {Hello there friend.} B.", g) > 9.5)
# ---- D02 trên wav tổng hợp: có tiếng 1-2 s và 12,1-12,6 s
tmp = tempfile.mkdtemp()
wavp = os.path.join(tmp, "a.wav")
sr = 16000
import array
buf = array.array("h")
for i in range(int(sr * 13)):
    t = i / sr
    on = (1.0 <= t <= 2.0) or (12.1 <= t <= 12.6)
    buf.append(int(12000 * math.sin(2 * math.pi * 220 * t)) if on else 0)
w = wave.open(wavp, "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(buf.tobytes()); w.close()
mp4 = os.path.join(tmp, "v.mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=64x64:d=13", "-i", wavp, "-shortest", "-c:v", "mpeg4", mp4], capture_output=True)
if os.path.exists(mp4):
    r = subprocess.run([sys.executable, os.path.join(S, "do_giong.py"), mp4, "--tail", "1.0"], capture_output=True, text=True, encoding="utf-8")
    case("do_giong báo D02 khi có tiếng trong 1 s cuối", r.returncode == 1 and "D02" in r.stdout, r.stdout)
else:
    print("BỎ QUA do_giong (không có ffmpeg)")
# ---- P01 P06 trên đặc tả giả
class W: pass
def clip_errs(sp_xy_tail, tail_station, prompt_sp):
    return None
stations = {"Goc": {"cam": (-4.3, -3.3), "look": (0, 0)}, "Trai": {"cam": (4.2, 0), "look": (-1, 0)}}
errs = []
KV._p06(lambda c, w, m: errs.append(c), "x", {"tail": {"station": "Goc"}}, {"A": (0.3, -0.4), "B": (0.3, 1.2)}, stations)
case("P06 bắt đuôi nhìn dọc trục hai người xa nhau (trạm Goc)", errs == ["P06"], errs)
errs = []
KV._p06(lambda c, w, m: errs.append(c), "x", {"tail": {"station": "Trai"}}, {"A": (0.3, -0.4), "B": (0.3, 1.2)}, stations)
case("P06 cho qua trạm nhìn ngang (Trai)", errs == [], errs)
errs = []
KV._compare(lambda c, w, m: errs.append(c), "x", {"obj": {"A": 2.0}, "pair": {("A", "B"): 2.0}}, {"obj": {"A": 1.0}, "pair": {}})
case("P01 và P04: Spacing sai số mét và thiếu cặp", sorted(errs) == ["P01", "P04"], errs)
# ---- cửa: LAYOUT LOCK
variants = [{"ma": "V1", "lighting": "L", "vung_cam": ""}]
door = {"id": "Door", "bien_the": "V1", "loai": "CO_DINH", "kw": "oak door", "hop": "", "mat": "N", "duy_nhat": "", "vi_tri_dung": "", "trang_thai": "", "nguon": "", "chieu_mo": "vào trong", "anh_sau_cua": "ImgNgoai"}
lk = LK.build_lock(variants, [door], "V1")
case("LAYOUT LOCK có câu 'Beyond the open …' với tên ảnh", any("Beyond the open oak door: exactly as in the reference ImgNgoai" in x for x in lk["lines"]), lk["lines"])
print("\n" + (" TẤT CẢ ĐẠT" if not bad else f" {bad} CA HỎNG"))
sys.exit(1 if bad else 0)
