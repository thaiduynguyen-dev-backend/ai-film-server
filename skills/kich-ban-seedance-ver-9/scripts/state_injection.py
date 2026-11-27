# -*- coding: utf-8 -*-
"""Gói nạp trạng thái để viết tập N: python state_injection.py FILE.xlsx --tap N [--prev TAP_TRUOC.md]
In ra markdown gọn. Nguồn: trạng thái kịch bản, khối thoát của tập N-1 (tab 'Kịch bản T{N-1}' hoặc --prev),
tab 'Sổ chuẩn' (video thật thắng kịch bản), tab 'Yêu cầu kịch bản T{N}' nếu có.
Quy tắc: video đã dựng là chuẩn; Sổ chuẩn thắng kịch bản cũ khi mâu thuẫn.
"""
import argparse, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kb_lib as K

CAN = "Sổ chuẩn"


def tab_text(wb, name):
    if name not in wb.sheetnames:
        return None
    ws = wb[name]
    parts = []
    for r in range(3, ws.max_row + 1):
        v = ws.cell(row=r, column=1).value
        if v:
            parts.append(str(v))
    return "\n".join(parts)


def canon_rows(wb):
    if CAN not in wb.sheetnames:
        return []
    ws = wb[CAN]
    rows = []
    for r in range(4, ws.max_row + 1):
        if ws.cell(row=r, column=1).value is None:
            continue
        rows.append({"tap": ws.cell(row=r, column=1).value, "muc": ws.cell(row=r, column=2).value, "nd": ws.cell(row=r, column=3).value,
                     "khac": ws.cell(row=r, column=4).value, "biet": ws.cell(row=r, column=5).value})
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file")
    ap.add_argument("--tap", type=int, required=True)
    ap.add_argument("--prev")
    a = ap.parse_args()
    from openpyxl import load_workbook
    wb = load_workbook(a.file)
    st = K.load_state(a.file) or K.new_state()
    n = a.tap
    out = [f"# Gói nạp trạng thái để viết tập {n}", ""]
    out += ["**Quy tắc:** Sổ chuẩn (video đã dựng) thắng kịch bản cũ khi mâu thuẫn. Khối khởi tạo tập này phải khớp ký tự với khối thoát tập trước nếu tập trước mở LIEN_MACH.", ""]
    # khối
    blk = next((b for b in st.get("blocks", []) if b["from"] <= n <= b["to"]), None)
    if blk:
        out += [f"## Khối {blk['id']} (tập {blk['from']} đến {blk['to']})", f"- mục tiêu khối: {blk.get('muc_tieu', '(chưa ghi)')}", f"- đòn đảo: {blk.get('dau_dao', '(chưa ghi)')}",
                f"- tập này {'LÀ' if n in (st.get('paywall') or []) else 'không phải'} ngưỡng paywall (câu treo mở, không giải quyết trong tập)", ""]
    plan = st.get("episodes", {}).get(str(n))
    if plan:
        out += [f"## Kế hoạch tập {n}", "- " + "; ".join(f"{k}: {v}" for k, v in plan.items() if k in ("tieu_de", "loai_tap", "tom_tat", "cau_treo", "kieu_ket", "kieu_mo", "dia_diem_dau", "gio_dau")), ""]
    # tập trước
    prev = None
    if a.prev:
        prev = K.parse_tap(K.read_text(a.prev))
    else:
        txt = tab_text(wb, f"Kịch bản T{n-1}")
        if txt:
            prev = K.parse_tap(txt)
    if prev:
        out += [f"## Tập {n-1} đã kết thế nào", f"- loại câu treo: {prev.meta.get('cau_treo')}; kiểu kết: {prev.meta.get('kieu_ket')}; **kiểu mở tập này: {prev.meta.get('kieu_mo_tap_sau')}**",
                f"- ĐIỂM NỐI: {prev.meta.get('diem_noi')}", f"- CAO TRÀO ĐẦU TẬP (3 giây đầu tập này): {prev.meta.get('cao_trao_dau_tap_sau')}", "", f"### Khối thoát tập {n-1} (chép nguyên văn làm khối khởi tạo nếu LIEN_MACH)", "```"]
        for c, v in prev.exit.items():
            out.append(f"{c}:")
            for k, val in v.items():
                out.append(f"  {k}: {val}")
        out += ["```", ""]
    else:
        out += [f"(Không thấy kịch bản tập {n-1} trong file; hỏi người dùng hoặc đưa --prev.)", ""]
    # sổ chuẩn
    rows = canon_rows(wb)
    if rows:
        out += ["## Sổ chuẩn (video đã dựng)"]
        for r in rows:
            tag = " [MỚI, kịch bản chưa biết]" if r["biet"] == "Chưa" else ""
            out.append(f"- Tập {r['tap']}, {r['muc']}{tag} (khác kịch bản gốc: {r['khac']}): {r['nd']}")
        out.append("")
    # trang phục, bí mật, mầm
    cs = st.get("costumes", {})
    if cs:
        out += ["## Trang phục tập này"]
        for c, m in cs.items():
            for rng, code in m.items():
                mm = re.match(r"^(\d+)-(\d+)$", rng)
                if mm and int(mm.group(1)) <= n <= int(mm.group(2)):
                    out.append(f"- {c}: {code}")
        out.append("")
    sec = st.get("secrets", {})
    if sec:
        out += ["## Ai biết gì tính đến hết tập trước"]
        for sid, s in sec.items():
            knows = [w for w, ep in s.get("biet", {}).items() if ep and ep < n]
            out.append(f"- {sid} ({s.get('noi_dung', '')}): biết = {knows or 'chưa ai'}; nổ T{s.get('no_tap', '?')}")
        out.append("")
    pr = st.get("promises", {})
    open_p = [(pid, p) for pid, p in pr.items() if p.get("gieo") is not None and int(p["gieo"]) < n and (p.get("thu") is None or int(p["thu"]) >= n) and p.get("trang_thai") != "HUY"]
    if open_p:
        out += ["## Mầm đang mở"]
        for pid, p in open_p:
            due = " **ĐẾN HẠN THU**" if p.get("thu") and int(p["thu"]) == n else ""
            out.append(f"- {pid}: {p.get('mo_ta')} (gieo T{p.get('gieo')}, thu T{p.get('thu')}; trong video: {p.get('xac_nhan_trong_video', 'CHUA_RO')}){due}")
        out.append("")
    # khung cuối thật của clip cuối tập trước (nguồn trạng thái duy nhất)
    fclip, frow = K.last_frame(a.file, n - 1)
    if frow:
        out += [f"## Khung cuối thật {fclip} (nguồn trạng thái duy nhất; khối khởi tạo phải khớp)"]
        for c_, r_ in frow.items():
            extra_ = "".join(f"; {lab} {r_[k_]}" for k_, lab in (("ben_khung", "bên khung"), ("huong_mat", "hướng mặt"), ("nen", "nền sau lưng")) if r_.get(k_))
            out.append(f"- {c_}: {r_['khung']}; tay trái {r_['tay_trai']}; tay phải {r_['tay_phai']}; vị trí {r_['xy']}; {r_['tu_the']}{extra_}")
        out.append("")
    dx = {c_: v_.get("dien_xuat") for c_, v_ in st.get("characters", {}).items() if v_.get("dien_xuat")}
    if dx:
        out += ["## Diễn xuất từng nhân vật (dùng cho dòng `dien:` ở beat wide)"]
        for c_, d_ in dx.items():
            out.append(f"- {c_}: " + "; ".join(f"{k_}: {v_}" for k_, v_ in d_.items()))
        out.append("")
    cp = K.presence_latest(a.file)
    if cp:
        out += ["## Hiện diện (từ Sổ chuẩn: ai đang trong hay ngoài phòng)"]
        for c, (st_, nd, tp) in cp.items():
            out.append(f"- {c}: **{st_}** (tập {tp}): {nd}" + ("  → muốn xuất hiện lại phải có cảnh vào (beat `vao:`)" if st_ == "NGOAI" else ""))
        out.append("")
    op = K.canon_open_items(a.file)
    if op:
        out += ["## CHƯA XÁC NHẬN từ video (KHÔNG dùng làm điều kiện đầu cảnh; hỏi người dùng hoặc viết sao cho không phụ thuộc)"]
        out += [f"- Tập {t_}, {m_}: {nd}" for t_, m_, nd in op]
        out.append("")
    # yêu cầu
    req = None
    rn = f"Yêu cầu kịch bản T{n}"
    if rn in wb.sheetnames:
        ws = wb[rn]
        parts = []
        for r in range(4, ws.max_row + 1):
            a_, b_ = ws.cell(row=r, column=1).value, ws.cell(row=r, column=2).value
            if a_ and b_:
                parts.append(f"### {a_}\n{b_}")
        req = "\n\n".join(parts)
    if req:
        out += [f"## Yêu cầu kịch bản T{n} (từ tab)", req, ""]
    print("\n".join(out))


if __name__ == "__main__":
    main()
