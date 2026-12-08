#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm bảng diễn xuất (ver 33). Chỉ ERROR hoặc ĐẠT. Không kiểm 'cảm xúc có hợp không' (việc của người xem); chỉ kiểm đủ, khớp, không lặp.
  D01 mỗi dòng thoại đủ cột: thoai, cam_xuc, nhin, mat, than, tay, giong, bat_dau_s, ket_thuc_s.
  D02 'nhin' là nhân vật hoặc vật mốc có trong spec; nếu là nhân vật thì có trong ma trận.
  D03 tay: 'LEFT hand' hoặc 'RIGHT hand' kèm từ khóa đạo cụ phải khớp ma trận (tay_trai/tay_phai) ở shot đó; 'both hands' + từ khóa: cả hai tay.
  D04 thời gian thoại nằm trong shot (theo cộng dồn giây của clip) và dài >= số từ/3.
  D05 cam_xuc hoặc giong lặp y hệt ở 3 dòng thoại liên tiếp.
  D06 (khi có --prompt) trong đoạn Shot n của prompt: có thoại nguyên văn, ít nhất một từ của 'mat', một từ của 'than', một từ của 'giong'.
Dùng: python kiem_dien_xuat.py SPEC.md [--clip T4C04] [--prompt T4C04=prompt.txt]
"""
import argparse, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec_lib as L

REQ = ["thoai", "cam_xuc", "nhin", "mat", "than", "tay", "giong", "bat_dau_s", "ket_thuc_s"]
STOP = {"the", "and", "her", "his", "a", "an", "of", "on", "in", "to", "with", "over", "hand", "hands", "half", "step"}


def toks(t):
    return {w for w in re.findall(r"[a-z]{4,}", str(t or "").lower()) if w not in STOP}


def shot_text(prompt, n):
    m = re.search(r"Shot %d,.*?(?=\nShot %d,|\n【Sound】|\Z)" % (n, n + 1), prompt, re.S)
    return m.group(0) if m else ""


def run(spec, clip=None, prompts=None):
    E = []
    prompts = prompts or {}
    shots, states, _ = L.build_states(spec)
    lm = {str(l["id"]) for l in spec["VATMOC"]}
    people, props = L.people_ids(spec), L.prop_ids(spec)
    kw = {str(r["id"]): str(r.get("tu_khoa") or r["id"]).lower() for r in spec["NHANVAT_DAOCU"]}
    start = {}
    acc = {}
    for sh in shots:
        k = L.key(sh)
        if sh.get("nen") == 1:
            continue
        start[k] = acc.get(k[0], 0.0)
        acc[k[0]] = start[k] + float(sh["giay"])
    rows = [r for r in spec.get("DIENXUAT", []) if not clip or str(r["clip"]) == clip]
    shotmap = {L.key(s): s for s in shots}
    for r in rows:
        k = (str(r["clip"]), int(r["shot"]))
        tag = "%s s%d" % k
        for c in REQ:
            if r.get(c) in (None, ""):
                E.append("D01 %s: thiếu cột %s" % (tag, c))
        t = str(r.get("nhin") or "")
        st = states.get(k, {})
        if t and t not in lm and t not in people and t not in props:
            E.append("D02 %s: nhin '%s' không có trong spec" % (tag, t))
        if t in people and t not in st:
            E.append("D02 %s: nhin '%s' không có trong ma trận ở shot này" % (tag, t))
        who = st.get(str(r.get("nhan_vat")), {})
        tay = str(r.get("tay") or "")
        for side, fld in (("LEFT", "tay_trai"), ("RIGHT", "tay_phai")):
            for m in re.finditer(r"%s hand\b([^,;]*)" % side, tay):
                seg = m.group(1).lower()
                for pid, w in kw.items():
                    if pid in props and w in seg and who.get(fld) != pid:
                        E.append("D03 %s: diễn xuất ghi %s hand với %s nhưng ma trận %s = %s" % (tag, side, w, fld, who.get(fld)))
        for m in re.finditer(r"both hands\b([^,;]*)", tay):
            seg = m.group(1).lower()
            for pid, w in kw.items():
                if pid in props and w in seg and not (who.get("tay_trai") == pid and who.get("tay_phai") == pid):
                    E.append("D03 %s: 'both hands' với %s nhưng ma trận không để cả hai tay lên %s" % (tag, w, pid))
        for m in re.finditer(r"(?<!hand )(folder|cheque|clutch|pen)[^,;]* in her (LEFT|RIGHT) hand", tay):
            fld = "tay_trai" if m.group(2) == "LEFT" else "tay_phai"
            pid = [p for p, w in kw.items() if w == m.group(1)]
            if pid and who.get(fld) != pid[0]:
                E.append("D03 %s: %s trong tay %s nhưng ma trận %s = %s" % (tag, m.group(1), m.group(2), fld, who.get(fld)))
        words = len(re.findall(r"[A-Za-z0-9']+", str(r.get("thoai") or "")))
        if k in start and r.get("bat_dau_s") is not None and r.get("ket_thuc_s") is not None:
            s0, s1 = start[k], start[k] + float(shotmap[k]["giay"])
            b, e = float(r["bat_dau_s"]), float(r["ket_thuc_s"])
            if b < s0 - 1e-6 or e > s1 + 1e-6:
                E.append("D04 %s: thoại %.1f-%.1f s nằm ngoài shot %.1f-%.1f s" % (tag, b, e, s0, s1))
            if e - b + 1e-6 < words / 3.0:
                E.append("D04 %s: %d từ cần >= %.2f s, bảng chỉ cho %.2f s" % (tag, words, words / 3.0, e - b))
        p = prompts.get(k[0])
        if p:
            seg = shot_text(p, k[1])
            if str(r.get("thoai") or "") not in seg:
                E.append("D06 %s: prompt không có thoại nguyên văn trong đoạn Shot %d" % (tag, k[1]))
            for col in ("mat", "than", "giong"):
                if not (toks(r.get(col)) & toks(seg)):
                    E.append("D06 %s: đoạn Shot %d của prompt không có từ nào của cột %s (%s)" % (tag, k[1], col, r.get(col)))
    for col in ("cam_xuc", "giong"):
        seq = [(r["clip"], str(r.get(col)).strip().lower()) for r in rows]
        for i in range(2, len(seq)):
            if seq[i][0] == seq[i - 1][0] == seq[i - 2][0] and seq[i][1] == seq[i - 1][1] == seq[i - 2][1] and seq[i][1]:
                E.append("D05 %s: %s lặp y hệt ở 3 dòng thoại liên tiếp (%s)" % (seq[i][0], col, seq[i][1]))
    return E


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec"); ap.add_argument("--clip"); ap.add_argument("--prompt", action="append", default=[])
    a = ap.parse_args()
    pr = {}
    for x in a.prompt:
        c, f = x.split("=", 1)
        pr[c] = open(f, encoding="utf-8").read()
    sys.exit(L.report(run(L.load_spec(a.spec), a.clip, pr), "diễn xuất"))


if __name__ == "__main__":
    main()
