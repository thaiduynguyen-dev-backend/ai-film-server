# -*- coding: utf-8 -*-
"""Nhập kịch bản một tập (định dạng KB-TAP v1 của skill kich-ban-seedance-ver-9) vào quy trình dựng.
  python nhap_kich_ban.py --xlsx FILE.xlsx --tap N [--write] [--json]     đọc tab 'Kịch bản T{N}'
  python nhap_kich_ban.py --script TAP.md [--xlsx FILE.xlsx] [--write]    đọc tệp .md
In báo cáo gồm: (1) tài sản mới hoặc chưa có ảnh so với file xlsx, (2) kiểu kết clip cuối tập (A hoặc B) theo ĐIỂM NỐI,
(3) đề xuất gộp beat thành clip, (4) thoại theo beat (cột Thoại (EN)), (5) START STATE gốc cho clip đầu và Sổ chuẩn liên quan,
(6) CẦN XÁC NHẬN. --write ghi báo cáo vào tab 'Nhập kịch bản T{N}'. Không viết prompt: việc đó làm theo SKILL.md bước 5.
Ver 7: mục 0 (hiện diện, giả định, khung cuối thật) và 3b (kế hoạch trạm từ bảng trạm). Mục 0 trước đây (hiện diện, giả định, nguồn xuất hiện) và 3b (kế hoạch góc máy). Thời lượng clip ước lượng là [SUY LUẬN], chỉ để gợi ý gộp beat; chốt bằng nhịp kịch bản và kiem_nhip.py.
"""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kb_tap_reader as K
import kiem_khung as KF
import kiem_goc_may as GM

TAB_FIX, TAB_IMG, TAB_CAN = "Thông tin cố định", "Ảnh tham chiếu", "Sổ chuẩn"


def script_from_xlsx(path, n):
    from openpyxl import load_workbook
    wb = load_workbook(path)
    name = f"Kịch bản T{n}"
    if name not in wb.sheetnames:
        sys.exit(f"File không có tab '{name}'. Nhờ skill kich-ban-seedance-ver-9 nhúng tập (state_tool.py add-script).")
    ws = wb[name]
    return "\n".join(str(ws.cell(row=r, column=1).value) for r in range(3, ws.max_row + 1) if ws.cell(row=r, column=1).value), wb


def known_assets(wb):
    imgs, fix = set(), {}
    if TAB_IMG in wb.sheetnames:
        ws = wb[TAB_IMG]
        for r in range(1, ws.max_row + 1):
            if isinstance(ws.cell(row=r, column=1).value, int) and ws.cell(row=r, column=3).value:
                imgs.add(str(ws.cell(row=r, column=3).value).strip())
    if TAB_FIX in wb.sheetnames:
        ws = wb[TAB_FIX]
        for r in range(5, ws.max_row + 1):
            g, m, v = ws.cell(row=r, column=1).value, ws.cell(row=r, column=2).value, ws.cell(row=r, column=3).value
            if g and m is not None:
                fix.setdefault(str(g), {})[str(m)] = str(v or "")
    return imgs, fix


def names_in(text):
    out = []
    for part in re.split(r"[;,]", text or ""):
        w = re.sub(r"\(.*?\)", "", part).strip()
        if re.fullmatch(r"[A-Z][A-Za-z0-9]*", w):
            out.append(w)
    return out


def end_kind(meta):
    mo = (meta.get("kieu_mo_tap_sau") or "").upper()
    ref = (meta.get("tham_chieu_khung_cuoi") or "").upper()
    if mo == "HET":
        return "A", "tập cuối, không có tập sau"
    if not ref:
        ref = "CO" if mo == "LIEN_MACH" else "KHONG"
    if mo == "LIEN_MACH" or ref == "CO":
        return "B", f"kiểu mở {mo or 'chưa ghi (mặc định B)'}, tập sau cần khung cuối làm ảnh định vị"
    return "A", "CUT và tập sau không cần tham chiếu khung cuối"


def est_beat(b):
    dlg = [x[1] for x in b.items if x[0] == "dialogue" and x[1].quote]
    words = sum(K.count(d.quote) for d in dlg)
    act = sum(K.count(x[1]) for x in b.items if x[0] == "action")
    shots = 1 + len(dlg)
    sec = round(2.0 + 0.33 * words + 0.04 * act, 1)  # [SUY LUẬN]
    return sec, shots, words, act, len(dlg)


