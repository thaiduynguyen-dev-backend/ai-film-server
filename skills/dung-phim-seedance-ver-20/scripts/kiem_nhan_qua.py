#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm nhân quả (ver 20, chỉ ERROR hoặc ĐẠT): không có gì tự xuất hiện, tự đổi chỗ, tự biến mất.

Dùng:
  python kiem_nhan_qua.py --xlsx phim.xlsx [--clip T1C01] [--audit]

Chạy trên tab ẩn Đặc tả (người, vị trí, tư thế, tay cầm, sự kiện từng shot), tab Hiện diện, Sổ đồ vật và **Sổ trạng thái**
(sổ sự kiện: mỗi thay đổi nhìn thấy được là một dòng, có tác nhân, nguyên nhân, nguồn). Theo dõi từng người xuyên các shot,
đuôi và clip trong cùng cảnh: trong cảnh ngoài khung / trong khung / ngoài cảnh.

Mã:
  C01  người đang trong phòng mà vắng trong shot toàn cảnh (kind có wide, establishing, master): phải có sự kiện ROI (rời cảnh) hoặc
       NGOAI_KHUNG (còn trong phòng, ngoài góc máy này) ở shot đó hoặc shot ngay trước. Shot trung và cận chỉ quay một phần cảnh nên người
       vắng mặt là ngoài khung, không cần khai. Đuôi là toàn cảnh, thừa kế mọi người đang trong cảnh.
  C02  người xuất hiện trong khung khi đang ngoài cảnh: phải có sự kiện VAO ở shot đó hoặc shot ngay trước.
  C03  người đổi vị trí so với lần xuất hiện trước (hơn 0,5 m): phải có DI_CHUYEN (hoặc VAO), và tốc độ quãng đường chia thời gian trôi
       không quá 1,8 m/s đi bộ (4,5 m/s nếu Cách thức có run, rush, sprint, dash, hurry).
  C04  vật đổi người cầm giữa hai shot (người có mặt ở cả hai): phải có CAM, DAT, DUA hoặc HONG của vật đó.
  C05  tư thế đổi lớp (đứng, ngồi, quỳ, cúi, ngồi xổm, nằm) hoặc trạng thái vật trong Sổ đồ vật đổi giữa đầu và cuối clip hoặc giữa hai clip:
       phải có DOI_TU_THE hoặc DOI_TRANG_THAI/HONG của thực thể đó.
  C06  dòng Sổ trạng thái thiếu tác nhân, nguyên nhân, nguồn hoặc cách thức; sự kiện lạ; thực thể không có trong sổ; nguồn không có trong
       Kịch bản tách; de-xuat-toi-thieu mà Phản biện của clip không nêu mã sự kiện; nguyên nhân S### không tồn tại.
  C07  (cùng quy tắc C01 và C02 nhưng ở ranh giới clip hoặc đuôi: người ở khung cuối clip trước phải còn ở shot 1 clip sau hoặc có ROI/NGOAI_KHUNG)
  C08  Hiện diện nói người vào hoặc ra ở dòng nào mà dòng đó đã có beat gán clip: phải có sự kiện VAO hoặc ROI của người đó với Nguồn đúng dòng đó.
  C09  người nói không ở trong khung và không NGOAI_KHUNG (hoặc ngoài cảnh); người nói mà không còn ai trong cảnh để nghe.
  C10  thứ tự nhân quả: nguyên nhân (S###) xảy ra sau kết quả; PHAN_UNG hoặc BIET không có nguyên nhân là S### hoặc mã dòng kịch bản.
  C11  tiếng động (Effects <...> at X s) không có sự kiện nào trong Sổ trạng thái cùng clip trong ±1,0 giây.
  C12  "Thừa": sự kiện moves trong Đặc tả không có dòng Sổ trạng thái cùng clip và shot; dòng Sổ trạng thái không có từ khóa EN hoặc từ khóa
       không có trong đoạn Shot của prompt.
  --audit (sau khi chạy video): Phiếu đối chiếu dòng Lệch, Thiếu, Thừa phải có cột Nhân quả (Vào, Rời, Đổi chỗ, Tư thế, Vật, Trạng thái,
       Phản ứng, Tiếng, Thừa, Không liên quan).
Chưa kiểm tự động (ghi ở nhan-qua.md): trục 180 độ và eyeline giữa các shot, đường nhìn xuyên vật che, quãng đường xuyên vật cản.
Công cụ chỉ kiểm sổ và đặc tả, KHÔNG xem video. Thoát mã 1 nếu có ERROR.
"""
import argparse, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from openpyxl import load_workbook
import bo_canh_lib as L

KINDS = ("VAO", "ROI", "NGOAI_KHUNG", "DI_CHUYEN", "DOI_TU_THE", "CAM", "DAT", "DUA", "HONG", "DOI_TRANG_THAI", "PHAN_UNG", "BIET")
NEED_CACH = ("VAO", "ROI", "DI_CHUYEN", "DOI_TU_THE", "CAM", "DAT", "DUA", "HONG", "DOI_TRANG_THAI")
MOVE_KINDS = ("VAO", "ROI", "NGOAI_KHUNG", "DI_CHUYEN", "DOI_TU_THE", "CAM", "DAT", "DUA", "HONG", "DOI_TRANG_THAI")
WALK, RUN, STILL = 1.8, 4.5, 0.5
RUNW = re.compile(r"(?i)\b(run|runs|running|rush|rushes|rushing|sprint|sprints|dash|dashes|hurr\w*|bolt\w*)\b")
POSE = [("sit", re.compile(r"(?i)\b(sit|sits|sitting|seated)\b")), ("kneel", re.compile(r"(?i)\b(kneel\w*)\b")),
        ("crouch", re.compile(r"(?i)\b(crouch\w*|squat\w*)\b")), ("lie", re.compile(r"(?i)\b(lying|lies|lie|lay|laid)\b")),
        ("bend", re.compile(r"(?i)\b(bent|bending|bends|leaning over|leans over)\b")), ("stand", re.compile(r"(?i)\b(stand|stands|standing)\b"))]
SAYS = re.compile(r"\b([A-Z][A-Za-z]+)\s+(?:says|asks|replies|answers|whispers|calls|shouts|adds|murmurs|snaps)\b")
WIDE = re.compile(r"(?i)\b(wide|establishing|master|full shot)\b")
NOTHOLD = re.compile(r"(?i)reach|toward|for the|stops short|blocked|empty")
EFFECT = re.compile(r"<([^>]+)>\s*at\s*([\d.]+)\s*s", re.I)


def same(a, b):
    a, b = (a or "").lower(), (b or "").lower()
    return bool(a and b and (a == b or a.startswith(b) or b.startswith(a)))


def pose_class(text):
    for k, rx in POSE:
        if rx.search(text or ""):
            return k
    return ""


def shot_no(v):
    v = str(v or "").strip().lower()
    if v in ("tail", "đuôi", "duoi", "d"):
        return "tail"
    try:
        return int(float(v))
    except Exception:
        return None


def flt(v):
    try:
        return float(str(v).replace(",", "."))
    except Exception:
        return None


def persons_of(shot):
    out = {}
    for it in shot.get("in") or []:
        if isinstance(it, dict) and "person" in it:
            out[it["person"]["name"]] = it["person"]
    return out


def hands(p):
    """Chỉ tính tay đang cầm: bỏ tay trống, tay đang với tới hoặc bị chặn."""
    return " ".join(str(p.get(k, "")) for k in ("lh", "rh") if not NOTHOLD.search(str(p.get(k, "")))).lower()


def build_sequence(spec_clip):
    """Danh sách pseudo-shot của một clip: {key, n, t0, t1, persons{name:person}, shot|tail, action}. Đuôi là mục cuối (key 'tail')."""
    seq = []
    shots = sorted(spec_clip.get("shots", []), key=lambda s: s["n"])
    for s in shots:
        seq.append({"key": s["n"], "t0": s.get("t0", 0.0), "t1": s.get("t1", 0.0), "persons": persons_of(s), "shot": s, "action": s.get("action", "")})
    tail = spec_clip.get("tail")
    if tail and shots:
        last = shots[-1]
        over = {}
        for blk in ("people", "add"):
            for it in tail.get(blk) or []:
                if isinstance(it, dict) and "person" in it:
                    over[it["person"]["name"]] = it["person"]
        # persons = None báo cho check(): đuôi là toàn cảnh, thừa kế mọi người đang trong cảnh, ghi đè bằng people/add
        seq.append({"key": "tail", "t0": last.get("t1", 0.0), "t1": last.get("t1", 0.0) + tail.get("dur", 1.0), "persons": None, "over": over,
                    "shot": {"kind": "wide tail"}, "action": ""})
    return seq


def shot_text(prompt, n):
    """Đoạn 'Shot n' (mô tả, In frame) cộng khối TIMELINE của shot đó (các câu hành động có mốc giây)."""
    txt = L.shots_of(prompt).get(n, "")
    m = re.search(r"(?m)^[^\n]*\|[^\n]*\bShot %d\b[^\n]*\n(?:(?!\n).*\n?)*" % n, prompt)
    return txt + " " + (m.group(0) if m else "")


def check(wb, only=None, audit=False):
    errs = []

    def E(code, where, msg):
        errs.append((code, where, msg))

    clips = [c for c in L.video_clips(wb)]
    specs = L.specs(wb)
    ledger = L.sheet_rows(wb, "Sổ trạng thái") or []
    present = L.sheet_rows(wb, "Hiện diện") or []
    objects = L.sheet_rows(wb, "Sổ đồ vật") or []
    beats = L.sheet_rows(wb, "Sổ hành động") or []
    codes = {ln["ma"] for ln in L.script_lines(wb)}
    clips.sort(key=lambda c: L.clip_order(c["clip"]))
    by_id = {r["ma"]: r for r in ledger}
    clip_ids = {c["clip"] for c in clips}
    obj_ids = {o["id"].lower(): o for o in objects}

    # ---- C06: cấu trúc sổ ---------------------------------------------------------------------------------------
    known_people = set()
    for sp in specs.values():
        for sh in sp.get("shots", []):
            known_people.update(persons_of(sh))
    for r in present:
        known_people.add(r["ten"])
    for r in ledger:
        w = f"Sổ trạng thái {r['ma']}"
        if not r["ma"] or r["ma"] in [x["ma"] for x in ledger if x is not r]:
            E("C06", w, "mã sự kiện trống hoặc trùng")
        if r["su_kien"] not in KINDS:
            E("C06", w, f"sự kiện '{r['su_kien']}' không hợp lệ, chọn một trong {', '.join(KINDS)}")
        if r["clip"] not in clip_ids:
            E("C06", w, f"clip '{r['clip']}' không có trong tab Prompt video")
        if shot_no(r["shot"]) is None:
            E("C06", w, f"shot '{r['shot']}' không hợp lệ (số, hoặc tail)")
        if flt(r["giay"]) is None:
            E("C06", w, "thiếu Giây (mốc giây trong clip)")
        for k, lab in (("thuc_the", "thực thể"), ("tac_nhan", "tác nhân"), ("nguyen_nhan", "nguyên nhân"), ("nguon", "nguồn")):
            if not r[k]:
                E("C06", w, f"thiếu {lab}")
        if r["su_kien"] in NEED_CACH and not r["cach"]:
            E("C06", w, "thiếu Cách thức (EN) của sự kiện " + r["su_kien"])
        if r["thuc_the"] and not (any(same(r["thuc_the"], p) for p in known_people) or r["thuc_the"].lower() in obj_ids):
            E("C06", w, f"thực thể '{r['thuc_the']}' không phải người đã khai (Hiện diện, Đặc tả) hoặc ID trong Sổ đồ vật")
        ng = r["nguon"]
        if ng and ng.lower() != "de-xuat-toi-thieu" and ng not in codes and not re.match(r"S\d+$", ng):
            E("C06", w, f"nguồn '{ng}' không phải mã dòng trong Kịch bản tách (hoặc de-xuat-toi-thieu)")
        if ng.lower() == "de-xuat-toi-thieu":
            sp = specs.get(r["clip"], {})
            if r["ma"] not in str(sp.get("phan_bien", "")):
                E("C06", w, f"nguồn de-xuat-toi-thieu: Phản biện của {r['clip']} phải nêu mã {r['ma']} và lý do")
        nn = r["nguyen_nhan"]
        for ref in re.findall(r"\bS\d+\b", nn):
            if ref not in by_id:
                E("C06", w, f"nguyên nhân nhắc {ref} nhưng sổ không có sự kiện đó")
            elif ref == r["ma"]:
                E("C10", w, "nguyên nhân tự trỏ chính nó")
            else:
                c = by_id[ref]
                ka = (L.clip_order(c["clip"]), 99 if shot_no(c["shot"]) == "tail" else (shot_no(c["shot"]) or 0), flt(c["giay"]) or 0)
                kb = (L.clip_order(r["clip"]), 99 if shot_no(r["shot"]) == "tail" else (shot_no(r["shot"]) or 0), flt(r["giay"]) or 0)
                if ka > kb:
                    E("C10", w, f"nguyên nhân {ref} xảy ra SAU kết quả (nguyên nhân trước, kết quả sau)")
        if r["su_kien"] in ("PHAN_UNG", "BIET") and not (re.search(r"\bS\d+\b", nn) or any(code in nn for code in codes)):
            E("C10", w, f"{r['su_kien']} phải có nguyên nhân là mã sự kiện S### hoặc mã dòng kịch bản (điều đã thấy hoặc nghe trước đó)")

    def evs(clip, kinds, name=None, shots=None):
        out = []
        for r in ledger:
            if r["clip"] != clip or r["su_kien"] not in kinds:
                continue
            if name and not same(r["thuc_the"], name):
                continue
            if shots is not None and shot_no(r["shot"]) not in shots:
                continue
            out.append(r)
        return out

    # ---- theo dõi người xuyên clip trong cùng cảnh --------------------------------------------------------------------
    state, lastpos, lastt, lastclip = {}, {}, {}, {}
    cur_scene = None
    elapsed = 0.0
    prev_seq_ref = None  # (clip, key) trước đó
    lastperson, decl = {}, set()
    prev_pose = {}
    prev_obj_hold = {}
    for c in clips:
        if only and c["clip"] != only:
            # vẫn phải đi qua để giữ trạng thái nếu cùng cảnh; chỉ bỏ báo lỗi bằng cách lọc cuối
            pass
        sp = specs.get(c["clip"])
        if not sp:
            continue
        if c["canh"] != cur_scene:
            cur_scene = c["canh"]
            elapsed = 0.0
            state, lastpos, lastt, lastclip, prev_pose, prev_obj_hold = {}, {}, {}, {}, {}, {}
            lastperson, decl = {}, set()
            prev_seq_ref = None
            for r in present:
                if r["canh"] == cur_scene:
                    state[r["ten"]] = "OFF" if r["tu_dau"].strip().lower() in ("có", "co", "yes", "x", "true") else "OUT"
        seq = build_sequence(sp)
        prompt_shots = L.shots_of(c["prompt"])
        for i, q in enumerate(seq):
            k = q["key"]
            label = f"{c['clip']} shot {k}" if k != "tail" else f"{c['clip']} đuôi"
            first_of_clip = i == 0
            code_out, code_in = ("C07", "C07") if (first_of_clip or k == "tail") else ("C01", "C02")
            ok_shots = {k, seq[i - 1]["key"]} if i > 0 else {k, "tail"}
            if q["persons"] is None:
                pers = {key: lastperson[key] for key, stv in state.items() if stv != "OUT" and key in lastperson}
                for nm2, ov in q.get("over", {}).items():
                    kk = next((k2 for k2 in pers if same(k2, nm2)), None)
                    base = pers.pop(kk) if kk is not None else {}
                    merged = dict(base)
                    merged.update({kk: vv for kk, vv in ov.items() if vv not in (None, "")})
                    pers[nm2] = merged
                q["persons"] = pers
            names = set(q["persons"])
            tstart = elapsed + q["t0"]
            # ---- C02 / C03 người trong khung
            for nm, p in q["persons"].items():
                st = None
                for key in list(state):
                    if same(key, nm):
                        st = key
                        break
                if st is None:
                    st = nm
                    state[st] = "OUT"
                if state[st] == "OUT":
                    ev = evs(c["clip"], ("VAO",), nm, ok_shots)
                    if i == 0 and not ev:
                        # có thể VAO ở clip trước (shot cuối hoặc đuôi) hoặc shot 1 của chính clip này
                        prevc = [r for r in ledger if r["su_kien"] == "VAO" and same(r["thuc_the"], nm) and L.clip_order(r["clip"]) < L.clip_order(c["clip"]) and r["clip"] != c["clip"]]
                        ev = prevc[-1:] if prevc else []
                    if not ev:
                        E(code_in, label, f"{nm} xuất hiện trong khung nhưng đang ngoài cảnh và không có sự kiện VAO (vào bằng lối nào, do đâu) ở shot này hoặc shot ngay trước")
                    lastpos[st] = tuple(p["xy"]) if p.get("xy") else None
                    lastt[st] = tstart
                else:
                    pos = tuple(p["xy"]) if p.get("xy") else None
                    if pos and lastpos.get(st):
                        d = math.hypot(pos[0] - lastpos[st][0], pos[1] - lastpos[st][1])
                        if d > STILL:
                            dt = max(tstart - lastt.get(st, tstart), 0.1)
                            evm = [r for r in ledger if same(r["thuc_the"], nm) and r["su_kien"] in ("DI_CHUYEN", "VAO") and
                                   r["clip"] in (c["clip"], lastclip.get(st, c["clip"]))]
                            evm = [r for r in evm if L.clip_order(r["clip"]) >= L.clip_order(lastclip.get(st, c["clip"]))]
                            if not evm:
                                E("C03", label, f"{nm} đổi vị trí {d:.1f} m so với lần xuất hiện trước mà không có sự kiện DI_CHUYEN (cách đi, nguyên nhân)")
                            else:
                                run = any(RUNW.search(r["cach"]) for r in evm)
                                vmax = RUN if run else WALK
                                if d / dt > vmax:
                                    E("C03", label, f"{nm} đi {d:.1f} m trong {dt:.1f} s = {d/dt:.1f} m/s, vượt {vmax} m/s ({'chạy' if run else 'đi bộ; nếu chạy thì ghi run vào Cách thức'}); kéo dài thời gian hoặc rút quãng đường")
                    if pos:
                        lastpos[st] = pos
                    lastt[st] = tstart
                state[st] = "IN"
                lastclip[st] = c["clip"]
                lastperson[st] = p
                decl.discard(st)
            # ---- C01 / C07 người vắng mặt: shot cận, chèn hoặc chi tiết chỉ quay một phần cảnh (người đang trong khung thành ngoài khung, không cần khai);
            # shot toàn cảnh (kind có wide, establishing, master) phải thấy mọi người đang trong phòng, trừ khi đã khai NGOAI_KHUNG hoặc ROI
            wide = bool(q["shot"]) and bool(WIDE.search(str(q["shot"].get("kind", ""))))
            for key in list(state):
                if state[key] == "OUT" or any(same(key, n) for n in names):
                    continue
                if not wide:
                    if state[key] == "IN":
                        state[key] = "OFF"
                    continue
                if state[key] == "OFF" and key in decl:
                    continue
                ev = evs(c["clip"], ("ROI", "NGOAI_KHUNG"), key, ok_shots)
                if i == 0:
                    ev = ev or [r for r in ledger if r["su_kien"] in ("ROI", "NGOAI_KHUNG") and same(r["thuc_the"], key) and
                                L.clip_order(r["clip"]) <= L.clip_order(c["clip"])][-1:]
                if not ev:
                    E(code_out, label, f"{key} đang trong phòng nhưng vắng trong shot toàn cảnh mà không có sự kiện ROI (rời cảnh) hoặc NGOAI_KHUNG (còn trong phòng, ngoài góc máy này) ở shot này hoặc shot ngay trước; thêm {key} vào In frame hoặc khai sự kiện")
                    state[key] = "OFF"
                else:
                    state[key] = "OUT" if ev[-1]["su_kien"] == "ROI" else "OFF"
                    if ev[-1]["su_kien"] == "NGOAI_KHUNG":
                        decl.add(key)
            # ---- C09 người nói
            if q["action"]:
                for sp_name in set(SAYS.findall(q["action"])):
                    mem = [key for key in state if same(key, sp_name)]
                    if not mem:
                        continue
                    if state[mem[0]] == "OUT":
                        E("C09", label, f"{sp_name} nói nhưng đang ngoài cảnh")
                    elif not any(same(mem[0], n) for n in names) and state[mem[0]] != "OFF":
                        E("C09", label, f"{sp_name} nói nhưng không ở trong khung và chưa khai NGOAI_KHUNG")
                    others = [key for key in state if key != mem[0] and state[key] in ("IN", "OFF")]
                    if not others:
                        E("C09", label, f"{sp_name} nói nhưng không còn ai trong cảnh để nghe")
            # ---- C04 vật đổi người cầm, C05 tư thế
            if i > 0:
                pq = seq[i - 1]
                for nm, p in q["persons"].items():
                    pp = next((v for kk, v in pq["persons"].items() if same(kk, nm)), None)
                    if not pp:
                        continue
                    for o in objects:
                        if o["loai"] not in ("DI_DONG", "DAO_CU") or (o["bien_the"] and sp.get("bien_the") and o["bien_the"] != sp.get("bien_the")):
                            continue
                        kws = [x.lower() for x in L.split_kw(o["kw"])]
                        if not kws:
                            continue
                        before = any(x in hands(pp) for x in kws)
                        after = any(x in hands(p) for x in kws)
                        if before != after:
                            ev = evs(c["clip"], ("CAM", "DAT", "DUA", "HONG"), o["id"], ok_shots)
                            if not ev:
                                E("C04", label, f"{o['id']} {'rời tay' if before else 'vào tay'} {nm} giữa hai shot mà không có sự kiện CAM, DAT, DUA hoặc HONG")
                    a, b = pose_class(pp.get("pose")), pose_class(p.get("pose"))
                    if a and b and a != b:
                        if not evs(c["clip"], ("DOI_TU_THE",), nm, ok_shots):
                            E("C05", label, f"{nm} đổi tư thế {a} thành {b} giữa hai shot mà không có sự kiện DOI_TU_THE")
        # ---- C05 trạng thái vật theo clip (Sổ đồ vật)
        for o in objects:
            ts = L.jparse(o["trang_thai"], {}) or {}
            st_ = ts.get(c["clip"])
            if not st_:
                continue
            s0, s1 = L.norm_ws(st_.get("start", "")).lower(), L.norm_ws(st_.get("end", "")).lower()
            if s0 and s1 and s0 != s1 and not evs(c["clip"], ("DOI_TRANG_THAI", "HONG", "DAT", "CAM", "DUA", "DI_CHUYEN"), o["id"]):
                E("C05", f"{c['clip']} {o['id']}", "trạng thái đầu và cuối clip khác nhau mà không có sự kiện trong Sổ trạng thái")
            prevk = prev_obj_hold.get(o["id"])
            if prevk and s0 and prevk[1] != s0 and not (evs(prevk[0], ("DOI_TRANG_THAI", "HONG", "DAT", "CAM", "DUA", "DI_CHUYEN"), o["id"]) or
                                                          evs(c["clip"], ("DOI_TRANG_THAI", "HONG", "DAT", "CAM", "DUA", "DI_CHUYEN"), o["id"])):
                E("C05", f"{c['clip']} {o['id']}", f"trạng thái đầu clip khác trạng thái cuối {prevk[0]} mà không có sự kiện")
            if s1:
                prev_obj_hold[o["id"]] = (c["clip"], s1)
        # ---- C11 tiếng động
        for txt, t in EFFECT.findall(sp.get("sound", "")):
            tt = float(t)
            if not [r for r in ledger if r["clip"] == c["clip"] and flt(r["giay"]) is not None and abs(flt(r["giay"]) - tt) <= 1.0]:
                E("C11", c["clip"], f"tiếng '{txt}' tại {tt:g} s không có sự kiện nào trong Sổ trạng thái trong ±1,0 s (mỗi tiếng động có nguồn là một hành động)")
        # ---- C12 Thừa
        for sh in sp.get("shots", []):
            for ev in sh.get("events", []) or []:
                for nm in ev.get("moves", []) or []:
                    if not (evs(c["clip"], MOVE_KINDS, nm, {sh["n"]}) or [r for r in evs(c["clip"], MOVE_KINDS, None, {sh["n"]}) if same(r["tac_nhan"], nm)]):
                        E("C12", f"{c['clip']} shot {sh['n']}", f"Đặc tả có sự kiện '{ev.get('id')}' làm {nm} di chuyển nhưng Sổ trạng thái không có dòng tương ứng (hành động thừa, không có nguyên nhân)")
        elapsed += sp.get("dur", 0)
    # ---- C12 từ khóa, C08 -----------------------------------------------------------------------------------------
    clipdata = {c["clip"]: c for c in clips}
    for r in ledger:
        c = clipdata.get(r["clip"])
        if not c:
            continue
        w = f"Sổ trạng thái {r['ma']}"
        if r["su_kien"] != "NGOAI_KHUNG":
            groups = L.beat_groups(r["kw"])
            if not groups:
                E("C12", w, "thiếu Từ khóa EN (cụm từ phải có trong đoạn Shot của prompt)")
            else:
                n = shot_no(r["shot"])
                txt = (shot_text(c["prompt"], n) if isinstance(n, int) else c["prompt"]) or ""
                for g in groups:
                    if not L.has_kw(txt, g):
                        E("C12", w, f"từ khóa {'|'.join(g)} không có trong đoạn Shot {n} của {r['clip']}: sự kiện có trong sổ nhưng prompt không diễn ra")
    for pr in present:
        for lab, code in (("VAO", pr["vao"]), ("ROI", pr["ra"])):
            if not code:
                continue
            bs = [b for b in beats if b["dong"] == code and b["clip"]]
            if not bs:
                continue
            ok = [r for r in ledger if r["su_kien"] == lab and same(r["thuc_the"], pr["ten"]) and r["nguon"] == code]
            if not ok:
                E("C08", f"Hiện diện {pr['canh']} {pr['ten']}", f"{pr['ten']} {'vào' if lab == 'VAO' else 'ra'} ở dòng {code} (đã có beat gán clip) nhưng Sổ trạng thái không có sự kiện {lab} nào với Nguồn {code}")
    if audit:
        for r in L.sheet_rows(wb, "Phiếu đối chiếu") or []:
            if r["ket_qua"] in ("Lệch", "Thiếu", "Thừa") and r["nhan_qua"] not in L.CAUSAL:
                E("C12", f"Phiếu đối chiếu {r['dong']}", f"{r['ket_qua']} phải có cột Nhân quả thuộc {', '.join(L.CAUSAL)}")
    if only:
        errs = [e for e in errs if only in e[1] or e[1].startswith(("Sổ", "Hiện diện", "Phiếu"))]
    return errs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--xlsx", required=True)
    ap.add_argument("--clip")
    ap.add_argument("--audit", action="store_true")
    a = ap.parse_args()
    wb = load_workbook(a.xlsx)
    errs = check(wb, a.clip, a.audit)
    for code, where, msg in errs:
        print(f"[ERROR] {code} {where}: {msg}")
    print(f"=> {len(errs)} lỗi" if errs else "=> ĐẠT (nhân quả: sổ và đặc tả khớp)")
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
