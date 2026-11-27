# -*- coding: utf-8 -*-
"""Kiểm trạng thái cả phim (kịch bản tổng): python kiem_ban_do.py FILE.xlsx|state.json [--json]
Mã B: E = phải sửa, W = cảnh báo. Ngưỡng RBI, SRR là [SUY LUẬN], chỉ cảnh báo.
"""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kb_lib as K
import chia_khoi

PREMISE_KEYS = {"logline": "logline", "dong_ho_dem_nguoc": "vì sao bây giờ (đồng hồ đếm ngược)", "vi_sao_khong_goi_canh_sat": "vì sao không gọi cảnh sát",
                "vi_sao_phan_dien_khong_tieu_diet": "vì sao phản diện không xử lý ngay", "cai_gia": "cái giá của nhân vật chính",
                "vat_chung_khong_chu": "vật chứng nhận diện bằng hình, không chữ", "xung_dot_4_tu": "xung đột 4 từ"}


def epnum(x):
    try:
        return int(x)
    except (TypeError, ValueError):
        m = re.search(r"\d+", str(x or ""))
        return int(m.group(0)) if m else None


def check(st):
    out = []

    def add(code, where, msg):
        out.append({"code": code, "where": where, "msg": msg})

    N = st.get("n_episodes") or 0
    blocks = st.get("blocks", [])
    if N and blocks:
        _, want = chia_khoi.chia(N)
        if [(b["from"], b["to"]) for b in blocks] != [(b["from"], b["to"]) for b in want]:
            add("B01", "blocks", f"bảng khối khác công thức chia_khoi cho {N} tập: {[(b['from'], b['to']) for b in blocks]} so với {[(b['from'], b['to']) for b in want]}")
        pw = [b["to"] for b in blocks[:-1]]
        if st.get("paywall") != pw:
            add("B02", "paywall", f"paywall {st.get('paywall')} không trùng cuối các khối {pw}")
    elif not blocks:
        add("B01", "blocks", "chưa chia khối (chạy state_tool.py blocks --n N)")
    eps = st.get("episodes", {})
    # tờ premise
    prem = st.get("premise", {})
    for k, label in PREMISE_KEYS.items():
        if not prem.get(k):
            add("B09", "premise", f"thiếu mục '{label}' (premise phải trả lời đủ 5 bài kiểm)")
    cd = prem.get("dong_ho_dem_nguoc_ngay")
    if cd is not None and not (isinstance(cd, int) and 0 < cd <= 30):
        add("B09", "premise", "dong_ho_dem_nguoc_ngay phải là số nguyên từ 1 đến 30 [SUY LUẬN]")
    # nhân vật
    for c, v in st.get("characters", {}).items():
        for k in ("xung_dot_4_tu", "never_do", "nhom_tuoi", "visual_tell"):
            if not v.get(k):
                add("B10", f"characters.{c}", f"thiếu {k}")
        if v.get("chinh") and not v.get("dien_xuat"):
            add("B14", f"characters.{c}", "nhân vật chính chưa có dien_xuat (tư thế, trọng tâm, nhịp, hành động quen tay, thế thượng và thế hạ) cho shot wide")
        blob = " ".join(str(x) for x in v.values())
        if re.search(r"\b\d{2}\s*(tuổi|years? old|yo)\b", blob, re.I) or re.search(r"\b\d{2}\s*tuổi", blob):
            add("B10", f"characters.{c}", "ghi số tuổi cụ thể (chỉ ghi nhóm tuổi chung)")
    initials = {}
    for c, v in st.get("characters", {}).items():
        if v.get("chinh"):
            initials.setdefault(c[0].upper(), []).append(c)
    for ch, names in initials.items():
        if len(names) > 1:
            add("B11", "characters", f"nhân vật chính trùng chữ cái đầu {ch}: {names} (khó phân biệt khi nghe)")
    # bản đồ tập
    keys = sorted(eps, key=int)
    arch_last, cliff_run = {}, []
    for n in keys:
        e = eps[n]
        i = int(n)
        for k in ("loai_tap", "cau_treo", "kieu_ket", "kieu_mo", "dia_diem_dau", "dia_diem_cuoi"):
            if not e.get(k) and e.get("trang_thai", "kế hoạch") != "kế hoạch" or (not e.get(k) and k in ("loai_tap", "cau_treo", "kieu_mo")):
                add("B03", f"T{n}", f"thiếu {k}")
        if e.get("cau_treo") and e["cau_treo"] not in K.CLIFF_TYPES:
            add("B03", f"T{n}", f"cau_treo {e['cau_treo']} không thuộc 6 loại")
        if e.get("kieu_ket") and e["kieu_ket"] not in K.END_TYPES:
            add("B03", f"T{n}", f"kieu_ket {e['kieu_ket']} không thuộc {K.END_TYPES}")
        lt = e.get("loai_tap")
        if lt:
            if lt in arch_last and i - arch_last[lt] < 2:
                add("B04", f"T{n}", f"loại tập {lt} lặp sau chỉ {i - arch_last[lt]} tập (tối thiểu 2)")
            arch_last[lt] = i
        ct = e.get("cau_treo")
        cliff_run.append(ct)
        if len(cliff_run) >= 3 and ct and cliff_run[-1] == cliff_run[-2] == cliff_run[-3]:
            add("B05", f"T{n}", f"3 tập liên tiếp cùng loại câu treo {ct}")
        nxt = eps.get(str(i + 1))
        if e.get("kieu_mo") == "LIEN_MACH":
            if nxt is None:
                continue
            if e.get("dia_diem_cuoi") and nxt.get("dia_diem_dau") and e["dia_diem_cuoi"] != nxt["dia_diem_dau"]:
                add("B03", f"T{n}->T{i+1}", f"LIEN_MACH nhưng địa điểm cuối {e['dia_diem_cuoi']} khác địa điểm đầu tập sau {nxt['dia_diem_dau']}")
            if e.get("gio_cuoi") and nxt.get("gio_dau") and str(e["gio_cuoi"]) != str(nxt["gio_dau"]):
                add("B03", f"T{n}->T{i+1}", f"LIEN_MACH nhưng giờ cuối {e['gio_cuoi']} khác giờ đầu tập sau {nxt['gio_dau']} (nhảy thời gian phải là CUT)")
        if e.get("kieu_mo") == "LIEN_MACH" and nxt is not None and ("ngoai_cuoi" in e or "ngoai_dau" in nxt):
            a_, b_ = sorted(e.get("ngoai_cuoi", [])), sorted(nxt.get("ngoai_dau", []))
            if a_ != b_:
                add("B13", f"T{n}->T{i+1}", f"LIEN_MACH nhưng người ngoài phòng cuối tập {n} {a_} khác đầu tập {i+1} {b_} (xuất hiện không có cảnh vào)")
        if i in (st.get("paywall") or []):
            if not e.get("cau_hoi_mo"):
                add("B02", f"T{n}", "tập ngưỡng paywall chưa có cau_hoi_mo (câu hỏi hoặc thế kẹt còn mở)")
            if e.get("kieu_ket") not in ("DONG_BANG_TOI_HAU_THU", "DONG_BANG_HANH_DONG"):
                add("B02", f"T{n}", "tập ngưỡng paywall phải kết bằng đóng băng")
    # bí mật
    for sid, s in st.get("secrets", {}).items():
        if not s.get("no_tap"):
            add("B06", sid, "thiếu no_tap (tập bùng nổ)")
        for who, ep in s.get("biet", {}).items():
            if ep and not (s.get("canh", {}) or {}).get(who):
                add("B06", sid, f"{who} biết từ tập {ep} nhưng chưa ghi cảnh cụ thể cho biết")
    # mầm
    cur_ep = max([int(n) for n in keys if eps[n].get("trang_thai") not in (None, "kế hoạch")] or [0])
    for pid, p in st.get("promises", {}).items():
        g, t = epnum(p.get("gieo")), epnum(p.get("thu"))
        if g is None:
            add("B07", pid, "thiếu tập gieo")
            continue
        if t is None:
            add("B07", pid, "thiếu tập thu (mầm mồ côi) hoặc ghi trang_thai HUY kèm cảnh hủy")
        elif t - g < 2:
            add("B07", pid, f"gieo T{g} thu T{t}: cách {t - g} tập (tối thiểu 2)")
        if p.get("nguon") == "DA_DUNG" and p.get("xac_nhan_trong_video") in (None, "CHUA_RO"):
            add("B07", pid, "mầm gieo trong tập đã dựng nhưng chưa xác nhận có trong video")
        if g is not None and t is not None and t - g <= 5:
            blk = next((b for b in blocks if b["from"] <= g <= b["to"]), None)
            if blk and t > blk["to"]:
                add("B07", pid, f"mầm ngắn hạn (cách {t-g} tập) thu sau khi khối {blk['id']} đã kết")
    # sự kiện: RBI, SRR, trùng hợp
    ev = st.get("events", [])
    for b in blocks:
        inb = [e for e in ev if b["from"] <= epnum(e.get("tap")) <= b["to"]] if ev else []
        if not inb:
            continue
        pd = sum(1 for e in inb if e.get("ben") == "PD")
        nc = sum(1 for e in inb if e.get("ben") == "NC")
        if pd:
            rbi = nc / pd
            if not 0.8 <= rbi <= 1.2:
                add("B08", f"khối {b['id']}", f"RBI = {nc}/{pd} = {rbi:.2f} ngoài 0,8 đến 1,2 [SUY LUẬN]; sửa nội dung, đừng sửa số")
        stuck = [e for e in inb if e.get("ket")]
        if stuck:
            own = sum(1 for e in stuck if e.get("rescued_by") in (None, "SELF", ""))
            srr = own / len(stuck)
            if srr < 0.8:
                add("B08", f"khối {b['id']}", f"SRR = {own}/{len(stuck)} = {srr:.2f} dưới 0,8 [SUY LUẬN]: nhân vật chính được người khác cứu quá nhiều")
            allies = sum(1 for e in stuck if e.get("rescued_by") not in (None, "SELF", ""))
            if allies > 1:
                add("B08", f"khối {b['id']}", f"nam chính hoặc đồng minh cứu trực tiếp {allies} lần (tối đa 1 mỗi khối)")
        tr = [e for e in inb if e.get("trung_hop")]
        if len(tr) > 1:
            add("B12", f"khối {b['id']}", f"{len(tr)} lần trùng hợp trong khối (tối đa 1, chỉ để đẩy vào rắc rối)")
        for e in tr:
            if e.get("loai") == "cuu":
                add("B12", e.get("id", "?"), "dùng trùng hợp để cứu nguy (cấm)")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    st = K.load_state(a.file)
    if st is None:
        sys.exit("Không có trạng thái kịch bản trong file.")
    out = check(st)
    if a.json:
        print(json.dumps(out, ensure_ascii=False, indent=1))
    else:
        for x in out:
            print(f"{x['code']} [{x['where']}] {x['msg']}")
        print(f"--- {len(out)} mục cần xem")
    sys.exit(1 if any(x["code"] in ("B01", "B02", "B03", "B06", "B07", "B09", "B10", "B12", "B13") for x in out) else 0)


if __name__ == "__main__":
    main()