def group_beats(tap):
    clips, cur, sec, shots, scene = [], [], 0.0, 0, None
    for b in tap.beats:
        s, sh, *_ = est_beat(b)
        if cur and (sec + s > 13.0 or shots + sh > 5 or (scene and b.scene != scene)):
            clips.append((cur, round(sec, 1), shots))
            cur, sec, shots = [], 0.0, 0
        cur.append(b)
        sec += s
        shots += sh
        scene = b.scene
    if cur:
        clips.append((cur, round(sec, 1), shots))
    return clips


def report(tap, wb, args):
    L, ask = [], []
    n = tap.number
    L += [f"# Nhập kịch bản tập {n}: {tap.title}", ""]
    meta = tap.meta
    # 0 hiện diện, giả định, nguồn xuất hiện
    L += ["## 0. Kiểm hiện diện, giả định, khung cuối thật"]
    errs0 = []
    gd = (meta.get("gia_dinh") or "").strip().lower()
    if gd not in ("khong", "không", "none", "-", ""):
        errs0.append(f"ERROR: kịch bản khai giả định chưa xác nhận: {meta.get('gia_dinh')}. Hỏi người dùng trước khi dựng.")
    if not gd:
        errs0.append("ERROR: META thiếu gia_dinh (kịch bản phải khai điều chưa xác nhận hoặc 'khong').")
    cp = K.canon_presence(args.xlsx) if getattr(args, "xlsx", None) else {}
    entries = {n for b in tap.beats for n, _ in b.vao}
    prevframe = {}
    if wb and TAB_CAN in wb.sheetnames:
        ws_ = wb[TAB_CAN]
        for r in range(4, ws_.max_row + 1):
            if str(ws_.cell(row=r, column=1).value) == str(n - 1) and str(ws_.cell(row=r, column=2).value).lower().startswith("khung cuối"):
                t_ = str(ws_.cell(row=r, column=3).value)
                mi = re.search(r"Trong khung:\s*([^.;\n]*)", t_)
                mo = re.search(r"Ngoài khung:\s*([^.;\n]*)", t_)
                prevframe["in"] = set(re.findall(r"[A-Z][A-Za-z0-9]+", mi.group(1))) if mi else set()
                prevframe["out"] = set(re.findall(r"[A-Z][A-Za-z0-9]+", mo.group(1))) if mo else set()
    for c, v in tap.init.items():
        if c == "chung":
            continue
        hd_ = (v.get("hien_dien", "TRONG").split(";")[0].strip().upper())
        if hd_ == "NGOAI":
            if c not in entries:
                errs0.append(f"ERROR: {c} bắt đầu ngoài phòng nhưng kịch bản không có beat 'vao:'.")
            continue
        if c in cp and cp[c][0] == "NGOAI" and c not in entries:
            errs0.append(f"ERROR: Sổ chuẩn ghi {c} ngoài phòng ({cp[c][1][:80]}) nhưng khởi tạo ở trong phòng và không có cảnh vào.")
        if prevframe and c in prevframe.get("out", set()) and c not in entries:
            errs0.append(f"ERROR: khung cuối thật tập {n-1} ghi {c} ngoài khung nhưng khởi tạo tập này có {c} mà không có cảnh vào.")
        if prevframe and c not in prevframe.get("in", set()) and prevframe.get("in") and c not in entries and c not in prevframe.get("out", set()):
            errs0.append(f"WARN: khung cuối thật tập {n-1} không liệt kê {c} trong khung; kiểm lại nguồn xuất hiện của {c}.")
    frames = {}
    if wb and "Khung cuối thật" in wb.sheetnames:
        for cl_, rows_f in K.canon_frame(args.xlsx).items():
            for nm_, r_ in rows_f.items():
                frames.setdefault(cl_, {})[nm_] = [r_["khung"], r_["tay_trai"], r_["tay_phai"], r_["xy"], r_["tu_the"], r_.get("ben_khung", ""), r_.get("huong_mat", ""), r_.get("nen", "")]
    pc = sorted([c for c in frames if re.match(rf"^T{n-1}C\d+$", c)])
    if pc:
        last = frames[pc[-1]]
        for c, v in tap.init.items():
            if c == "chung" or c in entries:
                continue
            row = last.get(c)
            if row is None:
                errs0.append(f"WARN: Khung cuối thật {pc[-1]} không có dòng cho {c} (kiểm nguồn xuất hiện của {c}).")
                continue
            if str(row[0]).upper().startswith("NGO") and v.get("hien_dien", "TRONG").upper().startswith("TRONG"):
                errs0.append(f"ERROR: Khung cuối thật {pc[-1]} ghi {c} NGOÀI khung nhưng khởi tạo tập này để {c} trong phòng mà không có cảnh vào.")
                continue
            for k_, idx_, lab_ in (("tay_trai", 1, "tay trái"), ("tay_phai", 2, "tay phải")):
                real = str(row[idx_] or "").strip()
                if real and real.upper() != "CHƯA RÕ" and K.machine_item(real) != K.machine_item(v.get(k_, "-")):
                    errs0.append(f"ERROR: {c} {lab_}: khung cuối thật {pc[-1]} là '{real}' nhưng khối khởi tạo ghi '{v.get(k_)}' (video là chuẩn; sửa khối khởi tạo).")
            rxy, ixy = K.parse_xy(str(row[3] or "")), K.parse_xy(v.get("xy", ""))
            if rxy and ixy and K.dist(rxy, ixy) > 0.35:
                errs0.append(f"ERROR: {c} vị trí: khung cuối thật {pc[-1]} ở {rxy} nhưng khối khởi tạo ở {ixy}.")
    for t_n, t_m, t_nd in K.canon_open_items(args.xlsx) if getattr(args, "xlsx", None) else []:
        errs0.append(f"CHƯA XÁC NHẬN (tập {t_n}): {t_m}: {t_nd[:100]}")
    L += [f"- {x}" for x in errs0] or ["- Không có vấn đề."]
    ask += [x for x in errs0 if x.startswith("ERROR") or x.startswith("CHƯA")]
    L += [""]
    # 1 tài sản
    imgs, fix = known_assets(wb) if wb else (set(), {})
    chars = [c for c in tap.init if c != "chung"]
    props = []
    for s in tap.scenes:
        props += names_in(s.get("do_vat", ""))
    locs = [s.get("dia_diem") for s in tap.scenes if s.get("dia_diem")]
    costumes = {c: (v.get("trang_phuc") or "").split(" ")[0] for c, v in tap.init.items() if c != "chung"}
    new_decl = [x.strip().lower() for x in re.split(r"[;,]", meta.get("tai_san_moi", "")) if x.strip() and x.strip().lower() not in ("khong", "không")]
    L += ["## 1. Tài sản (so với file)"]
    L += ["| Loại | Tên | Trạng thái |", "|---|---|---|"]
    def status(name, kind):
        if name in imgs:
            return "có ảnh"
        key = f"{kind} {name}"
        if any(g.startswith(key) for g in fix):
            return "có trong Thông tin cố định (kiểm có ảnh chưa)"
        if name.lower() in new_decl:
            return "MỚI, khai trong tai_san_moi (kịch bản ghi cách xử lý; chưa làm ảnh nếu dưới ngưỡng)"
        return "CHƯA CÓ trong file"
    for c in chars:
        st = status(c, "Nhân vật")
        L.append(f"| nhân vật | {c} | {st} |")
        if st.startswith("CHƯA CÓ"):
            ask.append(f"Nhân vật {c} chưa có trong file và không khai trong tai_san_moi: cần ảnh đầy đủ nếu có thoại hoặc xuất hiện từ 2 lần.")
    for p_ in sorted(set(props)):
        st = status(p_, "Đạo cụ")
        L.append(f"| đạo cụ | {p_} | {st} |")
        if st.startswith("CHƯA CÓ"):
            ask.append(f"Đạo cụ {p_} chưa có trong file và không khai trong tai_san_moi.")
    for l_ in sorted(set(locs)):
        st = status(l_, "Địa điểm")
        L.append(f"| địa điểm | {l_} | {st} |")
        if st.startswith("CHƯA CÓ"):
            ask.append(f"Địa điểm {l_} chưa có trong file: địa điểm mới làm trọn bộ ảnh ngay lần đầu.")
    for c, cos in costumes.items():
        key = f"Nhân vật {c}"
        text = " ".join(v for g, d in fix.items() if g.startswith(key) for v in d.values())
        ok = cos and cos in text
        L.append(f"| trang phục | {c}: {cos} | {'có trong Thông tin cố định' if ok else 'KHÔNG thấy trong Thông tin cố định'} |")
        if cos and not ok and fix:
            ask.append(f"Trang phục {cos} của {c} không thấy trong Thông tin cố định.")
    L += [""]
    # 2 kết clip
    kind, why = end_kind(meta)
    L += ["## 2. Kết clip cuối tập (theo ĐIỂM NỐI)", f"- kiểu **{kind}** ({why}); `kieu_ket`: {meta.get('kieu_ket')}; câu treo: {meta.get('cau_treo')}",
          f"- ĐIỂM NỐI (khung cuối phải cho thấy): {meta.get('diem_noi')}",
          f"- CAO TRÀO ĐẦU TẬP SAU (ba giây đầu tập sau): {meta.get('cao_trao_dau_tap_sau')}",
          "- kiểu A: kết cận mặt, cắt cứng. Kiểu B: một cận mặt rồi một góc rộng thấy đủ người, vị trí, đạo cụ (xem references/ket-tap.md).", ""]
    if not meta.get("diem_noi"):
        ask.append("Thiếu ĐIỂM NỐI: hỏi skill kịch bản hoặc người dùng.")
    # 3 gộp beat
    clips = group_beats(tap)
    L += ["## 3. Đề xuất gộp beat thành clip ([SUY LUẬN]: thời lượng và số shot chỉ để gợi ý)"]
    L += ["| Clip | Beat | Cảnh | Ước lượng giây | Ước lượng shot | Ghi chú |", "|---|---|---|---|---|---|"]
    for i, (bs, sec, sh) in enumerate(clips, 1):
        note = []
        for b in bs:
            moved = [w for w in b.tay]
            if len(b.tay) >= 3:
                note.append(f"{b.id}: {len(b.tay)} nhân vật đổi tay (rủi ro: tách)")
        if sec > 15:
            note.append("quá 15 giây: tách")
        if sh > 5:
            note.append("quá 5 shot: tách")
        L.append(f"| T{n}C{i:02d} | {', '.join(b.id for b in bs)} | {bs[0].scene} | {sec} | {sh} | {'; '.join(note) or '-'} |")
    L += ["Nguyên tắc cắt: chỉ cắt ở ranh giới beat mà trạng thái (vị trí, tay, đạo cụ) đã đầy đủ; không cắt giữa một chuỗi nhân quả; shot cuối mỗi clip là góc rộng thấy đủ mọi thứ clip sau cần.", ""]
    # 3b kế hoạch góc máy: trạm lấy từ bảng 'Trạm máy' trong Thông tin cố định, lọc theo hình học, xoay vòng
    L += ["## 3b. Kế hoạch góc máy: xoay trạm, lọc theo hình học, góc theo quyền lực mặc định"]
    try:
        import tram_may as TM
        stations = TM.load_stations(args.xlsx) if getattr(args, "xlsx", None) else {}
        loc_ = sorted(set(locs))[0] if locs else None
        st_loc = {k: v for k, v in stations.items() if v.get("dia_diem") == loc_} or stations
        if not st_loc:
            L += [f"Chưa có bảng trạm máy cho {loc_}: chạy `xlsx_tools.py set-stations FILE --location {loc_} --json tram.json` (tọa độ máy, điểm nhìn, mô tả ảnh). Không lập được kế hoạch.", ""]
        else:
            closing = []
            if wb:
                for ep_, cid_, pr_, *_r in GM.clip_rows(wb):
                    if ep_ >= n:
                        continue
                    shs, _ = KF.parse_shots(pr_)
                    if shs and shs[-1]["cls"] == "rong" and shs[-1]["station"]:
                        closing.append(shs[-1]["station"])
            inside = {c for c, v in tap.init.items() if c != "chung" and v.get("hien_dien", "TRONG").split(";")[0].strip().upper() != "NGOAI"}
            pos = {c: K.parse_xy(v.get("xy", "")) for c, v in tap.init.items() if c != "chung"}
            snap = {}
            for b_ in tap.beats:
                for nm_, _n in b_.vao:
                    inside.add(nm_)
                for nm_, _n in b_.ra:
                    inside.discard(nm_)
                for nm_, xy_ in b_.vitri.items():
                    pos[nm_] = xy_
                snap[b_.id] = ({c: pos[c] for c in inside if pos.get(c)}, dict(pos))
            tail_st = closing[-1] if closing else None
            avoid, recent, rows_ = ({tail_st} if tail_st else set()) | set(closing[-2:]), [], []
            for i_, (bs, sec_, sh_) in enumerate(clips, 1):
                pts = snap[bs[-1].id][0]
                ok, bad_ = [], []
                for name_, rec_ in st_loc.items():
                    if name_ in avoid or name_ in recent[-2:]:
                        bad_.append(f"{name_}: lặp trạm gần đây")
                        continue
                    if rec_.get("cao") == "thấp":
                        bad_.append(f"{name_}: máy thấp, dành cho shot giữa clip")
                        continue
                    infos = {p_: TM.screen_info(rec_, xy_) for p_, xy_ in pts.items()}
                    if any(not v_["inside"] for v_ in infos.values()):
                        bad_.append(f"{name_}: có người ngoài khung")
                        continue
                    al = TM.aligned_pairs(rec_, pts)
                    ok.append((len(al), name_, infos, al))
                ok.sort(key=lambda t: t[0])
                pick = ok[0][1:] if ok else None
                pw = ""
                for b_ in bs:
                    sc = next((s2 for s2 in tap.scenes if s2["id"] == b_.scene), {})
                    mm = re.search(r"quyen_luc=(\w+)", sc.get("gia_tri", ""))
                    if mm:
                        pw = {"TANG": "người lên thế: máy thấp (low angle)", "GIAM": "người bị dồn: máy cao (high angle)"}.get(mm.group(1), "ngang tầm mắt hoặc qua vai")
                if pick:
                    recent.append(pick[0])
                    sides = ", ".join(f"{p_} screen-{v_['screen']}" for p_, v_ in sorted(pick[1].items(), key=lambda kv: -kv[1]['off']))
                    note_ = ("; ".join(bad_[:3]) or "-") + (f" | LƯU Ý: {pick[2][0][0]} và {pick[2][0][1]} thẳng hàng với máy ở trạm này (che nhau); đổi tư thế hoặc chọn trạm khác" if pick[2] else "")
                    rows_.append((f"T{n}C{i_:02d}", pick[0], sides, pw or "ngang tầm mắt", note_))
                else:
                    rows_.append((f"T{n}C{i_:02d}", "KHÔNG CÓ TRẠM HỢP LỆ", "-", pw or "ngang tầm mắt", "; ".join(bad_[:4])))
            L += ["| Clip | Đuôi tham chiếu (1 s, cùng trạm ảnh đầu) | Trạm gợi ý cho shot kể chuyện (khác đuôi, tránh 3 clip gần) | Bên khung (từ tọa độ cuối clip) | Góc theo quyền lực (mặc định) | Trạm bị loại |", "|---|---|---|---|---|---|"]
            L += ["| " + " | ".join([r_[0], str(tail_st or "(tùy trạm)")] + list(r_[1:])) + " |" for r_ in rows_]
            L += [f"Trạm cuối clip đã dùng gần nhất (đuôi): {closing[-3:] or 'chưa có'}. Đuôi tham chiếu 1 giây tại trạm của ảnh đầu, bị cắt ở hậu kỳ, miễn xoay. Shot 1 của clip kế phải khác đuôi cả trạm lẫn cỡ cảnh; bộ ba (người, cỡ, trạm) không lặp trong 3 clip liền (kiem_goc_may.py). Hướng máy chỉ dùng để tính, không ghi vào prompt.", ""]
    except Exception as ex_:
        L += [f"(Không lập được kế hoạch góc máy: {ex_})", ""]
    # 4 thoại
    L += ["## 4. Thoại theo beat (cột Thoại)"]
    for b in tap.beats:
        for x in b.items:
            if x[0] == "dialogue" and x[1].quote:
                d = x[1]
                L.append(f"- {b.id}: {{{d.quote}}} {d.speaker} [{d.code}] ({K.count(d.quote)})")
    L += [""]
    # 5 start state
    L += [f"## 5. START STATE gốc cho clip đầu tập {n}"]
    nxt = False
    if wb and TAB_CAN in wb.sheetnames:
        ws = wb[TAB_CAN]
        rows = [(ws.cell(row=r, column=1).value, ws.cell(row=r, column=2).value, ws.cell(row=r, column=3).value)
                for r in range(4, ws.max_row + 1) if ws.cell(row=r, column=1).value is not None]
        prev = [r for r in rows if str(r[0]) == str(n - 1) and str(r[1]).lower().startswith("khung cuối")]
        if prev:
            nxt = True
            L += [f"Tập {n-1} đã dựng: START STATE clip đầu lấy từ **khung cuối thật** (Sổ chuẩn), không từ kịch bản:"]
            L += [f"- {r[1]}: {r[2]}" for r in prev]
            L += ["Kiểm khối khởi tạo của kịch bản có khớp khung cuối thật không; lệch thì báo kịch bản sửa (video là chuẩn).", ""]
    if not nxt:
        L += ["Dùng khối khởi tạo của kịch bản (tập trước chưa dựng hoặc không có khung cuối thật trong Sổ chuẩn):", "```"]
        for c, v in tap.init.items():
            L.append(f"{c}:")
            L += [f"  {k}: {val}" for k, val in v.items()]
        L += ["```", ""]
    # 6 kiểm duyệt và xác nhận
    allowed = [x.strip() for x in re.split(r"[;,]", meta.get("cho_phep_cham", "")) if x.strip()]
    hits = []
    if allowed:
        for b in tap.beats:
            t = K.action_text(b).lower()
            for a_ in allowed:
                if a_.lower() in t:
                    hits.append((b.id, a_))
    if hits:
        L += ["## 6. Chạm người đã được phép (mức VUA): clip nguy cơ kiểm duyệt, chuẩn bị bản nhẹ"]
        L += [f"- {b}: '{a_}'" for b, a_ in hits]
        ask.append("Có cách chạm người trong kịch bản (mức VUA): đánh giá mức rủi ro clip theo references/kiem-duyet.md, viết sẵn bản nhẹ không chạm làm mặc định nếu rủi ro Cao.")
        L += [""]
    if meta.get("chu_ngoai_le"):
        L += [f"Chữ ngoại lệ được phép: {meta.get('chu_ngoai_le')} (vẫn không yêu cầu video đọc rõ chữ nhỏ)", ""]
    L += ["## CẦN XÁC NHẬN"] + ([f"{i}. {x}" for i, x in enumerate(ask, 1)] or ["Không có."])
    return "\n".join(L), clips, ask, kind


