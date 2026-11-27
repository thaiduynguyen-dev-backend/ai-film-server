# -*- coding: utf-8 -*-
"""Kiểm một tệp tập (KB-TAP v1). Dùng:
  python kiem_tap.py TAP.md [--prev TAP_TRUOC.md] [--state FILE.json|xlsx] [--level NHE|VUA] [--json] [--paywall]
Mã: E = lỗi (phải sửa), W = cảnh báo (đọc và quyết). Thoát mã 1 nếu có E.
Hiện diện: hien_dien: TRONG|NGOAI trong KHOI_TAO/THOAT, dòng "vao:" / "ra:" trong beat; E21 xuất hiện không có cảnh vào, E22 ra rồi hành động lại mà không vào, E23 giả định chưa xác nhận.
Quy tắc đo được bằng script; phần còn lại (động cơ, nhân quả, nhịp) là đọc hiểu, xem references/.
"""
import argparse, json, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kb_lib as K

# ------------------------------------------------------------- danh sách mẫu (khớp theo CỤM, có ranh giới từ)
CAMERA_RE = re.compile(
    r"(?<!\w)(close[- ]?up|wide shot|wide angle|medium shot|two[- ]?shot|pan|tilt|zoom|dolly|tracking shot|crane|fade|"
    r"flash\s*cut|match cut|cut to|camera|lens|slow motion|b-roll|"
    r"cận cảnh|toàn cảnh|trung cảnh|lia máy|máy quay|ống kính|góc máy|góc rộng|đẩy máy|chuyển cảnh|dựng phim|ống kính)(?!\w)", re.I)
VERBS = ("tát|đấm|thụi|đá|đạp|xô|đẩy|giằng|giật|kéo|nắm|giữ|siết|bóp|ôm|hôn|chạm|vuốt|xoa|đập|quật|ném|chọc|véo|"
         "ghì|bẻ|túm|nhéo|cào|cắn|đè|quẹt|gạt|kẹp|dí")
TARGETS = ("tay|cổ tay|cánh tay|bàn tay|cằm|má|mặt|vai|người|tóc|cổ|ngực|lưng|đầu|trán|chân|bụng|eo|cô|anh|bà|ông|hắn|nó")
NOT_BODY_AFTER = r"(?!\s+(?:bàn|đá|sàn|nước|gương|kính|tường|đồng|ghế|đất|thảm|lò|cửa))"
CONTACT_CORE = (rf"(?<!\w)(?:{VERBS})(?:\s+(?:lấy|chặt|mạnh|nhẹ|vào|lên|xuống|sát|ngay|rồi|cả|hai|một|bên))*"
                rf"(?:\s+\w+){{0,1}}?\s+(?:{TARGETS}){NOT_BODY_AFTER}(?!\w)")
SELF_AFTER = re.compile(r"^\s*(?:mình|của mình|bản thân|riêng)", re.I)
TEXT_RE = re.compile(r"(?<!\w)(chữ ký|dòng chữ|ghi rõ|đọc được|biển hiệu|biển tên|số tiền|logo|tiêu đề|phụ đề|watermark|chú thích|"
                     r"in chữ|khắc chữ|viết chữ)(?!\w)", re.I)
QUOTED_CAPS_RE = re.compile(r"[\"“'][A-Z][A-Z0-9 ,.:$!?\-]{2,}[\"”']")
THREAT_EN = re.compile(r"\b(kill|kills|killed|die|dies|dead|death|murder|suffocate|strangle|choke|pull the plug|ventilator|"
                       r"life support|break your neck|shoot|stab|bury you|end your life)\b", re.I)
