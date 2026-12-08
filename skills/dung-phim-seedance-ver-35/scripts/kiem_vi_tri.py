#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm vị trí nhân vật xuyên suốt các shot và clip (ver 24, mã P01 đến P06). Chỉ ERROR hoặc ĐẠT.

Dùng:  python kiem_vi_tri.py --xlsx phim.xlsx [--clip T1C02] [--waive MÃ:VỊ_TRÍ:LÝ_DO]

Nguồn dữ liệu: tab ẩn Đặc tả (vị trí xy, hướng mặt, sự kiện moves), Sổ đồ vật (hộp vật cố định), tab Prompt video (câu "Spacing:").
Câu Spacing do sinh_prompt dựng từ xy (khoảng cách người đến vật neo và giữa từng cặp, làm tròn 0,5 m); prompt viết tay không qua
sinh_prompt sẽ thiếu câu này và bị P02.
  P01 câu Spacing trong prompt khác khoảng cách tính từ xy trong Đặc tả (người, vật neo hoặc số mét).
  P02 shot có từ hai người (hoặc đuôi) có tọa độ mà thiếu câu Spacing, hoặc Spacing của đuôi thiếu một người ở trạng thái cuối clip.
  P03 người đổi hướng mặt hơn 60 độ giữa hai shot có trạng thái đầy đủ mà không có sự kiện moves nêu người đó (hoặc đổi ở đuôi).
  P04 hai người cách nhau từ 2 m trở lên trong một shot mà Spacing không nêu cặp đó.
  P05 clip sau có người ở đầu clip (start_xy) khác trạng thái cuối clip trước quá 0,5 m về khoảng cách tới vật neo, hoặc START STATE không có Spacing.
  P06 đuôi nhìn dọc trục nối hai người xa nhau nhất (góc giữa hướng máy và trục dưới 60 độ, hai người cách từ 1,5 m): độ sâu bị dẹt,
      mô hình dễ dồn người lại gần nhau (ValoisHeir T1C01: Elena đứng sát Julian thay vì cách bàn 2 m). Dùng trạm nhìn ngang.
Ver 25, nhóm V (vị trí shot cuối theo nhân quả):
  V01 đuôi: hướng nhìn lệch quá 90 độ so với shot cuối cùng còn thấy cả nhóm, hoặc máy sang phía bên kia trục nối hai người (lật 180 độ làm mô hình xếp lại nhóm).
  V02 Spacing thiếu phía của vật, phía sai tọa độ, hoặc phía không nằm trong mặt tiếp cận của vật.
  V03 shot có từ 2 người mà thiếu câu 'View: ...' hoặc câu sai (phía máy, hướng nhìn, thứ tự gần-xa) so với tính từ xy và trạm.
  V04 dòng 'Left to right across the frame' thiếu hoặc sai thứ tự so với tính từ xy và trạm.
  V05 sự kiện 'back' hoặc 'forward' có độ dời xy ngược chiều hướng mặt.
  V06 đầu clip sau và cuối clip trước nằm hai phía khác nhau của vật neo.
  V07 đuôi ghi đè người nhưng đổi hướng mặt hơn 30 độ hoặc xy hơn 0,35 m so với shot kể chuyện cuối mà không có sự kiện moves.
  V08 In frame nói vật cố định 'behind/in front of them/him/her' (mơ hồ theo máy): dùng câu View.
  V09 hai người chồng lấn trên màn hình (cách nhau ngang dưới 0,3 m theo trục nhìn).
  V10 đường đi giữa hai xy liên tiếp cắt hộp vật cố định.
