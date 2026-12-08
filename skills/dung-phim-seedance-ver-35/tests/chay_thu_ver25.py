# -*- coding: utf-8 -*-
"""Thử các phần ver 25: python tests/chay_thu_ver25.py (thoát mã 1 nếu có ca hỏng).
V01-V10 (kiem_vi_tri), câu View/Spacing có phía, N04 có trễ, mặt bằng B09-B11, do_vi_tri đo màu."""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(HERE, "..", "scripts")
sys.path.insert(0, S)
import vi_tri as VT, kiem_vi_tri as KV, giong_lib as GL, kiem_mat_bang as MB
bad = 0


def case(name, cond, info=""):
    global bad
    print(("OK  " if cond else "HỎNG"), name, "" if cond else str(info)[-500:])
    bad += (not cond)


T = {"id": "T", "bien_the": "", "loai": "CO_DINH", "kw": "signing table", "hop": "-1.5,1.6,1.5,3.0", "mat": "WES"}
P = {"A": (0.3, -0.4), "B": (0.9, 1.0), "C": (0.2, 0.95)}
# Spacing có phía và đọc lại
sent, f = VT.spacing_facts(P, [T])
rd = VT.read_spacing(sent)
case("Spacing ghi phía của vật neo", "on its south side" in sent and rd["side"].get("A") == "south", sent)
# View
rec_master = {"cam": (0, -3.5), "look": (0, 0)}
vw, vi = VT.view_sentence(rec_master, P, [T])
rv = VT.read_view(vw)
case("View: máy ở phía nam nhìn bắc, A gần nhất, bàn xa nhất", rv and rv["cam_side"] == "south" and rv["look"] == "north" and rv["order"][0] == "A" and rv["order"][-1] == "the signing table", vw)
# V02, V03, V04, V08, V09 với đặc tả giả
stations = {"Master": rec_master, "Trai": {"cam": (4.2, 0), "look": (-1, 0)}, "Goc": {"cam": (-4.3, -3.3), "look": (0, 0)}}
def pl(name, x, y, face=270):
    return {"person": {"name": name, "xy": [x, y], "facing": face, "pose": "standing", "lh": "x", "rh": "x"}}
def run_v(sp, paras):
    errs = []
    KV.v_checks(lambda c, w, m: errs.append(c), "C", sp, paras, [T], stations)
    return errs
sp = {"shots": [{"n": 1, "st": "Master", "in": [pl("A", 0.3, -0.4, 90), pl("B", 0.9, 1.0)], "events": []}]}
P2 = {"A": (0.3, -0.4), "B": (0.9, 1.0)}
vw2 = VT.view_sentence(rec_master, P2, [T])[0]
sent2 = VT.spacing_facts(P2, [T])[0]
text_ok = "Shot 1 In frame: x; " + vw2 + " " + sent2 + "; Left to right across the frame: A, B."
e = run_v(sp, {1: text_ok})
case("V02-V04 đạt khi câu đúng", e == [], e)
e = run_v(sp, {1: "Shot 1 In frame: x; " + sent2.replace("south", "north")})
case("V02 bắt phía sai và V03 bắt thiếu View", "V02" in e and "V03" in e, e)
e = run_v(sp, {1: "Shot 1 In frame: the signing table behind them; " + sent2})
case("V08 bắt 'table behind them'", "V08" in e, e)
sp9 = {"shots": [{"n": 1, "st": "Trai", "in": [pl("B", 0.9, 1.0), pl("C", 0.2, 0.95)], "events": []}]}
case("V09 bắt hai người thẳng hàng với máy (trạm Trai)", "V09" in run_v(sp9, {1: "x"}), run_v(sp9, {1: "x"}))
# V01 lật máy
spf = {"shots": [{"n": 1, "st": "Master", "in": [pl("A", 0.3, -0.4, 90), pl("B", 0.0, 1.35)], "events": []}],
       "tail": {"station": "Trai", "people": [], "add": []}}
case("V01 bắt đuôi sang phía bên kia trục nối hai người", "V01" in run_v(spf, {1: "x"}), run_v(spf, {1: "x"}))
spg = json.loads(json.dumps(spf)); spg["tail"]["station"] = "Master"
case("V01 cho qua đuôi cùng trạm với shot cuối", "V01" not in run_v(spg, {1: "x"}))
# V05 hướng
spv = {"shots": [{"n": 1, "st": "Master", "in": [pl("B", 0.9, 1.0)], "events": [{"id": "e", "kw": ["steps back"], "moves": ["B"]}]},
                 {"n": 2, "st": "Master", "in": [pl("B", 0.9, 0.5)], "events": []}]}   # B quay mặt nam, y giảm = tiến về phía mặt
case("V05 bắt 'steps back' nhưng xy tiến về trước", "V05" in run_v(spv, {1: "x", 2: "x"}), run_v(spv, {1: "x", 2: "x"}))
# V10 cắt vật cố định
spw = {"shots": [{"n": 1, "st": "Master", "in": [pl("B", 0.0, 1.0)], "events": []}, {"n": 2, "st": "Master", "in": [pl("B", 0.0, 3.5)], "events": [{"id": "x", "kw": ["walks"], "moves": ["B"]}]}]}
case("V10 bắt đường đi xuyên qua bàn", "V10" in run_v(spw, {1: "x", 2: "x"}), run_v(spw, {1: "x", 2: "x"}))
# N04 có trễ
g = GL.load()
case("giong có lag_inicio_s", g.get("lag_inicio_s", 0) >= 0.5, g)
# mặt bằng
class FakeWB: pass
import bo_canh_lib as L
orig = L.sheet_rows
rows = [{"ma": "R1", "loai": "PHONG", "nha": "H", "a": "Salon", "phong_cach": "X"}, {"ma": "R2", "loai": "PHONG", "nha": "H", "a": "Bep", "phong_cach": "Y"},
        {"ma": "D1", "loai": "CUA", "nha": "H", "a": "Salon", "tuong_a": "E", "b": "Bep", "tuong_b": "E", "chieu_mo": "", "anh": "", "phong_cach": "", "tuong": ""},
        {"ma": "T1", "loai": "DI", "nha": "H", "a": "Salon", "b": "Hall", "tuong_a": "", "tuong_b": "", "chieu_mo": "", "anh": "", "phong_cach": ""}]
L.sheet_rows = lambda wb, name: rows if name == "Sổ mặt bằng" else orig(wb, name)
L.image_assets = lambda wb: {}
errs = MB.check(object())
codes = {x.split()[0] for x in errs}
case("B09, B10, B11 bắt cửa hai tường cùng hướng, chuyến đi không cửa, hai phòng khác phong cách", {"B09", "B10", "B11"} <= codes, errs)
print("\n" + (" TẤT CẢ ĐẠT" if not bad else f" {bad} CA HỎNG"))
sys.exit(1 if bad else 0)