THREAT_VI = re.compile(r"(?<!\w)(giết|chết|đền mạng|tử vong|máy thở|ống thở|bóp cổ|thủ tiêu|diệt khẩu|mạng sống|rút ống)(?!\w)", re.I)
MEDICAL_RE = re.compile(r"(?<!\w)(máy thở|ống thở|truyền dịch|dây truyền|ventilator|iv drip|life support|ống truyền)(?!\w)", re.I)
INSULT_RE = re.compile(r"(?<!\w)(con khốn|đồ khốn|bitch|bastard|whore|slut)(?!\w)", re.I)
FILLER_RE = re.compile(r"(?<!\w)(không khí ngưng đọng|thời gian như ngừng trôi|tim đập thình thịch|nụ cười lạnh lẽo|"
                       r"ngực phập phồng|ánh mắt sắc lạnh|ánh mắt lạnh băng|hít sâu một hơi|lạo xạo|ghìm lực|gió lùa qua)(?!\w)", re.I)
IMPACT_RE = re.compile(r"(?<!\w)(chỉ tay|chỉ thẳng|ép|quát|ném|đẩy|giật|nắm|giữ cằm|dí|dồn|chắn|đe|trừng|nhìn xuống|ra lệnh)(?!\w)", re.I)
REACT_RE = re.compile(r"(?<!\w)(khựng|co|lùi|nhìn|quay|giật mình|siết|thở|chớp|cúi|ngẩng|nghiến|cứng|nuốt|mím|đứng yên|"
                      r"không nao núng|rụt|cau|nhướn|hạ|ngước)(?!\w)", re.I)
PAYWALL_OK_END = ("DONG_BANG_TOI_HAU_THU", "DONG_BANG_HANH_DONG")


class Report:
    def __init__(self):
        self.items = []

    def add(self, code, where, msg):
        self.items.append({"code": code, "where": where, "msg": msg})

    @property
    def errors(self):
        return [x for x in self.items if x["code"].startswith("E")]


def norm_ws(s):
    return re.sub(r"\s+", " ", (s or "").strip().lower())