Đặc tả có "frozen": true (clip đã chạy và được duyệt) thì bỏ qua mọi kiểm của file này cho clip đó.
Ngoại lệ có lý do: --waive hoặc tab Ngoại lệ (giống kiem_nhan_qua). Thoát mã 1 nếu có ERROR.
"""
import argparse, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bo_canh_lib as L
import vi_tri as VT
import tram_may as TM

FACE_TOL = 60.0
AXIS_TOL = 75.0   # ver 25: nâng từ 60 (clip 2 ValoisHeir: 63 độ vẫn bị mô hình xếp sai)
MAX_FLIP = 90.0
MIN_LATERAL = 0.3


def angdiff(a, b):
    d = abs(float(a) - float(b)) % 360
    return min(d, 360 - d)


def persons(items):
    return [it["person"] for it in items if isinstance(it, dict) and "person" in it] if isinstance(items, list) else []


def final_state(spec):
    """Trạng thái cuối clip: lần xuất hiện cuối của mỗi người ở shot kể chuyện, rồi đè bằng tail.people và tail.add."""
    st = {}
    for sh in sorted(spec.get("shots", []), key=lambda z: z["n"]):
        for p in persons(sh.get("in")):
            st[p["name"]] = p
    t = spec.get("tail") or {}
    for p in persons(t.get("people", [])) + persons(t.get("add", [])):
        st[p["name"]] = p
    return st


def xy_of(pl):
    return {n: tuple(p["xy"]) for n, p in pl.items() if p.get("xy")}


def run(wb, only=None, waive=()):
    objs = L.sheet_rows(wb, "Sổ đồ vật") or []
    specs = L.specs(wb)
    clips = L.video_clips(wb)
    stations = TM.load_stations_wb(wb)
    ngoai = L.sheet_rows(wb, "Ngoại lệ") or []
    waived = {(w["ma_loi"], w["vi_tri"]) for w in ngoai} | set(waive)
    errs, wv = [], []

    def E(code, where, msg):
        if (code, where) in waived or (code, where.split(" ")[0]) in waived:
            wv.append(f"[NGOẠI LỆ] {code} {where}: {msg}")
        else:
            errs.append(f"[ERROR] {code} {where}: {msg}")

    prev = None
    for c in clips:
        cid = c["clip"]
        sp = specs.get(cid)
        if only and cid != only:
            prev = (cid, sp)
            continue
        if not sp:
            prev = (cid, sp)
            continue
        if sp.get("frozen"):
            prev = (cid, sp)
            continue
        anchor = sp.get("anchor")
        paras = L.shots_of(c["prompt"])
        v_checks(E, cid, sp, paras, objs, stations)
        shots = sorted(sp.get("shots", []), key=lambda z: z["n"])
        # ---- P01, P02, P04 theo shot kể chuyện
        for sh in shots:
            pl = {p["name"]: p for p in persons(sh.get("in"))}
            xy = xy_of(pl)
            if not xy:
                continue
            _, facts = VT.spacing_facts(xy, objs, anchor)
            txt = VT.read_spacing(paras.get(sh["n"], ""))
            where = f"{cid} shot {sh['n']}"
            if txt is None:
                E("P02", where, f"shot có người với tọa độ ({', '.join(xy)}) mà prompt thiếu câu 'Spacing:' (dựng bằng sinh_prompt.py)")
                continue
            _compare(E, where, facts, txt)
        # ---- đuôi
        fin = final_state(sp)
        fxy = xy_of(fin)
        if sp.get("tail") and fxy:
            n_tail = len(shots) + 1
            where = f"{cid} đuôi"
            txt = VT.read_spacing(paras.get(n_tail, ""))
            _, facts = VT.spacing_facts(fxy, objs, anchor)
            if txt is None:
                E("P02", where, "đuôi thiếu câu 'Spacing:'")
            else:
                miss = [n for n in fxy if n not in txt["obj"] and facts.get("anchor")]
                if miss:
                    E("P02", where, f"Spacing của đuôi thiếu {', '.join(miss)} (trạng thái cuối clip có {len(fxy)} người)")
                _compare(E, where, facts, txt)
            # P06
            _p06(E, where, sp, fxy, stations)
        # ---- P03 đổi hướng mặt
        last = {}
        for sh in shots + ([{"n": len(shots) + 1, "in": (sp.get("tail") or {}).get("people", []) + (sp.get("tail") or {}).get("add", []), "events": [], "tail": True}] if sp.get("tail") else []):
            moved = set()
            for e in sh.get("events", []) or []:
                moved |= set(e.get("moves", []) or [])
            if sh.get("tail"):   # đổi ở đuôi phải có moves ở shot kể chuyện nào đó sau lần đổi
                for s2 in shots:
                    for e in s2.get("events", []) or []:
                        moved |= set(e.get("moves", []) or [])
            for p in persons(sh.get("in")):
                n = p["name"]
                if n in last and p.get("facing") is not None and last[n] is not None and angdiff(p["facing"], last[n]) > FACE_TOL:
                    # sự kiện moves phải nằm ở shot trước hoặc chính shot này
                    ok = n in moved or _moves_between(shots, last_n.get(n), sh["n"], n)
                    if not ok:
                        E("P03", f"{cid} shot {sh['n']}", f"{n} đổi hướng mặt {angdiff(p['facing'], last[n]):.0f} độ so với shot trước nhưng không có sự kiện moves nêu {n} (thêm sự kiện quay người và dòng Sổ trạng thái)")
                last[n] = p.get("facing")
                last_n = globals().setdefault("_ln", {})
                last_n[n] = sh["n"]
        # ---- P05 nối clip
        if prev and prev[1] and sp.get("start_xy"):
            pe = xy_of(final_state(prev[1]))
            st = {k: tuple(v) for k, v in sp["start_xy"].items()}
            common = {n: st[n] for n in st if n in pe}
            if common:
                _, f0 = VT.spacing_facts({n: pe[n] for n in common}, objs, prev[1].get("anchor"))
                _, f1 = VT.spacing_facts(common, objs, anchor)
                for n in common:
                    if f0["obj"].get(n) is not None and f1["obj"].get(n) is not None and abs(f0["obj"][n] - f1["obj"][n]) > 0.5:
                        E("P05", f"{cid} đầu clip", f"{n} cách vật neo {f1['obj'][n]:g} m ở đầu clip nhưng {f0['obj'][n]:g} m ở cuối {prev[0]}")
            if common:   # V06: cùng phía của vật neo
                _, g0 = VT.spacing_facts({n: pe[n] for n in common}, objs, prev[1].get("anchor"))
                _, g1 = VT.spacing_facts(common, objs, anchor)
                for n in common:
                    if g0.get("side", {}).get(n) and g1.get("side", {}).get(n) and g0["side"][n] != g1["side"][n]:
                        E("V06", f"{cid} đầu clip", f"{n} ở phía {g1['side'][n]} của vật neo nhưng cuối {prev[0]} ở phía {g0['side'][n]}")
            txt = VT.read_spacing(_start_text(c["prompt"]))
            if txt is None and len(st) >= 1 and objs:
                E("P05", f"{cid} đầu clip", "START STATE thiếu câu 'Spacing:' (start_xy có người nhưng prompt không neo khoảng cách)")
        prev = (cid, sp)
    return errs, wv


def _persons_xy(items):
    return {p["name"]: tuple(p["xy"]) for p in persons(items) if p.get("xy")}


def _shot_entries(sp):
    """[(n, nhãn, trạm, {tên: person})] cho shot kể chuyện và đuôi (đuôi: trạng thái cuối của cả clip)."""
    out = []
    shots = sorted(sp.get("shots", []), key=lambda z: z["n"])
    for sh in shots:
        out.append((sh["n"], f"shot {sh['n']}", sh.get("st"), {p["name"]: p for p in persons(sh.get("in"))}))
    if sp.get("tail"):
        out.append((len(shots) + 1, "đuôi", sp["tail"].get("station"), final_state(sp)))
    return out


BEHIND_RE = __import__("re").compile(r"\b(table|desk|bookcase|sofa|chairs?)\b[^;.]{0,30}(?<!far )\b(behind|in front of) (them|him|her)\b", __import__("re").I)


def v_checks(E, cid, sp, paras, objs, stations):
    anchor = sp.get("anchor")
    entries = _shot_entries(sp)
    ref = None   # shot cuối cùng còn thấy cả nhóm (từ 2 người có xy), không tính đuôi
    for n, lab, st, pl in entries:
        xy = xy_of(pl)
        where = f"{cid} {lab}"
        text = paras.get(n, "")
        if BEHIND_RE.search(text.split("In frame:", 1)[-1].split("\n", 1)[0] if "In frame:" in text else ""):
            E("V08", where, "In frame dùng 'behind/in front of them/him/her' (mơ hồ theo máy); dùng câu View và thứ tự gần-xa")
        if len(xy) < 2:
            continue
        rec = stations.get(st)
        _, facts = VT.spacing_facts(xy, objs, anchor)
        # V02
        sp_txt = VT.read_spacing(text)
        if sp_txt and facts.get("anchor"):
            allowed = set()
            for o in objs:
                if VT.short_name(o) == facts["anchor"]:
                    allowed = {c for c in str(o.get("mat") or "").upper()}
            for nm, sd in facts.get("side", {}).items():
                got = sp_txt["side"].get(nm)
                if got is None:
                    E("V02", where, f"Spacing thiếu phía của vật neo cho {nm} (tính được: {sd})")
                elif got != sd:
                    E("V02", where, f"Spacing ghi {nm} ở phía {got} của vật neo nhưng tọa độ cho phía {sd}")
                if sd[:1].upper() not in allowed and allowed:
                    E("V02", where, f"{nm} ở phía {sd} của vật neo nhưng mặt tiếp cận trong Sổ đồ vật chỉ cho {''.join(sorted(allowed))}")
        # V03, V04, V09
        if rec:
            exp = VT.view_info(rec, xy, objs, anchor)
            got = VT.read_view(text)
            if got is None:
                E("V03", where, "shot có từ 2 người mà thiếu câu 'View: camera on ...' (dựng bằng sinh_prompt.py)")
            elif exp and (got["cam_side"] != exp["cam_side"] or got["look"] != exp["look"] or got["order"] != exp["order"]):
                E("V03", where, f"câu View ghi {got} nhưng tính từ xy và trạm {st} ra {{'cam_side': '{exp['cam_side']}', 'look': '{exp['look']}', 'order': {exp['order']}}}")
            offs = {k: TM.screen_info(rec, v)["off"] for k, v in xy.items()}
            order = sorted(offs, key=lambda k: -offs[k])
            import re as _re
            m = _re.search(r"Left to right across the frame: ([^.]*)\.", text)
            sides = [TM.screen_info(rec, v)["screen"] for v in xy.values()]
            if not m:
                if len(set(sides)) == len(sides):   # sinh_prompt chỉ in dòng này khi mọi người ở ô trái-phải khác nhau
                    E("V04", where, "thiếu dòng 'Left to right across the frame: ...'")
            elif [x.strip() for x in m.group(1).split(",")] != order:
                E("V04", where, f"thứ tự trái phải ghi {m.group(1)} nhưng tính từ xy và trạm {st} ra {', '.join(order)}")
            for a, b in TM.aligned_pairs(rec, xy, MIN_LATERAL):
                E("V09", where, f"{a} và {b} thẳng hàng với máy (cách ngang dưới {MIN_LATERAL:g} m) nên chồng lấn: đổi trạm hoặc vị trí")
        # V10
        # (đường đi kiểm ở dưới, theo cặp shot liên tiếp)
        if lab != "đuôi":
            ref = (n, lab, st, xy)
    # V01
    tail = sp.get("tail")
    if tail and ref and stations.get(tail.get("station")) and stations.get(ref[2]):
        a, b = stations[ref[2]], stations[tail["station"]]
        va = math.degrees(math.atan2(a["look"][1] - a["cam"][1], a["look"][0] - a["cam"][0]))
        vb = math.degrees(math.atan2(b["look"][1] - b["cam"][1], b["look"][0] - b["cam"][0]))
        d = angdiff(va, vb)
        fxy = xy_of(final_state(sp))
        flip = False
        if len(fxy) >= 2:
            names = list(fxy)
            far = max(((math.dist(fxy[x], fxy[y]), x, y) for i, x in enumerate(names) for y in names[i + 1:]))
            A, B = fxy[far[1]], fxy[far[2]]
            ln = math.dist(A, B) or 1.0
            def side(c):
                return ((B[0] - A[0]) * (c[1] - A[1]) - (B[1] - A[1]) * (c[0] - A[0])) / ln   # khoảng cách có dấu tới trục
            sa, sb = side(a["cam"]), side(b["cam"])
            flip = sa * sb < 0 and min(abs(sa), abs(sb)) >= 0.5   # máy gần như nằm trên trục thì không tính là lật
        if d > MAX_FLIP + 1e-9 or flip:
            E("V01", f"{cid} đuôi", f"đuôi dùng trạm {tail['station']} (nhìn {vb:.0f} độ) lệch {d:.0f} độ so với {ref[1]} ({ref[2]}, nhìn {va:.0f} độ)" + (", và máy sang phía bên kia trục nối hai người" if flip else "") + "; mô hình dễ xếp lại nhóm khi máy lật. Chọn trạm của đuôi cùng phía với shot cuối thấy nhóm (lệch tối đa 90 độ)")
    # V05, V07, V10 theo shot liên tiếp
    shots = sorted(sp.get("shots", []), key=lambda z: z["n"])
    seq = [(sh["n"], {p["name"]: p for p in persons(sh.get("in"))}, sh) for sh in shots]
    if tail:
        seq.append((len(shots) + 1, final_state(sp), {"events": []}))
    boxes = [(o["id"], VT.parse_box(o.get("hop"))) for o in objs if o.get("loai") == "CO_DINH" and VT.parse_box(o.get("hop"))]
    last = {}
    for n, pl, sh in seq:
        for nm, p in pl.items():
            if p.get("xy"):
                prev = last.get(nm)
                if prev and math.dist(prev[0]["xy"], p["xy"]) > 0.05:
                    for oid, bx in boxes:
                        if VT.seg_hits(tuple(prev[0]["xy"]), tuple(p["xy"]), bx):
                            E("V10", f"{cid} shot {n}", f"đường đi của {nm} từ {prev[0]['xy']} đến {p['xy']} cắt vật cố định {oid}")
                last[nm] = (p, n)
    for sh in shots:
        for e in sh.get("events", []) or []:
            txt = " ".join(e.get("kw", [])).lower()
            kind = "back" if (" back" in " " + txt or "away" in txt) else ("fwd" if ("forward" in txt or "toward" in txt) else None)
            if not kind:
                continue
            for nm in e.get("moves", []) or []:
                before = next((p for n, pl, _ in seq if n <= sh["n"] for k, p in pl.items() if k == nm and p.get("xy")), None)
                prior = None
                after = None
                for n, pl, _ in seq:
                    if nm in pl and pl[nm].get("xy"):
                        if n <= sh["n"]:
                            prior = pl[nm]
                        elif after is None:
                            after = pl[nm]
                if prior and after and prior.get("facing") is not None:
                    dx, dy = after["xy"][0] - prior["xy"][0], after["xy"][1] - prior["xy"][1]
                    fx, fy = math.cos(math.radians(prior["facing"])), math.sin(math.radians(prior["facing"]))
                    dot = dx * fx + dy * fy
                    if math.hypot(dx, dy) > 0.05 and ((kind == "back" and dot > 0) or (kind == "fwd" and dot < 0)):
                        E("V05", f"{cid} shot {sh['n']}", f"sự kiện '{' '.join(e.get('kw', []))}' của {nm} nhưng xy dời {'tới trước' if dot > 0 else 'lùi sau'} so với hướng mặt {prior['facing']}")
    if tail:
        last_story = {p["name"]: p for p in persons(shots[-1].get("in"))} if shots else {}
        moved = set()
        for sh in shots:
            for e in sh.get("events", []) or []:
                moved |= set(e.get("moves", []) or [])
        for p in persons(tail.get("people", [])):
            q = last_story.get(p["name"])
            if q and p["name"] not in moved:
                if q.get("facing") is not None and p.get("facing") is not None and angdiff(q["facing"], p["facing"]) > 30:
                    E("V07", f"{cid} đuôi", f"{p['name']} đổi hướng mặt {angdiff(q['facing'], p['facing']):.0f} độ so với shot kể chuyện cuối mà không có sự kiện moves")
                if q.get("xy") and p.get("xy") and math.dist(q["xy"], p["xy"]) > 0.35:
                    E("V07", f"{cid} đuôi", f"{p['name']} đổi xy {math.dist(q['xy'], p['xy']):.2f} m so với shot kể chuyện cuối mà không có sự kiện moves")


def _moves_between(shots, n0, n1, name):
    if n0 is None:
        return False
    for s in shots:
        if n0 <= s["n"] <= n1:
            for e in s.get("events", []) or []:
                if name in (e.get("moves") or []):
                    return True
    return False


def _start_text(prompt):
    i = prompt.find("START STATE")
    j = prompt.find("CAMERA", i)
    return prompt[i:j] if i >= 0 and j > i else ""


def _compare(E, where, facts, txt):
    for n, d in facts["obj"].items():
        if n not in txt["obj"]:
            continue
        if abs(txt["obj"][n] - d) > 1e-6:
            E("P01", where, f"Spacing ghi {n} cách vật neo {txt['obj'][n]:g} m nhưng tọa độ trong Đặc tả cho {d:g} m")
    for (a, b), d in facts["pair"].items():
        got = txt["pair"].get((a, b)) if (a, b) in txt["pair"] else txt["pair"].get((b, a))
        if d >= VT.PAIR_MIN and got is None:  # d đã làm tròn 0,5 m
            E("P04", where, f"{a} và {b} cách nhau {d:g} m nhưng Spacing không nêu cặp này")
        elif got is not None and abs(got - d) > 1e-6:
            E("P01", where, f"Spacing ghi {a} cách {b} {got:g} m nhưng tọa độ cho {d:g} m")


def _p06(E, where, sp, fxy, stations):
    st = (sp.get("tail") or {}).get("station") or sp.get("frame_station")
    rec = stations.get(st)
    if not rec or len(fxy) < 2:
        return
    names = list(fxy)
    best = max(((math.dist(fxy[a], fxy[b]), a, b) for i, a in enumerate(names) for b in names[i + 1:]), default=None)
    if not best or best[0] < 1.5:
        return
    ax = math.degrees(math.atan2(fxy[best[2]][1] - fxy[best[1]][1], fxy[best[2]][0] - fxy[best[1]][0]))
    cam, look = rec["cam"], rec["look"]
    vd = math.degrees(math.atan2(look[1] - cam[1], look[0] - cam[0]))
    d = angdiff(vd, ax)
    d = min(d, 180 - d)   # trục không có chiều
    if d < AXIS_TOL:
        E("P06", where, f"đuôi dùng trạm {st} nhìn gần dọc trục nối {best[1]} và {best[2]} (cách {best[0]:.1f} m, góc {d:.0f} độ < {AXIS_TOL:g}): độ sâu bị dẹt, mô hình dễ dồn người lại gần nhau. Dùng trạm nhìn ngang (góc từ {AXIS_TOL:g} độ trở lên)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--xlsx", required=True)
    ap.add_argument("--clip")
    ap.add_argument("--waive", action="append", default=[])
    a = ap.parse_args()
    from openpyxl import load_workbook
    wb = load_workbook(a.xlsx)
    waive = []
    for w in a.waive:
        p = w.split(":", 2)
        if len(p) == 3:
            waive.append((p[0], p[1]))
    errs, wv = run(wb, a.clip, waive)
    for m in wv + errs:
        print(m)
    print("=> ĐẠT" if not errs else f"=> {len(errs)} lỗi")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
