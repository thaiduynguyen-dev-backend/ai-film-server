#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm nhân quả (ver 23; mọi mức chỉ ERROR hoặc ĐẠT, ngoại lệ có lý do được ghi riêng): không có gì tự xuất hiện, tự đổi chỗ, tự biến mất.

Dùng:
  python kiem_nhan_qua.py --xlsx phim.xlsx [--clip T1C01] [--audit] [--waive C20:S012:lý do ...]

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
  C04  vật đổi người cầm giữa hai shot (người có mặt ở cả hai), hoặc (ver 21) giữa clip này và clip trước kể cả khác cảnh: phải có CAM, DAT, DUA hoặc HONG của vật đó.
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
  Ver 22:
  C13  In frame = trạng thái ĐẦU shot: người có VAO ở shot k không được đứng sẵn trong In frame shot k (trừ pose ghi outside/enters); vật CAM mà tay đã cầm,
       vật DAT mà tay chưa cầm; DOI_TU_THE mà In frame shot sau vẫn tư thế cũ.
  C14  người còn trong cảnh A ở cuối clip cuối của A mà có mặt ở shot 1 cảnh B: cần ROI (cảnh A) và VAO (cảnh B).
  C15  VAO, ROI: shot cận hoặc chèn không thấy lối đi; đoạn Shot không nhắc cửa; cửa đóng (Sổ đồ vật, trạng thái đầu clip) mà chưa có DOI_TRANG_THAI.
  C16  HARD RULES còn "Exactly N people" toàn video, hoặc "People visible per shot" lệch In frame của Đặc tả.
  C17  tầm với: CAM, HONG cách hộp vật quá 1,3 m, DUA quá 2,5 m (bỏ qua nếu vật đã dời bởi sự kiện trước).
  C18  vật `duy_nhat` trong tay hai người cùng shot (trừ shot có DUA).
  C19  vật lần đầu nằm trong tay mà không có CAM, DUA, DAT, HONG và Sổ đồ vật không có vi_tri_cam.
  C20  PHAN_UNG cách nguyên nhân (cùng clip) quá 2,0 giây.
  C21  mắt (eyes) nhìn người đang ngoài cảnh (OUT).
  C22  người nói ngoài khung chưa từng có vị trí.
  Ver 23:
  C23  trục 180 độ: hai người cùng trong khung ở hai shot liền nhau của một clip, không ai đổi chỗ quá 0,5 m, mà thứ tự trái phải trên màn hình bị đảo
       (máy nhảy qua đường nối hai người). Cần bảng trạm máy; thiếu trạm thì bỏ qua cặp đó.
  C24  đường đi xuyên vật cản: người đổi vị trí giữa hai shot mà đoạn thẳng nối hai vị trí cắt hộp của vật CO_DINH (Sổ đồ vật) và Cách thức không có từ đi vòng
       (around, past, round, skirts, along, beside, over, steps over, circles).
  C25  nguyên nhân của PHAN_UNG và BIET phải cùng cảnh: S### thuộc cảnh khác hoặc mã dòng kịch bản thuộc cảnh khác là lỗi.
  C12 (siết): từ khóa EN của sự kiện nằm trong câu có mốc "At X s" thì mốc đó phải cách Giây của sự kiện không quá ngưỡng (nguong.json, tu_khoa_lech_s).
  Ngưỡng (tốc độ, tầm với, độ trễ phản ứng, độ lệch tiếng động và từ khóa) đọc từ assets/nguong.json khối nhan_qua; sửa ở đó, không sửa code.
  Ngoại lệ: --waive MÃ:CHUỖI_VỊ_TRÍ:LÝ_DO (có thể lặp) hoặc tab Ngoại lệ (so_bo_canh.py add --tab ngoai-le). Lý do bắt buộc; lỗi được bỏ qua in thành dòng [NGOẠI LỆ] để
       ghi vào cột Rủi ro còn mở, không tính là lỗi. Dùng cho ca hợp lý mà luật không hiểu; KHÔNG bỏ sự kiện khỏi sổ chỉ để qua kiểm.