def check(tap, args, prev=None, state=None):
    R = Report()
    meta = tap.meta
    lang = (meta.get("ngon_ngu_thoai") or (state or {}).get("language") or "EN").upper()
    level = (args.level or meta.get("muc_nhay_cam") or (state or {}).get("sensitivity") or "NHE").upper()
    allowed_contact = [x.strip().lower() for x in re.split(r"[;,]", meta.get("cho_phep_cham", "")) if x.strip()] if level == "VUA" else []
    exceptions = [x.strip().lower() for x in re.split(r"[;,]", meta.get("chu_ngoai_le", "")) if x.strip()]
    med_ok = meta.get("thiet_bi_y_te", "").lower().startswith("cho")

    # --- E01 cấu trúc
    for ln, msg in tap.errors:
        R.add("E01", f"dòng {ln}", msg)
    if tap.number is None:
        R.add("E01", "đầu tệp", "thiếu dòng '=== TẬP N: Tiêu đề ==='")
    if not meta:
        R.add("E01", "META", "thiếu khối [META]")
    if not tap.init:
        R.add("E01", "KHOI_TAO", "thiếu khối [KHOI_TAO]")
    if not tap.exit:
        R.add("E01", "THOAT", "thiếu khối [THOAT]")
    if not tap.scenes:
        R.add("E01", "CANH", "thiếu thẻ [CANH]")
    if len(tap.beats) < 3:
        R.add("E01", "BEAT", f"chỉ có {len(tap.beats)} beat (cần ít nhất 3)")
    if len(tap.beats) > 12:
        R.add("W21", "BEAT", f"{len(tap.beats)} beat: tập dài, kiểm có cảnh độn không")

    # --- E02 META
    need = ["du_an", "ngon_ngu_thoai", "muc_nhay_cam", "loai_tap", "cau_treo", "kieu_ket", "kieu_mo_tap_sau", "diem_noi", "tai_san_moi", "gia_dinh"]
    for k in need:
        if not meta.get(k):
            R.add("E02", "META", f"thiếu trường {k}")
    enums = {"cau_treo": K.CLIFF_TYPES, "kieu_ket": K.END_TYPES, "kieu_mo_tap_sau": K.OPEN_TYPES + ["HET"],
             "muc_nhay_cam": K.SENS_LEVELS, "ngon_ngu_thoai": ["EN", "VI"]}
    for k, vals in enums.items():
        if meta.get(k) and meta[k].upper() not in vals:
            R.add("E02", "META", f"{k}={meta[k]} không thuộc {vals}")
    if meta.get("kieu_mo_tap_sau", "").upper() != "HET" and not meta.get("cao_trao_dau_tap_sau"):
        R.add("E02", "META", "thiếu cao_trao_dau_tap_sau (3 giây đầu tập sau giải quyết gì)")
    if getattr(args, "paywall", False) and not meta.get("cau_hoi_mo"):
        R.add("E20", "META", "tập chạm ngưỡng paywall phải có cau_hoi_mo (câu hỏi hoặc thế kẹt còn mở); không giải quyết trong tập này")

    gd = (meta.get("gia_dinh") or "").strip().lower()
    if gd and gd not in ("khong", "không", "none", "-"):
        R.add("E23", "META", f"khối khởi tạo dựa trên giả định chưa xác nhận ({meta.get('gia_dinh')[:80]}): hỏi người dùng hoặc viết sao cho không phụ thuộc (nhân vật vắng mặt, hoặc có cảnh vào)")
    names = set(tap.init.keys()) - {"chung"}
    # --- thoại
    seq_dialogue = 0
    for b in tap.beats:
        for it in b.items:
            if it[0] == "action":
                seq_dialogue = 0
                continue
            d = it[1]
            where = f"{b.id} dòng {d.line_no}"
            seq_dialogue += 1
            if seq_dialogue >= 3:
                R.add("E05", where, f"{seq_dialogue} khối thoát liên tiếp không có hành động xen giữa (tối đa 2)")
            if d.code != "VO" and d.code not in K.FUNC_CODES:
                R.add("E03", where, f"mã chức năng {d.code} không thuộc 8 mã")
            if d.speaker not in names and names:
                R.add("W24", where, f"người nói {d.speaker} không có trong KHOI_TAO")
            if d.quote is None:
                R.add("E03", where, "thiếu dòng trích dẫn lời thoại")
                continue
            q = d.quote
            n = K.count(q)
            if d.numbered is None:
                R.add("E03", where, "thiếu dòng đánh số '(từ(1) từ(2)...) -> N'")
            else:
                nums = [x[1] for x in d.numbered]
                if nums != list(range(1, len(nums) + 1)):
                    R.add("E03", where, "số thứ tự trong danh sách đánh số không liên tục")
                if d.claimed != (nums[-1] if nums else None):
                    R.add("E03", where, f"số ghi sau '->' là {d.claimed} nhưng số cuối danh sách là {nums[-1] if nums else '?'}")
                a = [K.norm_tok(x[0]) for x in d.numbered]
                b2 = [K.norm_tok(x) for x in K.tokens(q)]
                if a != b2:
                    R.add("E03", where, f"danh sách đánh số không khớp câu thật (đánh số {len(a)}, câu thật {len(b2)})")
                if len(nums) != n:
                    R.add("E03", where, f"đánh số {len(nums)} đơn vị nhưng đếm bằng script ra {n}")
            if d.code == "VO":
                lim = K.MAX_VO_EN if lang == "EN" else K.MAX_VO_VI
            elif (d.flag or "").upper() == "GAP":
                lim = K.MAX_EN_URGENT if lang == "EN" else K.MAX_VI_URGENT
            else:
                lim = K.MAX_EN if lang == "EN" else K.MAX_VI
            if n > lim:
                R.add("E04", where, f"thoại {n} {'từ' if lang == 'EN' else 'âm tiết'} vượt trần {lim}: \"{q[:50]}\"")
            thr = THREAT_EN.search(q) or THREAT_VI.search(q)
            if thr:
                R.add("E09", where, f"thoại có từ đe dọa mạng sống hoặc thiết bị y tế: '{thr.group(0)}' (nền tảng chặn)")
            if INSULT_RE.search(q):
                R.add("W09", where, "lời lăng mạ")

    # --- hành động: máy quay, chạm, chữ, y tế, độn, phản ứng
    for bi, b in enumerate(tap.beats):
        for it in b.items:
            if it[0] != "action":
                continue
            text, ln = it[1], it[2]
            where = f"{b.id} dòng {ln}"
            for m in CAMERA_RE.finditer(text):
                R.add("E06", where, f"từ máy quay hoặc hậu kỳ: '{m.group(0)}'")
            for m in re.finditer(CONTACT_CORE, text, re.I):
                tail = text[m.end():m.end() + 14]
                if SELF_AFTER.match(tail):
                    continue
                span = text[max(0, m.start() - 6):m.end() + 6].lower()
                if any(a in span for a in allowed_contact):
                    R.add("W07", where, f"chạm người được phép theo META (mức VUA, cần có tiền lệ đã qua): '{m.group(0)}'")
                else:
                    R.add("E07", where, f"hành động chạm hoặc tác động lên người (mức {level}): '{m.group(0)}'")
            for m in TEXT_RE.finditer(text):
                ok = any(x in text.lower() for x in exceptions)
                R.add("W08" if ok else "E08", where, f"chữ hiển thị: '{m.group(0)}'" + (" (đạo cụ ngoại lệ trong META)" if ok else ""))
            for m in QUOTED_CAPS_RE.finditer(text):
                ok = any(x in text.lower() for x in exceptions)
                R.add("W08" if ok else "E08", where, f"chữ in hoa trong dấu ngoặc: {m.group(0)}")
            if not med_ok:
                for m in MEDICAL_RE.finditer(text):
                    R.add("E09", where, f"thiết bị y tế duy trì sự sống: '{m.group(0)}' (dùng patient monitor, người bệnh nằm yên)")
            for m in FILLER_RE.finditer(text):
                R.add("W19", where, f"cụm sáo hoặc câu độn thường gặp: '{m.group(0)}' (xóa nếu không đổi thông tin)")
    # phản ứng
    for bi, b in enumerate(tap.beats):
        txt = K.action_text(b)
        if IMPACT_RE.search(txt) and any(n in txt for n in names):
            nxt = K.action_text(tap.beats[bi + 1]) if bi + 1 < len(tap.beats) else ""
            if not (b.phan_ung or REACT_RE.search(txt) or REACT_RE.search(nxt)):
                R.add("W10", b.id, "có hành động tác động lên nhân vật khác nhưng chưa thấy phản ứng nhìn thấy được")

    # --- vị trí, tay
    init_pos = {c: K.parse_xy(v.get("xy", "")) for c, v in tap.init.items() if c != "chung"}
    pos = dict(init_pos)
    hands = {c: {"T": K.machine_item(v.get("tay_trai", "-")), "P": K.machine_item(v.get("tay_phai", "-"))}
             for c, v in tap.init.items() if c != "chung"}
    for c, v in tap.init.items():
        if c == "chung":
            continue
        for key in ("xy", "tay_trai", "tay_phai", "trang_phuc"):
            if not v.get(key):
                R.add("E01", f"KHOI_TAO {c}", f"thiếu {key}")
        kc = v.get("khoang_cach", "")
        for other, dv in re.findall(r"([A-Za-z][A-Za-z0-9]*)\s+(\d+(?:\.\d+)?)", kc):
            if other in init_pos and init_pos.get(c) and init_pos.get(other):
                real = K.dist(init_pos[c], init_pos[other])
                if abs(real - float(dv)) > 0.15:
                    R.add("E12", f"KHOI_TAO {c}", f"khoang_cach {other} {dv} m nhưng từ xy tính ra {real:.2f} m")
    do_vat_scene = {}
    for s in tap.scenes:
        do_vat_scene[s["id"]] = {x.strip() for x in re.split(r"[;,]", s.get("do_vat", "")) if x.strip()}
    for bi, b in enumerate(tap.beats):
        scene_items = {re.sub(r"\(.*", "", x).strip() for x in do_vat_scene.get(b.scene, set())}
        if b.raw_tay_line is None and re.search(r"(?<!\w)(cầm|nhấc|rút|đặt|buông|nhặt|cất|giơ)(?!\w)", K.action_text(b)):
            R.add("W11", b.id, "có động từ cầm, đặt, nhặt nhưng beat chưa có dòng 'tay:' (không kiểm được hai tay)")
        for who, st in b.tay.items():
            old = hands.setdefault(who, {"T": "-", "P": "-"})
            for side in ("T", "P"):
                a, nw = K.machine_item(old[side]), K.machine_item(st[side])
                if a != "-" and nw != "-" and a != nw:
                    R.add("E10", f"{b.id} {who}", f"tay {side} đổi trực tiếp từ {a} sang {nw}, phải buông (tay rỗng) trước")
                if nw != "-" and not nw.startswith("->") and scene_items and nw not in scene_items and nw not in (state or {}).get("props", {}):
                    R.add("W11", f"{b.id} {who}", f"vật {nw} chưa có trong do_vat của cảnh hoặc danh mục đạo cụ")
                old[side] = nw
        for who, xy in b.vitri.items():
            if pos.get(who) and K.dist(pos[who], xy) > 0.35:
                txt = K.action_text(b).lower()
                words = {"một": 1, "hai": 2, "ba": 3, "bốn": 4, "năm": 5, "sáu": 6, "bảy": 7, "tám": 8, "chín": 9, "mười": 10}
                steps = 0
                for m in re.finditer(r"(một|hai|ba|bốn|năm|sáu|bảy|tám|chín|mười|\d+)\s+(?:bước|bước chân)", txt):
                    g = m.group(1)
                    steps = max(steps, int(g) if g.isdigit() else words.get(g, 0))
                if "bước" in txt and steps == 0:
                    steps = 1
                if steps and K.dist(pos[who], xy) > steps * K.STEP_M + 0.25:
                    R.add("E12", f"{b.id} {who}", f"dịch chuyển {K.dist(pos[who], xy):.2f} m nhưng chỉ ghi {steps} bước (0,7 m mỗi bước)")
                elif not steps:
                    R.add("W12", f"{b.id} {who}", f"dịch chuyển {K.dist(pos[who], xy):.2f} m mà hành động không ghi bước đi hoặc di chuyển")
            pos[who] = xy


    # --- hiện diện: ai trong phòng, ai ngoài phòng (E21, E22)
    def hd(block):
        return {c: (v.get("hien_dien", "TRONG").split(";")[0].strip().upper()) for c, v in block.items() if c != "chung"}
    init_hd = hd(tap.init)
    exit_hd = hd(tap.exit)
    first_use = {}
    for bi, b in enumerate(tap.beats):
        used = set(b.tay) | set(b.vitri) | {x[1].speaker for x in b.items if x[0] == "dialogue"}
        txt = K.action_text(b)
        used |= {n for n in names | set(init_hd) if re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)", txt)}
        for n in used:
            first_use.setdefault(n, bi)
    entries = {}
    exits_ = {}
    for bi, b in enumerate(tap.beats):
        for n, note in b.vao:
            entries.setdefault(n, bi)
        for n, note in b.ra:
            exits_.setdefault(n, bi)
    cp = K.presence_latest(args.state) if getattr(args, "state", None) and str(args.state).lower().endswith(".xlsx") else {}
    for c in init_hd:
        outside = init_hd[c] == "NGOAI"
        if not outside and prev is not None and (prev.meta.get("kieu_mo_tap_sau") or "").upper() == "LIEN_MACH":
            if c not in prev.exit:
                R.add("E21", f"KHOI_TAO {c}", f"{c} không có trong THOAT tập {prev.number}: xuất hiện không có cảnh vào (thêm beat 'vao:' hoặc bỏ nhân vật)")
            elif hd(prev.exit).get(c) == "NGOAI":
                R.add("E21", f"KHOI_TAO {c}", f"{c} ở ngoài phòng ở cuối tập {prev.number} nhưng khởi tạo tập này ở trong phòng mà không có cảnh vào")
        if not outside and c in cp and cp[c][0] == "NGOAI":
            has_entry = c in entries
            if not has_entry:
                R.add("E21", f"KHOI_TAO {c}", f"Sổ chuẩn ghi {c} ngoài phòng ({cp[c][1][:70]}) mà khởi tạo ở trong phòng và không có beat 'vao:'")
        if outside:
            if c not in entries and c in first_use:
                R.add("E21", f"{tap.beats[first_use[c]].id} {c}", f"{c} bắt đầu ngoài phòng nhưng xuất hiện ở beat {tap.beats[first_use[c]].id} mà không có 'vao:' trước đó")
            elif c in entries and c in first_use and entries[c] > first_use[c]:
                R.add("E21", f"{tap.beats[first_use[c]].id} {c}", f"{c} hành động ở beat {tap.beats[first_use[c]].id} trước khi vào ở beat {tap.beats[entries[c]].id}")
    for c, bi in exits_.items():
        for bj in range(bi + 1, len(tap.beats)):
            b = tap.beats[bj]
            if c in entries and entries[c] <= bj:
                break
            used = c in b.tay or c in b.vitri or any(x[0] == "dialogue" and x[1].speaker == c for x in b.items)
            if used:
                R.add("E22", f"{b.id} {c}", f"{c} đã rời phòng ở beat {tap.beats[bi].id} nhưng hành động ở {b.id} mà không có 'vao:'")
                break
        if exit_hd.get(c) == "TRONG" and not (c in entries and entries[c] > bi):
            R.add("E22", f"THOAT {c}", f"{c} rời phòng ở {tap.beats[bi].id} nhưng khối thoát ghi hien_dien: TRONG")

    # --- khung cuối thật của clip cuối tập trước (E24): video là chuẩn
    if getattr(args, "state", None) and str(args.state).lower().endswith(".xlsx") and tap.number:
        fclip, frow = K.last_frame(args.state, tap.number - 1)
        if frow:
            for c, v in tap.init.items():
                if c == "chung" or c in entries or v.get("hien_dien", "TRONG").split(";")[0].strip().upper() == "NGOAI":
                    continue
                row = frow.get(c)
                if row is None:
                    R.add("W24", f"KHOI_TAO {c}", f"khung cuối thật {fclip} không có dòng cho {c} (kiểm nguồn xuất hiện)")
                    continue
                for key, k2, lab in (("tay_trai", "tay_trai", "tay trái"), ("tay_phai", "tay_phai", "tay phải")):
                    real = (row[k2] or "").strip()
                    if real and real.upper() != "CHƯA RÕ" and K.machine_item(real) != K.machine_item(v.get(key, "-")):
                        R.add("E24", f"KHOI_TAO {c}", f"{lab}: khung cuối thật {fclip} là '{real}' nhưng khối khởi tạo ghi '{v.get(key)}' (video là chuẩn)")
                rxy, ixy = K.parse_xy(row["xy"]), K.parse_xy(v.get("xy", ""))
                if rxy and ixy and K.dist(rxy, ixy) > 0.35:
                    R.add("E24", f"KHOI_TAO {c}", f"vị trí: khung cuối thật {fclip} ở {rxy} nhưng khối khởi tạo ở {ixy}")

    # --- diễn xuất và mật độ thoại: W13, W15, W16
    pos2 = {c: K.parse_xy(v.get("xy", "")) for c, v in tap.init.items() if c != "chung"}
    hand2 = {c: (K.machine_item(v.get("tay_trai", "-")), K.machine_item(v.get("tay_phai", "-"))) for c, v in tap.init.items() if c != "chung"}
    for b in tap.beats:
        present = set(b.tay) | set(b.vitri)
        txt = K.action_text(b)
        speakers = {x[1].speaker for x in b.items if x[0] == "dialogue"}
        acts = speakers | set(b.dien) | {n for n in present | names if re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)", txt)}
        for n in sorted(present - acts):
            R.add("W15", b.id, f"{n} có mặt trong beat nhưng không có hành động, lời thoại hay dòng 'dien:' (chỉ đứng); thêm body language")
        a_units = sum(K.count(x[1]) for x in b.items if x[0] == "action")
        if len(present) >= 2 and a_units > 60 and not speakers:
            R.add("W16", b.id, f"beat có {len(present)} nhân vật, {a_units} đơn vị hành động mà không có lượt thoại nào (cảnh đối đầu thường cần thoại)")
        moved = set(n for n, _ in b.vao) | set(n for n, _ in b.ra)
        for who, xy in b.vitri.items():
            if pos2.get(who) and K.dist(pos2[who], xy) > 0.35:
                moved.add(who)
            pos2[who] = xy
        for who, st_ in b.tay.items():
            now = (K.machine_item(st_["T"]), K.machine_item(st_["P"]))
            if hand2.get(who) and hand2[who] != now:
                moved.add(who)
            hand2[who] = now
        if len(moved) > 2:
            R.add("W13", b.id, f"{len(moved)} nhân vật đổi vị trí hoặc đổi vật trong một beat ({', '.join(sorted(moved))}); tối đa 2 'chủ động' (xem tap-chi-tiet.md mục 3)")

    # --- khối thoát so với beat cuối
    for c, v in tap.exit.items():
        if c == "chung":
            continue
        if c in hands:
            for side, key in (("T", "tay_trai"), ("P", "tay_phai")):
                if K.machine_item(v.get(key, "-")) != K.machine_item(hands[c][side]):
                    R.add("E11", f"THOAT {c}", f"{key} khối thoát là {K.machine_item(v.get(key,'-'))} nhưng beat cuối cho {hands[c][side]}")
        exy = K.parse_xy(v.get("xy", ""))
        if exy and pos.get(c) and K.dist(exy, pos[c]) > 0.1:
            R.add("E11", f"THOAT {c}", f"xy khối thoát {exy} khác vị trí cuối beat {pos[c]}")
    missing_exit = [c for c in tap.init if c != "chung" and c not in tap.exit]
    if missing_exit:
        R.add("E01", "THOAT", f"thiếu bản ghi thoát cho {', '.join(missing_exit)}")

    # --- nối với tập trước
    if prev is not None:
        pm = (prev.meta.get("kieu_mo_tap_sau") or "").upper()
        if pm == "LIEN_MACH":
            for c, v in prev.exit.items():
                a = {k: norm_ws(x) for k, x in v.items()}
                b_ = {k: norm_ws(x) for k, x in tap.init.get(c, {}).items()}
                if c not in tap.init:
                    R.add("E13", f"nối T{prev.number}->T{tap.number}", f"{c} có trong THOAT tập trước nhưng không có trong KHOI_TAO")
                    continue
                for k in a:
                    if a[k] != b_.get(k):
                        R.add("E13", f"nối T{prev.number}->T{tap.number} {c}.{k}", f"THOAT: '{v[k]}' khác KHOI_TAO: '{tap.init[c].get(k)}'")
        elif pm == "CUT":
            pass

    # --- trạng thái
    if state:
        chars, props, locs = state.get("characters", {}), state.get("props", {}), state.get("locations", {})
        new_assets = [x.strip().lower() for x in re.split(r"[;,]", meta.get("tai_san_moi", "")) if x.strip()]
        for c in names:
            if chars and c not in chars and c.lower() not in new_assets:
                R.add("W18", f"KHOI_TAO {c}", "nhân vật chưa có trong trạng thái và không khai trong tai_san_moi")
        for s in tap.scenes:
            d = s.get("dia_diem")
            if d and locs and d not in locs and d.lower() not in new_assets:
                R.add("W18", s["id"], f"địa điểm {d} chưa có trong trạng thái và không khai trong tai_san_moi")
        cs = state.get("costumes", {})
        for c, v in tap.init.items():
            if c == "chung":
                continue
            want = None
            for rng, code in (cs.get(c) or {}).items():
                m = re.match(r"^(\d+)-(\d+)$", rng)
                if m and int(m.group(1)) <= (tap.number or 0) <= int(m.group(2)):
                    want = code
            if want and norm_ws(v.get("trang_phuc", "")).split(" ")[0] != norm_ws(want).split(" ")[0]:
                R.add("E17", f"KHOI_TAO {c}", f"trang phục {v.get('trang_phuc')} khác lịch trang phục tập {tap.number} ({want})")
        for sid, sec in state.get("secrets", {}).items():
            kws = [k.lower() for k in sec.get("tu_khoa", [])]
            knows = sec.get("biet", {})
            for b in tap.beats:
                for it in b.items:
                    if it[0] != "dialogue" or not it[1].quote:
                        continue
                    low = it[1].quote.lower()
                    if any(k in low for k in kws):
                        ep = knows.get(it[1].speaker)
                        if ep is None or (tap.number is not None and ep > tap.number):
                            R.add("E15", f"{b.id} dòng {it[1].line_no}", f"{it[1].speaker} nói điều thuộc bí mật {sid} khi chưa biết (biết từ tập {ep})")
        prom = state.get("promises", {})
        for ln, line in tap.sections.get("MAM", []):
            kv = dict(x.strip().split(":", 1) for x in line.lstrip("- ").split("|") if ":" in x)
            kv = {k.strip(): v.strip() for k, v in kv.items()}
            pid, loai = kv.get("id"), kv.get("loai")
            if loai == "thu" and pid:
                pl = prom.get(pid, {})
                g = pl.get("gieo")
                if g is None:
                    R.add("E16", f"MAM dòng {ln}", f"{pid} thu hoạch nhưng chưa có lần gieo trong trạng thái")
                elif tap.number is not None and tap.number - int(g) < 2:
                    R.add("E16", f"MAM dòng {ln}", f"{pid} gieo ở tập {g}, thu ở tập {tap.number}: cách {tap.number - int(g)} tập (tối thiểu 2)")
                elif pl.get("xac_nhan_trong_video") == "KHONG" and pl.get("nguon") == "DA_DUNG":
                    R.add("E16", f"MAM dòng {ln}", f"{pid} đã dựng nhưng không có trong video")
    return R, lang, level


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--prev")
    ap.add_argument("--state")
    ap.add_argument("--level", choices=K.SENS_LEVELS)
    ap.add_argument("--paywall", action="store_true", help="tập chạm ngưỡng paywall")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    tap = K.parse_tap(K.read_text(args.file))
    prev = K.parse_tap(K.read_text(args.prev)) if args.prev else None
    state = K.load_state(args.state) if args.state else None
    R, lang, level = check(tap, args, prev, state)
    est = K.estimate(tap)
    if args.json:
        print(json.dumps({"episode": tap.number, "lang": lang, "level": level, "estimate": est, "items": R.items}, ensure_ascii=False, indent=1))
    else:
        for x in R.items:
            print(f"{x['code']} [{x['where']}] {x['msg']}")
        print(f"--- Tập {tap.number}: {len(tap.beats)} beat; {est['action_units']} đơn vị hành động + {est['dialogue_units']} thoại = {est['total_units']} đơn vị "
              f"; mức {level}, thoại {lang}; không ước lượng giây")
        print(f"--- {len(R.errors)} lỗi E, {len(R.items) - len(R.errors)} cảnh báo W")
    sys.exit(1 if R.errors else 0)


if __name__ == "__main__":
    main()
