#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bộ kiểm chi tiết ver 34 trên spec một tập/clip. Chỉ ERROR hoặc ĐẠT.
G03 ô bắt buộc trống · G04 ô quá ngắn · G05 giá trị ngoài danh sách · G06 shot/thoại không khớp giữa bảng
K10 thoại không có trong kịch bản · K11 dòng thoại kịch bản thiếu trong DIENXUAT · K12 quá 15 từ · K13 một người nói mỗi shot
B01 trang phục lệch bible · B02 hai đạo cụ cùng loại không phân biệt · B03 đồ tháo được nằm trong ảnh nhân vật
N01 nối tập lệch trạng thái cuối tập trước · N02 NOITAP lệch ma trận đầu tập · N03 thiếu thực thể trong NOITAP
S01 bí mật lộ sớm/muộn so với BIMAT_SERIES · S02 bi_lo không có BIMAT · S03 người biết không có mặt
A01 nhạc trong âm thanh · A02 clip dưới 2 tiếng động · A03 shot không có dòng AMTHANH
H07 cỡ cảnh không khớp khoảng cách/ống kính · H08 góc máy không khớp độ nghiêng · H09 số người trong khung sai
H10 hai người đứng ở cận cảnh dọc · H11 ba shot liền cùng cỡ cảnh · H12 chức năng sai · H13 qua vai thiếu người gần máy
M01 chuyển động ngoài thời gian shot · M02 tốc độ phi lý · M03 điểm đầu/cuối lệch ma trận · M04 đường đi xuyên vật · M05 đổi vị trí không có DIPCHUYEN
E01 đường cảm xúc không phủ clip · E02 hai đoạn liền không đổi · E03 clip không có biến chuyển · E04 cường độ sai
D07 thiếu vi_dong/hành động giữa thoại · D08 bien_doi_theo_giay thiếu mốc giây · D09 nhin không có trong spec
Dùng: python kiem_goi_v34.py SPEC.md [--clip T4C04] [--kich-ban file.txt] [--tap-truoc spec_truoc.md] [--tap N]
"""
import argparse, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec_lib as L

CO_CANH = ["wide", "medium_wide", "medium", "mcu", "cu", "ecu", "insert"]
GOC_MAY = ["ngang_mat", "thap", "cao", "top_down", "qua_vai", "profile", "pov"]
CHUC_NANG = ["thiet_lap", "doi_dau", "lo_yeu", "vat_chung", "hoang_loan", "dao_chieu", "ket_treo", "phan_ung", "chuyen_canh"]
KIEU_DC = ["di", "chay", "lui", "dung_day", "ngoi_xuong", "xoay", "buoc_nua", "cui", "voi_tay"]
MINLEN = {
    "SHOT": {"ly_do_chon": 15, "y_do": 8},
    "DIENXUAT": {"cam_xuc": 6, "mat": 8, "than": 6, "tay": 6, "giong": 4, "vi_dong": 8, "hanh_dong_giua_thoai": 4, "bien_doi_theo_giay": 12, "phan_ung_nguoi_nghe": 4},
    "KICHTINH": {"muc_tieu": 8, "tro_ngai": 8, "buoc_ngoat": 8, "bi_lo": 8, "canh_cuoi": 8, "am_thanh_moc": 6},
    "AMTHANH": {"am_thanh_en": 6},
    "TRANGPHUC": {"mo_ta_en": 12},
}
NEED = {
    "SHOT": ["co_canh_loai", "goc_may", "so_nguoi_trong_khung", "chuc_nang_kich_tinh", "ly_do_chon"],
    "DIENXUAT": ["vi_dong", "hanh_dong_giua_thoai", "bien_doi_theo_giay"],
}
MUSIC = re.compile(r"\b(music|score|soundtrack|melody|song|orchestra)\b", re.I)


def norm(t):
    return re.sub(r"[^a-z0-9 ]", "", str(t or "").lower().replace("’", "'").replace("'", "")).strip()


def ep_of(clip):
    m = re.match(r"T(\d+)C", str(clip))
    return int(m.group(1)) if m else None


def sel(rows, clip):
    return [r for r in rows if not clip or str(r.get("clip")) == clip]


def shot_times(spec):
    t, out = {}, {}
    for s in sorted(spec["SHOT"], key=L.key):
        c = str(s["clip"])
        if s.get("nen") == 1:
            continue
        a = t.get(c, 0.0)
        out[L.key(s)] = (a, a + float(s["giay"]))
        t[c] = a + float(s["giay"])
    return out, t


def seg_hits_box(p, q, b):
    x1, y1, x2, y2 = min(b[0], b[2]), min(b[1], b[3]), max(b[0], b[2]), max(b[1], b[3])
    for i in range(1, 20):
        u = i / 20
        x, y = p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u
        if x1 + 0.05 < x < x2 - 0.05 and y1 + 0.05 < y < y2 - 0.05:
            return True
    return False


def run(spec, clip=None, kich_ban=None, truoc=None, tap=None):
    E = []
    shots = [s for s in sorted(spec["SHOT"], key=L.key) if s.get("nen") != 1 and (not clip or str(s["clip"]) == clip)]
    clips = sorted({str(s["clip"]) for s in shots})
    times, totals = shot_times(spec)
    ppl = L.people_ids(spec)
    props = {str(r["id"]): r for r in spec.get("NHANVAT_DAOCU", []) if r.get("loai") == "dao_cu"}
    _, states, _ = L.build_states(spec)
    pts = L.build_points(spec)
    # G03 G04 G05
    for tb, cols in NEED.items():
        for r in sel(spec.get(tb, []), clip):
            if tb == "SHOT" and r.get("nen") == 1:
                continue
            for c in cols:
                if r.get(c) in (None, ""):
                    E.append("G03 %s %s shot %s: thiếu cột %s" % (tb, r.get("clip"), r.get("shot"), c))
    for tb, d in MINLEN.items():
        for r in sel(spec.get(tb, []), clip):
            if tb == "SHOT" and r.get("nen") == 1:
                continue
            for c, n in d.items():
                if c in r and (r.get(c) is None or len(str(r[c]).strip()) < n):
                    E.append("G04 %s %s shot %s: %s quá ngắn (cần ≥ %d ký tự)" % (tb, r.get("clip"), r.get("shot"), c, n))
    for s in shots:
        for col, allowed in (("co_canh_loai", CO_CANH), ("goc_may", GOC_MAY), ("chuc_nang_kich_tinh", CHUC_NANG)):
            if s.get(col) not in (None, "") and str(s[col]) not in allowed:
                E.append("G05 %s shot %s: %s='%s' ngoài danh sách %s" % (s["clip"], s["shot"], col, s[col], "/".join(allowed)))
    shot_keys = {L.key(s) for s in shots}
    dx = sel(spec.get("DIENXUAT", []), clip)
    for r in dx:
        if (str(r["clip"]), int(r["shot"])) not in shot_keys:
            E.append("G06 DIENXUAT %s shot %s không có trong SHOT" % (r["clip"], r["shot"]))
    for s in shots:
        spk = str(s.get("nguoi_noi") or "").strip()
        rows = [r for r in dx if (str(r["clip"]), int(r["shot"])) == L.key(s)]
        if spk and not rows:
            E.append("G06 %s shot %s: có nguoi_noi nhưng không có DIENXUAT" % (s["clip"], s["shot"]))
        if rows and {str(r["nhan_vat"]) for r in rows} != ({spk} if spk else {str(rows[0]["nhan_vat"])}):
            E.append("K13 %s shot %s: nhiều người nói hoặc lệch nguoi_noi '%s'" % (s["clip"], s["shot"], spk))
    # K10-K12
    for r in dx:
        w = len(re.findall(r"[A-Za-z0-9']+", str(r.get("thoai") or "")))
        if w > 15:
            E.append("K12 %s shot %s: thoại %d từ (tối đa 15)" % (r["clip"], r["shot"], w))
    if kich_ban:
        txt = norm(open(kich_ban, encoding="utf-8").read())
        for r in dx:
            if norm(r.get("thoai")) and norm(r["thoai"]) not in txt:
                E.append("K10 %s shot %s: thoại '%s' không có nguyên văn trong kịch bản" % (r["clip"], r["shot"], r["thoai"]))
        raw = open(kich_ban, encoding="utf-8").read()
        lines = re.findall(r'"([^"\n]{3,120})"', raw) + re.findall(r"^\s*[A-Z][A-Za-z]+\s*:\s*(.{3,120})$", raw, re.M) + re.findall(r"\|\s*Thoại\s*\|[^|]*\|(?:[^|]*\|)?\s*([^|\n]{3,120})", raw)
        have = " ".join(norm(r.get("thoai")) for r in spec.get("DIENXUAT", []))
        for l in lines:
            if norm(l) and norm(l) not in have and (not clip or True):
                E.append("K11 dòng kịch bản '%s' thiếu trong DIENXUAT" % l[:60])
    # B
    ten = {(str(r["nhan_vat"]), str(r["bo"])): r for r in spec.get("NV_BIBLE", []) if r.get("bo")}
    tp = sel(spec.get("TRANGPHUC", []), clip)
    for r in tp:
        e = ep_of(r["clip"])
        b = ten.get((str(r["nhan_vat"]), str(r["bo_trang_phuc"])))
        if not b:
            E.append("B01 %s %s: bộ '%s' không có trong NV_BIBLE" % (r["clip"], r["nhan_vat"], r["bo_trang_phuc"]))
        elif e is not None and not (int(b["tap_tu"]) <= e <= int(b["tap_den"])):
            E.append("B01 %s %s: bộ '%s' chỉ dùng tập %s-%s" % (r["clip"], r["nhan_vat"], r["bo_trang_phuc"], b["tap_tu"], b["tap_den"]))
    for c in clips:
        present = {e for (k, st) in states.items() if k[0] == c for e in st if e in ppl}
        have = {str(r["nhan_vat"]) for r in tp if str(r["clip"]) == c}
        for p in sorted(present - have):
            if spec.get("TRANGPHUC") is not None:
                E.append("B01 %s: %s có mặt nhưng thiếu dòng TRANGPHUC" % (c, p))
    heads = {}
    for pid, r in props.items():
        kw = [k.strip() for k in str(r.get("tu_khoa") or "").split("|") if k.strip()]
        for k in kw:
            heads.setdefault(k.split()[-1].lower(), set()).add(pid)
    for h, ids in heads.items():
        ids = sorted(ids)
        if len(ids) > 1 and any(not props[i].get("phan_biet_en") for i in ids):
            E.append("B02 đạo cụ %s cùng loại '%s' mà thiếu phan_biet_en" % (", ".join(ids), h))
    for p in spec.get("NHANVAT_DAOCU", []):
        if p.get("loai") == "nhan_vat":
            for pid, r in props.items():
                for k in str(r.get("tu_khoa") or "").split("|"):
                    k = k.strip().lower()
                    if k and re.search(r"\b%s\b" % re.escape(k), str(p.get("net_ve_en") or "").lower()):
                        E.append("B03 %s: net_ve_en có '%s' trùng đạo cụ %s (đồ tháo được không nằm trong ảnh nhân vật)" % (p["id"], k, pid))
    # N
    nt = spec.get("NOITAP", [])
    first = {}
    for r in sorted(spec.get("MATRAN", []), key=lambda r: (str(r["clip"]), int(r["shot"]))):
        first.setdefault(str(r["thuc_the"]), r)
    for r in nt:
        e = str(r["thuc_the"])
        if str(r.get("cung_dia_diem")) == "co" and e in first and r.get("vi_tri_x") is not None:
            f = first[e]
            if f.get("x") is not None and math.hypot(float(f["x"]) - float(r["vi_tri_x"]), float(f["y"]) - float(r["vi_tri_y"])) > 0.5:
                E.append("N02 NOITAP %s: vị trí (%s,%s) lệch ma trận đầu tập (%s,%s) quá 0.5 m" % (e, r["vi_tri_x"], r["vi_tri_y"], f["x"], f["y"]))
        if str(r.get("cung_dia_diem")) == "khong" and not r.get("ly_do_cat"):
            E.append("N01 NOITAP %s: đổi địa điểm mà thiếu ly_do_cat" % e)
    if truoc:
        _, st0, _ = L.build_states(truoc)
        last = st0[sorted(st0, key=lambda k: (k[0], k[1]))[-1]]
        got = {str(r["thuc_the"]): r for r in nt}
        for e, s0 in last.items():
            r = got.get(e)
            if not r:
                E.append("N03 NOITAP thiếu thực thể '%s' có ở cuối tập trước" % e)
                continue
            if str(r.get("cung_dia_diem")) == "co" and s0.get("x") is not None and r.get("vi_tri_x") is not None:
                if math.hypot(float(s0["x"]) - float(r["vi_tri_x"]), float(s0["y"]) - float(r["vi_tri_y"])) > 0.5:
                    E.append("N01 %s: cuối tập trước (%s,%s), đầu tập này (%s,%s)" % (e, s0["x"], s0["y"], r["vi_tri_x"], r["vi_tri_y"]))
                for h in ("tay_trai", "tay_phai"):
                    if str(s0.get(h) or "") != str(r.get(h) or ""):
                        E.append("N01 %s: %s cuối tập trước '%s' khác đầu tập này '%s'" % (e, h, s0.get(h) or "", r.get(h) or ""))
    # S
    ser = {str(r["id"]): r for r in spec.get("BIMAT_SERIES", [])}
    bm = sel(spec.get("BIMAT", []), clip)
    kt = {str(r["clip"]): r for r in spec.get("KICHTINH", [])}
    for r in bm:
        s = ser.get(str(r["thong_tin_id"]))
        e = ep_of(r["clip"]) if not tap else tap
        if str(r["thong_tin_id"]) != "khong_lo_gi_moi":
            if not s:
                E.append("S01 BIMAT %s: id '%s' không có trong BIMAT_SERIES" % (r["clip"], r["thong_tin_id"]))
            elif e is not None and not (int(s["tap_som_nhat"]) <= e <= int(s["tap_muon_nhat"])):
                E.append("S01 BIMAT %s: '%s' chỉ được lộ từ tập %s đến %s" % (r["clip"], r["thong_tin_id"], s["tap_som_nhat"], s["tap_muon_nhat"]))
        pres = {e2 for (k, st) in states.items() if k[0] == str(r["clip"]) for e2 in st}
        for who in L.split(r.get("nguoi_biet_moi")):
            if who not in pres and str(r.get("kenh")) not in ("vat", "am_thanh"):
                E.append("S03 BIMAT %s: %s biết thêm nhưng không có mặt trong clip (kênh '%s')" % (r["clip"], who, r.get("kenh")))
    for c in clips:
        if kt.get(c) and kt[c].get("bi_lo") and not [r for r in bm if str(r["clip"]) == c]:
            E.append("S02 %s: KICHTINH.bi_lo có nhưng BIMAT không có dòng" % c)
    # A
    am = sel(spec.get("AMTHANH", []), clip)
    for r in am:
        if MUSIC.search(str(r.get("am_thanh_en") or "")):
            E.append("A01 %s shot %s: âm thanh có nhạc '%s'" % (r["clip"], r["shot"], r["am_thanh_en"]))
    for c in clips:
        if len([r for r in am if str(r["clip"]) == c]) < 2:
            E.append("A02 %s: cần ≥ 2 dòng AMTHANH" % c)
    for s in shots:
        if not [r for r in am if (str(r["clip"]), int(r["shot"])) == L.key(s)]:
            E.append("A03 %s shot %s: không có dòng AMTHANH" % (s["clip"], s["shot"]))
    # H07-H13
    for s in shots:
        k = L.key(s)
        loai = str(s.get("co_canh_loai") or "")
        names = [x.rstrip("~") for x in L.split(s.get("nguoi_trong_khung"))]
        full = [x for x in L.split(s.get("nguoi_trong_khung")) if not x.endswith("~")]
        part = [x for x in L.split(s.get("nguoi_trong_khung")) if x.endswith("~")]
        n = s.get("so_nguoi_trong_khung")
        if n not in (None, "") and int(n) != len(names):
            E.append("H09 %s shot %s: so_nguoi_trong_khung=%s nhưng liệt kê %d người" % (s["clip"], s["shot"], n, len(names)))
        st = states.get(k, {})
        subj = next((x for x in full if x in st and st[x].get("x") is not None), None)
        if subj and loai in CO_CANH:
            d = math.hypot(float(st[subj]["x"]) - float(s["cam_x"]), float(st[subj]["y"]) - float(s["cam_y"]))
            fh = d * 36.0 / float(s["ong_kinh_mm"])
            lim = {"ecu": (0, 0.9), "cu": (0, 1.6), "insert": (0, 1.6), "mcu": (0, 2.4), "medium": (1.0, 3.2), "medium_wide": (1.8, 4.8), "wide": (3.0, 99)}[loai]
            if not lim[0] <= fh <= lim[1]:
                E.append("H07 %s shot %s: '%s' nhưng cao khung tại %s ≈ %.1f m (khoảng %s–%s m; máy %.1f m, %s mm)" % (s["clip"], s["shot"], loai, subj, fh, lim[0], lim[1], d, s["ong_kinh_mm"]))
        gm = str(s.get("goc_may") or "")
        t = float(s.get("nghieng_do") or 0)
        z = float(s.get("cam_z") or 0)
        if gm == "ngang_mat" and abs(t) > 12 or gm == "cao" and t < 12 or gm == "top_down" and t < 70 or gm == "thap" and (t > 0 or z > 1.1):
            E.append("H08 %s shot %s: goc_may '%s' nhưng nghiêng %s°, cao máy %.2f m" % (s["clip"], s["shot"], gm, t, z))
        if gm == "qua_vai" and not part:
            E.append("H13 %s shot %s: qua_vai cần một người ở gần máy (đánh dấu ~ trong nguoi_trong_khung)" % (s["clip"], s["shot"]))
        if len(names) >= 2 and gm != "qua_vai" and loai in ("ecu", "cu", "insert", "mcu"):
            E.append("H10 %s shot %s: %d người trong khung dọc mà cỡ '%s' không qua vai (cần knee-up hoặc rộng hơn)" % (s["clip"], s["shot"], len(names), loai))
        if s.get("chuc_nang_kich_tinh") not in (None, "") and str(s["chuc_nang_kich_tinh"]) not in CHUC_NANG:
            E.append("H12 %s shot %s: chức năng sai" % (s["clip"], s["shot"]))
    for c in clips:
        cs = [s for s in shots if str(s["clip"]) == c]
        for i in range(2, len(cs)):
            a, b, d = (str(cs[j].get("co_canh_loai") or "") for j in (i - 2, i - 1, i))
            if a and a == b == d:
                E.append("H11 %s shot %d-%d cùng cỡ '%s'" % (c, i - 1, i + 1, a))
        if cs and str(cs[-1].get("chuc_nang_kich_tinh") or "") in ("thiet_lap", "chuyen_canh"):
            E.append("H12 %s: shot cuối phải đọng lại (ket_treo/vat_chung/phan_ung/lo_yeu/doi_dau/dao_chieu)" % c)
    # M
    dc = sel(spec.get("DIPCHUYEN", []), clip)
    boxes = [(float(r["x1"]), float(r["y1"]), float(r["x2"]), float(r["y2"]), str(r["id"])) for r in spec.get("VATMOC", []) if r.get("loai") != "cua" and float(r.get("z2") or 0) > 0.3 and float(r["x1"]) != float(r["x2"]) and float(r["y1"]) != float(r["y2"])]
    keys_sorted = sorted(states, key=lambda k: (k[0], k[1]))
    for r in dc:
        k = (str(r["clip"]), int(r["shot"]))
        w = times.get(k)
        if not w:
            E.append("M01 DIPCHUYEN %s shot %s không có trong SHOT" % (r["clip"], r["shot"]))
            continue
        a, b = float(r["bat_dau_s"]), float(r["ket_thuc_s"])
        if not (w[0] - 0.01 <= a < b <= w[1] + 0.01):
            E.append("M01 %s shot %s %s: %.1f–%.1f s ngoài shot (%.1f–%.1f s)" % (r["clip"], r["shot"], r["nhan_vat"], a, b, w[0], w[1]))
        p, q = (float(r["tu_x"]), float(r["tu_y"])), (float(r["den_x"]), float(r["den_y"]))
        dist = math.hypot(q[0] - p[0], q[1] - p[1])
        sp = dist / max(b - a, 0.01)
        kd = str(r["kieu"])
        lim = {"di": 1.8, "chay": 5.0, "lui": 1.0, "buoc_nua": 1.2, "dung_day": 1.2, "ngoi_xuong": 1.2, "xoay": 1.2, "cui": 1.2, "voi_tay": 1.5}.get(kd)
        if lim is None:
            E.append("M02 kieu '%s' ngoài danh sách %s" % (kd, "/".join(KIEU_DC)))
        elif sp > lim:
            E.append("M02 %s shot %s %s: %s %.1f m trong %.1f s = %.1f m/s (tối đa %.1f)" % (r["clip"], r["shot"], r["nhan_vat"], kd, dist, b - a, sp, lim))
        st = states.get(k, {}).get(str(r["nhan_vat"]))
        i = keys_sorted.index(k) if k in keys_sorted else 0
        pv = states.get(keys_sorted[i - 1], {}).get(str(r["nhan_vat"])) if i else None
        if st and st.get("x") is not None and math.hypot(float(st["x"]) - q[0], float(st["y"]) - q[1]) > 0.5:
            E.append("M03 %s shot %s %s: điểm đến (%s,%s) lệch ma trận cuối shot (%s,%s)" % (r["clip"], r["shot"], r["nhan_vat"], q[0], q[1], st["x"], st["y"]))
        if pv and pv.get("x") is not None and math.hypot(float(pv["x"]) - p[0], float(pv["y"]) - p[1]) > 0.5:
            E.append("M03 %s shot %s %s: điểm đi (%s,%s) lệch ma trận shot trước (%s,%s)" % (r["clip"], r["shot"], r["nhan_vat"], p[0], p[1], pv["x"], pv["y"]))
        for bx in boxes:
            inside = lambda pt: bx[0] <= pt[0] <= bx[2] and bx[1] <= pt[1] <= bx[3]
            if not inside(p) and not inside(q) and seg_hits_box(p, q, bx):
                E.append("M04 %s shot %s %s: đường đi xuyên '%s'" % (r["clip"], r["shot"], r["nhan_vat"], bx[4]))
    dcset = {(str(r["clip"]), int(r["shot"]), str(r["nhan_vat"])) for r in dc}
    for k in keys_sorted:
        if clip and k[0] != clip:
            continue
        i = keys_sorted.index(k)
        if not i:
            continue
        for e, st in states[k].items():
            pv = states[keys_sorted[i - 1]].get(e)
            if e in ppl and pv and st.get("x") is not None and pv.get("x") is not None and keys_sorted[i - 1][0] == k[0]:
                if math.hypot(float(st["x"]) - float(pv["x"]), float(st["y"]) - float(pv["y"])) > 0.3 and (k[0], k[1], e) not in dcset:
                    E.append("M05 %s shot %s: %s đổi vị trí > 0.3 m nhưng không có DIPCHUYEN" % (k[0], k[1], e))
    # E
    ec = sel(spec.get("DUONGCAMXUC", []), clip)
    for c in clips:
        rows = [r for r in ec if str(r["clip"]) == c]
        if not rows:
            E.append("E01 %s: thiếu DUONGCAMXUC" % c)
            continue
        for r in rows:
            if not isinstance(r.get("cuong_do"), int) or not 1 <= r["cuong_do"] <= 5:
                E.append("E04 %s %s: cuong_do phải là số nguyên 1–5" % (c, r.get("nhan_vat")))
        for ch in sorted({str(r["nhan_vat"]) for r in rows}):
            rr = sorted([r for r in rows if str(r["nhan_vat"]) == ch], key=lambda r: float(r["giay_tu"]))
            for x, y in zip(rr, rr[1:]):
                if abs(float(x["giay_den"]) - float(y["giay_tu"])) > 0.3:
                    E.append("E01 %s %s: hở/chồng giữa %.1f s và %.1f s" % (c, ch, float(x["giay_den"]), float(y["giay_tu"])))
                if str(x["cam_xuc"]).strip().lower() == str(y["cam_xuc"]).strip().lower() and x.get("cuong_do") == y.get("cuong_do"):
                    E.append("E02 %s %s: hai đoạn liền cùng '%s' cùng cường độ" % (c, ch, x["cam_xuc"]))
            if float(rr[0]["giay_tu"]) > 1.0 or totals.get(c, 0) - float(rr[-1]["giay_den"]) > 1.0:
                E.append("E01 %s %s: đường cảm xúc không phủ 0–%.1f s" % (c, ch, totals.get(c, 0)))
        ints = [r["cuong_do"] for r in rows if isinstance(r.get("cuong_do"), int)]
        if ints and max(ints) - min(ints) < 2:
            E.append("E03 %s: cường độ cảm xúc không đổi ≥ 2 bậc, thiếu biến chuyển" % c)
    # D07-D09
    pool = set(ppl) | set(spec_ids(spec))
    for r in dx:
        if r.get("bien_doi_theo_giay") is not None and len(re.findall(r"\d+(?:\.\d+)?\s*s", str(r["bien_doi_theo_giay"]))) < 2:
            E.append("D08 %s shot %s: bien_doi_theo_giay cần ≥ 2 mốc giây (ví dụ '0.6 s ... 1.8 s ...')" % (r["clip"], r["shot"]))
        if r.get("nhin") and str(r["nhin"]) not in pool:
            E.append("D09 %s shot %s: nhin '%s' không có trong spec" % (r["clip"], r["shot"], r["nhin"]))
    return E


def spec_ids(spec):
    return [str(r["id"]) for r in spec.get("VATMOC", [])] + [str(r["id"]) for r in spec.get("NHANVAT_DAOCU", [])]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec"); ap.add_argument("--clip"); ap.add_argument("--kich-ban"); ap.add_argument("--tap-truoc"); ap.add_argument("--tap", type=int)
    a = ap.parse_args()
    spec = L.load_spec(a.spec)
    truoc = L.load_spec(a.tap_truoc) if a.tap_truoc else None
    sys.exit(L.report(run(spec, a.clip, a.kich_ban, truoc, a.tap), "ver 34: gói chi tiết ĐẠT"))


if __name__ == "__main__":
    main()