def write_tab(wb, path, n, text):
    from openpyxl.styles import Alignment, Font
    name = f"Nhập kịch bản T{n}"
    if name in wb.sheetnames:
        del wb[name]
    ws = wb.create_sheet(name)
    ws["A1"] = f"NHẬP KỊCH BẢN TẬP {n} (báo cáo của nhap_kich_ban.py; không sửa tay)"
    ws["A1"].font = Font(name="Arial", size=12, bold=True)
    chunks, cur = [], ""
    for ln in text.splitlines():
        if len(cur) + len(ln) + 1 > 28000:
            chunks.append(cur)
            cur = ""
        cur += ln + "\n"
    chunks.append(cur)
    for i, ch in enumerate(chunks, 1):
        c = ws.cell(row=2 + i, column=1, value=ch.rstrip("\n"))
        c.font, c.alignment = Font(name="Arial", size=10), Alignment(wrap_text=True, vertical="top")
    ws.column_dimensions["A"].width = 150
    wb.save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--xlsx")
    ap.add_argument("--tap", type=int)
    ap.add_argument("--script")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    wb = None
    if a.script:
        text = K.read_text(a.script)
        if a.xlsx:
            from openpyxl import load_workbook
            wb = load_workbook(a.xlsx)
    elif a.xlsx and a.tap:
        text, wb = script_from_xlsx(a.xlsx, a.tap)
    else:
        sys.exit(__doc__)
    tap = K.parse_tap(text)
    if tap.number is None or not tap.beats:
        sys.exit("Không đọc được tập (thiếu tiêu đề '=== TẬP N ===' hoặc beat).")
    rep, clips, ask, kind = report(tap, wb, a)
    if a.json:
        print(json.dumps({"tap": tap.number, "kieu_ket_clip_cuoi": kind, "so_clip_de_xuat": len(clips),
                          "clips": [{"clip": f"T{tap.number}C{i:02d}", "beats": [b.id for b in bs], "giay": sec, "shot": sh} for i, (bs, sec, sh) in enumerate(clips, 1)],
                          "can_xac_nhan": ask}, ensure_ascii=False, indent=1))
    else:
        print(rep)
    if a.write:
        if not (a.xlsx and wb):
            sys.exit("--write cần --xlsx")
        write_tab(wb, a.xlsx, tap.number, rep)
        print(f"\nĐã ghi tab 'Nhập kịch bản T{tap.number}' vào {a.xlsx}", file=sys.stderr)


if __name__ == "__main__":
    main()