Chưa kiểm tự động (ghi ở nhan-qua.md): eyeline chi tiết giữa các shot, đường nhìn xuyên vật che.
Công cụ chỉ kiểm sổ và đặc tả, KHÔNG xem video. Thoát mã 1 nếu có ERROR.
"""
import argparse, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from openpyxl import load_workbook
import bo_canh_lib as L
import tram_may as TM

KINDS = ("VAO", "ROI", "NGOAI_KHUNG", "DI_CHUYEN", "DOI_TU_THE", "CAM", "DAT", "DUA", "HONG", "DOI_TRANG_THAI", "PHAN_UNG", "BIET")
NEED_CACH = ("VAO", "ROI", "DI_CHUYEN", "DOI_TU_THE", "CAM", "DAT", "DUA", "HONG", "DOI_TRANG_THAI")
MOVE_KINDS = ("VAO", "ROI", "NGOAI_KHUNG", "DI_CHUYEN", "DOI_TU_THE", "CAM", "DAT", "DUA", "HONG", "DOI_TRANG_THAI")
def _load_thr():
    d = {"toc_do_di_bo_m_s": 1.8, "toc_do_chay_m_s": 4.5, "dung_yen_m": 0.5, "tam_voi_cam_hong_m": 1.3, "tam_voi_dua_m": 2.5,
         "phan_ung_toi_da_s": 2.0, "tieng_dong_lech_s": 1.0, "tu_khoa_lech_s": 1.0}
    try:
        import json
        pth = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "nguong.json")
        d.update({k: v for k, v in json.load(open(pth, encoding="utf-8")).get("nhan_qua", {}).items() if not k.startswith("_")})
    except Exception:
        pass
    return d


THR = _load_thr()
WALK, RUN, STILL = THR["toc_do_di_bo_m_s"], THR["toc_do_chay_m_s"], THR["dung_yen_m"]
AROUND = re.compile(r"(?i)\b(around|past|round|skirt\w*|along|beside|over|circl\w*|detour|bypass\w*|walks? the length)\b")
RUNW = re.compile(r"(?i)\b(run|runs|running|rush|rushes|rushing|sprint|sprints|dash|dashes|hurr\w*|bolt\w*)\b")
POSE = [("sit", re.compile(r"(?i)\b(sit|sits|sitting|seated)\b")), ("kneel", re.compile(r"(?i)\b(kneel\w*)\b")),
        ("crouch", re.compile(r"(?i)\b(crouch\w*|squat\w*)\b")), ("lie", re.compile(r"(?i)\b(lying|lies|lie|lay|laid)\b")),
        ("bend", re.compile(r"(?i)\b(bent|bending|bends|leaning over|leans over)\b")), ("stand", re.compile(r"(?i)\b(stand|stands|standing)\b"))]
SAYS = re.compile(r"\b([A-Z][A-Za-z]+)(?:,\s*(?:off-screen|offscreen|out of frame),)?\s+(?:says|asks|replies|answers|whispers|calls|shouts|adds|murmurs|snaps)\b")
WIDE = re.compile(r"(?i)\b(wide|establishing|master|full shot)\b")
NOTHOLD = re.compile(r"(?i)reach|toward|for the|stops short|blocked|empty")
EFFECT = re.compile(r"<([^>]+)>\s*at\s*([\d.]+)\s*s", re.I)
ENTERING = re.compile(r"(?i)outside|not yet|enter|arriv|coming in|steps? in|walking in|about to")
CLOSEKIND = re.compile(r"(?i)close|insert|detail|macro")
DOORW = re.compile(r"(?i)\b(door|doorway|entrance|archway|curtain|gate|threshold|opening)\b")
NUMS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12}
REACH, REACH_PUSH = THR["tam_voi_cam_hong_m"], THR["tam_voi_dua_m"]
YES = ("có", "co", "yes", "x", "true", "1")


def box_dist(pt, box):
    """Khoảng cách từ điểm đến hình chữ nhật 'x0,y0,x1,y1' (0 nếu nằm trong)."""
    try:
        x0, y0, x1, y1 = [float(v) for v in str(box).split(",")]
    except Exception:
        return None
    dx = max(x0 - pt[0], 0, pt[0] - x1)
    dy = max(y0 - pt[1], 0, pt[1] - y1)
    return math.hypot(dx, dy)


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


def lead_names(items, known):
    """Tên người đứng đầu một mục chữ trong In frame (cận mặt: "Nora's face ...")."""
    out = set()
    if isinstance(items, str):  # ver 23: cận mặt viết `in` là một chuỗi
        items = [items]
    for it in items or []:
        if isinstance(it, str):
            for nm in known:
                if re.match(r"\s*" + re.escape(nm) + r"(?!\w)", it):
                    out.add(nm)
    return out


def headcount_rule(prompt):
    """{shot: (số, [tên])} từ dòng 'People visible per shot ...' trong HARD RULES; 'tail' cho đuôi. None nếu không có."""
    m = re.search(r"People visible per shot[^:]*:\s*(.+?)\.\s+Nobody", prompt or "", re.S)
    if not m:
        return None
    out = {}
    for part in m.group(1).split("; "):
        mm = re.match(r"(shot (\d+)|the reference tail): (\w+)(?: \((.*)\))?\s*$", part.strip())
        if mm:
            key = "tail" if mm.group(1).startswith("the") else int(mm.group(2))
            out[key] = (NUMS.get(mm.group(3), int(mm.group(3)) if mm.group(3).isdigit() else -1), [x.strip() for x in (mm.group(4) or "").split(",") if x.strip()])
    return out


def persons_of(shot):
    out = {}
    for it in shot.get("in") or []:
        if isinstance(it, dict) and "person" in it:
            out[it["person"]["name"]] = it["person"]
    return out


NOTHOLD_PRE = re.compile(r"(?:into|onto|wearing|wears|worn on|beside|near)\s+(?:(?:the|her|his|an?|open|closed|platinum|oval|engagement|canvas|personal|woven|folded)\s+)*$")


def holds(text, kw):
    """Từ khóa vật có nằm trong tay cầm không (ver 21): 'into the needle box', 'onto the', 'wearing the ring' là chỗ đặt hoặc đang đeo, không phải đang cầm."""
    for m in re.finditer(r"\b" + re.escape(kw), text):
        if not NOTHOLD_PRE.search(text[max(0, m.start() - 30):m.start()]):
            return True
    return False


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
            elif "CAN_BO_SUNG" in r[k]:
                E("C06", w, f"{lab} còn là CAN_BO_SUNG (dòng nháp từ draft-trang-thai chưa điền)")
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
    obj_holders = {}  # ver 21: ai đang cầm vật, giữ xuyên cảnh và xuyên clip: oid -> (clip, set tên)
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
        # ---- C16 luật đếm người theo từng shot (ver 22)
        hc = headcount_rule(c["prompt"])
        if hc is None:
            if re.search(r"Exactly \w+ people", c["prompt"] or ""):
                E("C16", c["clip"], "HARD RULES còn luật 'Exactly N people' cho cả video (N lấy từ refs, ép mô hình thêm người ở shot không có họ); sinh lại prompt bằng sinh_prompt ver 22 để có 'People visible per shot'")
        else:
            for q0 in seq:
                key0 = q0["key"]
                if key0 not in hc:
                    E("C16", c["clip"], f"luật 'People visible per shot' thiếu {'đuôi' if key0 == 'tail' else 'shot ' + str(key0)}")
                    continue
                if key0 == "tail":
                    continue
                want = set(q0["persons"] or {}) | lead_names(q0["shot"].get("in"), known_people)
                num, nms = hc[key0]
                if num != len(want) or set(nms) != want:
                    E("C16", f"{c['clip']} shot {key0}", f"luật đếm người ghi {num} ({', '.join(nms)}) nhưng In frame của Đặc tả có {len(want)} ({', '.join(sorted(want))})")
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
            # ---- C21 mắt nhìn người đang ngoài cảnh (ver 22)
            for nm, p in q["persons"].items():
                eyes = str(p.get("eyes", ""))
                for other in known_people:
                    if same(other, nm) or not re.search(r"(?<!\w)" + re.escape(other) + r"(?!\w)", eyes):
                        continue
                    ko = next((kk for kk in state if same(kk, other)), None)
                    if ko is not None and state[ko] == "OUT" and not any(same(other, n2) for n2 in names):
                        E("C21", label, f"{nm} nhìn {other} (eyes: '{eyes[:50]}') nhưng {other} đang ngoài cảnh (OUT); mắt chỉ nhìn người hoặc vật đang trong phòng")
            # ---- C18 vật duy nhất chỉ một người giữ trong cùng shot (ver 22)
            for o in objects:
                if str(o.get("duy_nhat", "")).strip().lower() not in YES or o["loai"] not in ("DI_DONG", "DAO_CU"):
                    continue
                kws = [x.lower() for x in L.split_kw(o["kw"])]
                hold_by = [nm for nm, p in q["persons"].items() if any(holds(hands(p), x) for x in kws)]
                if len(hold_by) > 1 and not evs(c["clip"], ("DUA",), o["id"], {k}):
                    E("C18", label, f"{o['id']} là vật duy nhất nhưng nằm trong tay {len(hold_by)} người ({', '.join(hold_by)}) cùng lúc")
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
                    elif not any(same(mem[0], n) for n in names) and mem[0] not in lastperson:
                        E("C22", label, f"{sp_name} nói ngoài khung nhưng chưa từng có vị trí (chưa xuất hiện trong In frame nào); khai vị trí và hướng so với người nghe")
                    elif not any(same(mem[0], n) for n in names) and state[mem[0]] != "OFF":
                        E("C09", label, f"{sp_name} nói nhưng không ở trong khung và chưa khai NGOAI_KHUNG")
                    others = [key for key in state if key != mem[0] and state[key] in ("IN", "OFF")]
                    if not others:
                        E("C09", label, f"{sp_name} nói nhưng không còn ai trong cảnh để nghe")
            # ---- C04 xuyên clip và xuyên cảnh (ver 21): người cầm vật ở shot 1 so với người cầm cuối clip trước
            if i == 0:
                for o in objects:
                    if o["loai"] not in ("DI_DONG", "DAO_CU") or (o["bien_the"] and sp.get("bien_the") and o["bien_the"] != sp.get("bien_the")):
                        continue
                    kws = [x.lower() for x in L.split_kw(o["kw"])]
                    prior = obj_holders.get(o["id"])
                    if not kws or not prior or prior[0] == c["clip"]:
                        continue
                    now = {nm for nm, p in q["persons"].items() if any(holds(hands(p), x) for x in kws)}
                    inframe = set(q["persons"])
                    dropped = {h for h in prior[1] if any(same(h, n) for n in inframe)} - {h for h in prior[1] if any(same(h, n) for n in now)}
                    gained = {n for n in now if not any(same(n, h) for h in prior[1])}
                    if dropped or gained:
                        lo, hi = L.clip_order(prior[0]), L.clip_order(c["clip"])
                        ev = [r for r in ledger if r["su_kien"] in ("CAM", "DAT", "DUA", "HONG") and same(r["thuc_the"], o["id"]) and lo <= L.clip_order(r["clip"]) <= hi]
                        if not ev:
                            who = ", ".join(sorted(gained)) or ", ".join(sorted(dropped))
                            E("C04", label, f"{o['id']} đổi người cầm giữa {prior[0]} và {c['clip']} ({'vào tay ' + who if gained else 'rời tay ' + who}) mà không có sự kiện CAM, DAT, DUA hoặc HONG trong khoảng đó (vật tự chuyển tay giữa các cảnh)")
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
                        before = any(holds(hands(pp), x) for x in kws)
                        after = any(holds(hands(p), x) for x in kws)
                        if before != after:
                            ev = evs(c["clip"], ("CAM", "DAT", "DUA", "HONG"), o["id"], ok_shots)
                            if not ev:
                                E("C04", label, f"{o['id']} {'rời tay' if before else 'vào tay'} {nm} giữa hai shot mà không có sự kiện CAM, DAT, DUA hoặc HONG")
                    a, b = pose_class(pp.get("pose")), pose_class(p.get("pose"))
                    if a and b and a != b:
                        if not evs(c["clip"], ("DOI_TU_THE",), nm, ok_shots):
                            E("C05", label, f"{nm} đổi tư thế {a} thành {b} giữa hai shot mà không có sự kiện DOI_TU_THE")
        if seq:
            lq = seq[-1]
            for o in objects:
                if o["loai"] not in ("DI_DONG", "DAO_CU") or (o["bien_the"] and sp.get("bien_the") and o["bien_the"] != sp.get("bien_the")):
                    continue
                kws = [x.lower() for x in L.split_kw(o["kw"])]
                if not kws:
                    continue
                pers_ = lq["persons"] or {}
                if not pers_:
                    continue
                old_h = obj_holders.get(o["id"], (None, set()))[1]
                inframe = set(pers_)
                keep = {h for h in old_h if not any(same(h, n) for n in inframe)}
                cur = {nm for nm, p in pers_.items() if any(holds(hands(p), x) for x in kws)}
                obj_holders[o["id"]] = (c["clip"], keep | cur)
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
            if not [r for r in ledger if r["clip"] == c["clip"] and flt(r["giay"]) is not None and abs(flt(r["giay"]) - tt) <= THR["tieng_dong_lech_s"]]:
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
                    elif flt(r["giay"]) is not None:
                        # ver 23: nếu từ khóa nằm trong câu có mốc 'At X s' thì có ít nhất một mốc phải gần Giây của sự kiện
                        segs = re.split(r"(?=\bAt\s+[\d.]+\s*s\b)", txt)
                        times = []
                        for sg in segs:
                            mt = re.match(r"At\s+([\d.]+)\s*s\b", sg)
                            if mt and L.has_kw(sg, g):
                                times.append(float(mt.group(1).rstrip(".")))
                        if times and min(abs(t - flt(r["giay"])) for t in times) > THR["tu_khoa_lech_s"]:
                            E("C12", w, f"từ khóa {'|'.join(g)} trong prompt ở mốc {', '.join(f'{t:g}' for t in times)} s nhưng sổ ghi {flt(r['giay']):g} s (lệch quá {THR['tu_khoa_lech_s']:g} s): sửa Giây trong sổ hoặc mốc trong prompt")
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

    # ---- ver 22: C13 C14 C15 C17 C19 C20 -----------------------------------------------------------------------
    def okey(r):
        n = shot_no(r["shot"])
        return (L.clip_order(r["clip"]), 99 if n == "tail" else (n or 0), flt(r["giay"]) or 0)

    spec_shot = {cid: {sh["n"]: sh for sh in sp_.get("shots", [])} for cid, sp_ in specs.items()}
    for r in ledger:
        cid, n = r["clip"], shot_no(r["shot"])
        sh = spec_shot.get(cid, {}).get(n) if isinstance(n, int) else None
        cobj = clipdata.get(cid)
        if sh is None or cobj is None:
            continue
        w = f"Sổ trạng thái {r['ma']} ({cid} shot {n})"
        pers = persons_of(sh)
        ptxt = shot_text(cobj["prompt"], n) or ""
        # C13 người
        if r["su_kien"] == "VAO":
            pp = next((v for kk, v in pers.items() if same(kk, r["thuc_the"])), None)
            if pp and not ENTERING.search(" ".join(str(pp.get(k_, "")) for k_ in ("pose", "rel", "facing", "feet"))):
                E("C13", w, f"{r['thuc_the']} có sự kiện VAO ở shot {n} nhưng In frame của shot {n} đã đặt họ trong khung như đang đứng sẵn; In frame ghi trạng thái ĐẦU shot: bỏ họ khỏi In frame shot {n} (để hành động đưa vào) và đặt họ vào In frame shot sau, hoặc ghi pose 'outside the frame, enters at X s'")
        # C13 vật
        o = obj_ids.get(str(r["thuc_the"]).lower())
        if o and r["su_kien"] in ("CAM", "DAT"):
            ag = next((v for kk, v in pers.items() if same(kk, r["tac_nhan"])), None)
            kws = [x.lower() for x in L.split_kw(o["kw"])]
            if ag and kws:
                h = any(holds(hands(ag), x) for x in kws)
                if r["su_kien"] == "CAM" and h:
                    E("C13", w, f"{o['id']} được CAM ở shot {n} nhưng In frame đầu shot đã ghi {r['tac_nhan']} cầm vật (trạng thái sau sự kiện); ghi tay trống hoặc đang với tới")
                if r["su_kien"] == "DAT" and not h:
                    E("C13", w, f"{o['id']} được DAT ở shot {n} nhưng In frame đầu shot chưa ghi {r['tac_nhan']} đang cầm vật")
        # C13 tư thế
        if r["su_kien"] == "DOI_TU_THE":
            nxt = spec_shot.get(cid, {}).get(n + 1)
            a = pose_class((next((v for kk, v in pers.items() if same(kk, r["thuc_the"])), {}) or {}).get("pose"))
            b = pose_class((next((v for kk, v in persons_of(nxt or {}).items() if same(kk, r["thuc_the"])), {}) or {}).get("pose"))
            if a and b and a == b:
                E("C13", w, f"{r['thuc_the']} đổi tư thế ở shot {n} nhưng In frame shot {n + 1} vẫn ghi cùng tư thế ({a}); In frame shot sau phải thể hiện tư thế mới")
        # C15 cửa
        if r["su_kien"] in ("VAO", "ROI"):
            if CLOSEKIND.search(str(sh.get("kind", ""))) and not WIDE.search(str(sh.get("kind", ""))):
                E("C15", w, f"{r['su_kien']} {r['thuc_the']} xảy ra ở shot cận hoặc chèn ('{sh.get('kind')}') nên không thấy lối đi; dùng shot toàn hoặc trung cảnh thấy cửa")
            elif not DOORW.search(ptxt):
                E("C15", w, f"{r['su_kien']} {r['thuc_the']} qua lối vào/ra nhưng đoạn Shot {n} không nhắc cửa hay lối đi; ảnh địa điểm của shot phải thấy cửa và mô tả có cửa")
            for d in objects:
                if "door" not in d["id"].lower() or d["loai"] != "CO_DINH":
                    continue
                if not any(x.lower() in ptxt.lower() for x in L.split_kw(d["kw"])):
                    continue
                st0 = L.norm_ws((L.jparse(d["trang_thai"], {}) or {}).get(cid, {}).get("start", "")).lower()
                if "closed" in st0 and not [e for e in evs(cid, ("DOI_TRANG_THAI",), d["id"]) if okey(e) <= okey(r)]:
                    E("C15", w, f"{d['id']} đóng ở đầu {cid} mà {r['thuc_the']} đi qua; cần sự kiện DOI_TRANG_THAI mở cửa trước đó")
        # C17 tầm với
        if o and o.get("hop") and r["su_kien"] in ("CAM", "HONG", "DUA"):
            ag = next((v for kk, v in pers.items() if same(kk, r["tac_nhan"])), None)
            moved = [e for e in ledger if same(e["thuc_the"], o["id"]) and e["su_kien"] in ("CAM", "DAT", "DUA") and okey(e) < okey(r)]
            if ag and ag.get("xy") and not moved:
                dd = box_dist(tuple(ag["xy"]), o["hop"])
                lim = REACH_PUSH if r["su_kien"] == "DUA" else REACH
                if dd is not None and dd > lim:
                    E("C17", w, f"{r['tac_nhan']} {r['su_kien']} {o['id']} nhưng đứng cách vật {dd:.1f} m (tối đa {lim} m): đi lại gần bằng DI_CHUYEN hoặc dời vị trí trong In frame")
        # C20 phản ứng
        if r["su_kien"] == "PHAN_UNG":
            for ref in re.findall(r"\bS\d+\b", r["nguyen_nhan"]):
                cz = by_id.get(ref)
                if cz and cz["clip"] == cid and flt(cz["giay"]) is not None and flt(r["giay"]) is not None:
                    gap = flt(r["giay"]) - flt(cz["giay"])
                    if gap > THR["phan_ung_toi_da_s"]:
                        E("C20", w, f"phản ứng cách nguyên nhân {ref} {gap:.1f} s (tối đa {THR['phan_ung_toi_da_s']:g} s)")
    # C14 chuyển cảnh
    order_scenes = []
    for c in clips:
        if c["canh"] not in [x[0] for x in order_scenes]:
            order_scenes.append((c["canh"], []))
        next(x for x in order_scenes if x[0] == c["canh"])[1].append(c)
    for (sa, ca), (sb, cb) in zip(order_scenes, order_scenes[1:]):
        spa, spb = specs.get(ca[-1]["clip"]), specs.get(cb[0]["clip"])
        if not spa or not spb or not spa.get("shots") or not spb.get("shots"):
            continue
        endp = set(persons_of(sorted(spa["shots"], key=lambda z: z["n"])[-1]))
        firstb = set(persons_of(sorted(spb["shots"], key=lambda z: z["n"])[0]))
        for nm in endp:
            if not any(same(nm, x) for x in firstb):
                continue
            roi = [e for e in ledger if e["clip"] == ca[-1]["clip"] and e["su_kien"] == "ROI" and same(e["thuc_the"], nm)]
            vao = [e for e in ledger if e["clip"] in {x["clip"] for x in cb} and e["su_kien"] == "VAO" and same(e["thuc_the"], nm)]
            if not roi:
                E("C14", f"{cb[0]['clip']} shot 1", f"{nm} còn trong cảnh {sa} ở cuối {ca[-1]['clip']} rồi có mặt ở cảnh {sb} mà cảnh trước không có sự kiện ROI (rời bằng lối nào); thêm ROI ở {ca[-1]['clip']} và VAO ở cảnh {sb}")
            elif not vao:
                E("C14", f"{cb[0]['clip']} shot 1", f"{nm} rời cảnh {sa} (ROI) nhưng vào cảnh {sb} không có sự kiện VAO")
    # C19 vật xuất hiện trong tay không nguồn
    seen = set()
    for c in clips:
        sp_ = specs.get(c["clip"])
        if not sp_:
            continue
        for sh in sorted(sp_.get("shots", []), key=lambda z: z["n"]):
            for o in objects:
                if o["loai"] not in ("DI_DONG", "DAO_CU") or (o["bien_the"] and sp_.get("bien_the") and o["bien_the"] != sp_.get("bien_the")):
                    continue
                kws = [x.lower() for x in L.split_kw(o["kw"])]
                if not kws or o["id"] in seen:
                    continue
                who = [nm for nm, p in persons_of(sh).items() if any(holds(hands(p), x) for x in kws)]
                if not who:
                    continue
                seen.add(o["id"])
                evok = [e for e in ledger if same(e["thuc_the"], o["id"]) and e["su_kien"] in ("CAM", "DUA", "DAT", "HONG") and L.clip_order(e["clip"]) <= L.clip_order(c["clip"])]
                # ver 23: trạng thái đầu cảnh của vật (Sổ đồ vật, cột Trạng thái theo clip) đã khai vật đang trong tay người đó thì không cần CAM
                st0 = ((L.jparse(o.get("trang_thai"), {}) or {}).get(c["canh"]) or {}).get("start", "") if isinstance(L.jparse(o.get("trang_thai"), {}), dict) else ""
                declared = bool(re.search(r"\bhand\b|" + re.escape(who[0]), str(st0), re.I))
                if not evok and not declared and not str(o.get("vi_tri_cam") or "").strip():
                    E("C19", f"{c['clip']} shot {sh['n']}", f"{o['id']} xuất hiện trong tay {who[0]} nhưng không có CAM, DUA, DAT nào đưa vật vào và Sổ đồ vật không khai vị trí cầm (vi_tri_cam)")
    # ---- C23 trục 180 độ (ver 23) -----------------------------------------------------------------------------------
    stations = TM.load_stations_wb(wb)
    for c in clips:
        sp_ = specs.get(c["clip"])
        if not sp_:
            continue
        shs = sorted(sp_.get("shots", []), key=lambda z: z["n"])
        for a_, b_ in zip(shs, shs[1:]):
            ra, rb = stations.get(a_.get("st")), stations.get(b_.get("st"))
            if not ra or not rb:
                continue
            pa, pb = persons_of(a_), persons_of(b_)
            both = [n for n in pa if n in pb and pa[n].get("xy") and pb[n].get("xy")]
            def off(rec, p):
                inf = TM.screen_info(rec, tuple(p["xy"]))
                return inf["off"] if inf["inside"] else None
            for i in range(len(both)):
                for j in range(i + 1, len(both)):
                    x, y = both[i], both[j]
                    if any(math.hypot(pa[n]["xy"][0] - pb[n]["xy"][0], pa[n]["xy"][1] - pb[n]["xy"][1]) > STILL for n in (x, y)):
                        continue
                    oa = (off(ra, pa[x]), off(ra, pa[y]))
                    ob = (off(rb, pb[x]), off(rb, pb[y]))
                    if None in oa or None in ob:
                        continue
                    da, db = oa[0] - oa[1], ob[0] - ob[1]
                    if da * db < 0 and min(abs(da), abs(db)) > 3:
                        E("C23", f"{c['clip']} shot {a_['n']} sang {b_['n']}", f"{x} và {y} đứng yên nhưng thứ tự trái phải trên màn hình bị đảo giữa hai shot (máy {a_.get('st')} sang {b_.get('st')} nhảy qua đường nối hai người, vi phạm trục 180 độ): đổi trạm shot {b_['n']} về cùng phía, hoặc thêm shot trung gian hoặc sự kiện đổi chỗ")
    # ---- C24 đường đi xuyên vật cản (ver 23) --------------------------------------------------------------------------
    def seg_hits_box(p0, p1, box, shrink=0.05):
        try:
            x0, y0, x1, y1 = [float(v) for v in str(box).split(",")]
        except Exception:
            return False
        x0, y0, x1, y1 = min(x0, x1) + shrink, min(y0, y1) + shrink, max(x0, x1) - shrink, max(y0, y1) - shrink
        if x0 >= x1 or y0 >= y1:
            return False
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        t0, t1 = 0.0, 1.0
        for pp, qq in ((-dx, p0[0] - x0), (dx, x1 - p0[0]), (-dy, p0[1] - y0), (dy, y1 - p0[1])):
            if abs(pp) < 1e-9:
                if qq < 0:
                    return False
            else:
                t = qq / pp
                if pp < 0:
                    t0 = max(t0, t)
                else:
                    t1 = min(t1, t)
                if t0 > t1:
                    return False
        return True
    for c in clips:
        sp_ = specs.get(c["clip"])
        if not sp_:
            continue
        shs = sorted(sp_.get("shots", []), key=lambda z: z["n"])
        for a_, b_ in zip(shs, shs[1:]):
            pa, pb = persons_of(a_), persons_of(b_)
            for nm in pa:
                if nm not in pb or not pa[nm].get("xy") or not pb[nm].get("xy"):
                    continue
                p0, p1 = tuple(pa[nm]["xy"]), tuple(pb[nm]["xy"])
                if math.hypot(p1[0] - p0[0], p1[1] - p0[1]) <= STILL:
                    continue
                evm = [e for e in ledger if e["clip"] == c["clip"] and same(e["thuc_the"], nm) and e["su_kien"] in ("DI_CHUYEN", "VAO")
                       and shot_no(e["shot"]) in (a_["n"], b_["n"])]
                if any(AROUND.search(e["cach"] or "") for e in evm):
                    continue
                for o in objects:
                    if o["loai"] != "CO_DINH" or not o["hop"]:
                        continue
                    if o["bien_the"] and sp_.get("bien_the") and o["bien_the"] != sp_.get("bien_the"):
                        continue
                    if seg_hits_box(p0, p1, o["hop"]):
                        E("C24", f"{c['clip']} shot {a_['n']} sang {b_['n']}", f"{nm} đi từ {p0} đến {p1} theo đường thẳng cắt {o['id']} (hộp {o['hop']}): thêm lối đi vòng vào Cách thức của DI_CHUYEN (around, past...) hoặc dời vị trí")
                        break
    # ---- C25 nguyên nhân cùng cảnh (ver 23) --------------------------------------------------------------------------
    line_scene = {ln["ma"]: ln["canh"] for ln in L.script_lines(wb)}
    for r in ledger:
        if r["su_kien"] not in ("PHAN_UNG", "BIET"):
            continue
        w = f"Sổ trạng thái {r['ma']}"
        for ref in re.findall(r"\bS\d+\b", r["nguyen_nhan"]):
            cz = by_id.get(ref)
            if cz and cz["canh"] and r["canh"] and cz["canh"] != r["canh"]:
                E("C25", w, f"{r['su_kien']} ở cảnh {r['canh']} nhưng nguyên nhân {ref} thuộc cảnh {cz['canh']}: điều đã thấy hoặc nghe phải xảy ra trong cùng cảnh")
        for code, sc in line_scene.items():
            if code in r["nguyen_nhan"] and sc and r["canh"] and sc != r["canh"] and code not in r["nguon"]:
                E("C25", w, f"{r['su_kien']} ở cảnh {r['canh']} nhưng nguyên nhân là dòng {code} thuộc cảnh {sc}")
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
    ap.add_argument("--waive", action="append", default=[], help="MÃ:CHUỖI_VỊ_TRÍ:LÝ_DO (lý do bắt buộc)")
    a = ap.parse_args()
    wb = load_workbook(a.xlsx)
    errs = check(wb, a.clip, a.audit)
    waivers = []
    for w in a.waive:
        parts = w.split(":", 2)
        if len(parts) < 3 or not parts[2].strip():
            print(f"[ERROR] ngoại lệ '{w}' thiếu lý do (dạng MÃ:CHUỖI_VỊ_TRÍ:LÝ_DO)")
            sys.exit(1)
        waivers.append(tuple(x.strip() for x in parts))
    for r in L.sheet_rows(wb, "Ngoại lệ") or []:
        if r["ma_loi"] and r["ly_do"]:
            waivers.append((r["ma_loi"], r["vi_tri"], r["ly_do"]))
    kept, waived = [], []
    for e in errs:
        hit = next((w for w in waivers if w[0] == e[0] and w[1] in e[1]), None)
        (waived if hit else kept).append((e, hit))
    errs = [e for e, _ in kept]
    for (code, where, msg), hit in waived:
        print(f"[NGOẠI LỆ] {code} {where}: {msg} | lý do: {hit[2]} (ghi vào Rủi ro còn mở)")
    for code, where, msg in errs:
        print(f"[ERROR] {code} {where}: {msg}")
    print(f"=> {len(errs)} lỗi" if errs else "=> ĐẠT (nhân quả: sổ và đặc tả khớp)" + (f", {len(waived)} ngoại lệ" if waived else ""))
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
