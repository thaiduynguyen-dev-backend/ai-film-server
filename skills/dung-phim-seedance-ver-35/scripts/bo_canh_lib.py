# -*- coding: utf-8 -*-
"""Thư viện dùng chung của bộ kiểm bối cảnh và truy vết kịch bản (ver 18).

Quy ước tab (giống các tab đầu vào của ver 17): dòng 1 tiêu đề, dòng 2 ghi chú, dòng 3 tên cột, dữ liệu từ dòng 4.
Mọi script ở đây chỉ có ERROR hoặc ĐẠT.
"""
import json, re, sys

# ---- định nghĩa tab -------------------------------------------------------------------------------------------
TABS = {
    "Sổ bối cảnh": {
        "note": "Mỗi biến thể bối cảnh một dòng (địa điểm x giờ x hiện trạng x cách xếp đồ). Ảnh duyệt, Lighting và vùng cấm đứng lấy từ đây. Không sửa tay khi đã duyệt ảnh.",
        "cols": ["Mã biến thể", "Địa điểm", "Tiền tố ảnh", "Cảnh dùng", "Giờ", "Hiện trạng", "Lighting (EN, nguyên văn)",
                 "Khác biến thể trước", "Chuyển từ", "Từ khóa sự kiện chuyển (EN)", "Vùng cấm đứng (JSON)", "Lối vào ra",
                 "Ảnh đã duyệt", "Ghi chú"],
        "keys": ["ma", "dia_diem", "tien_to", "canh", "gio", "hien_trang", "lighting", "khac", "chuyen_tu", "kw_chuyen", "vung_cam",
                 "loi", "anh_duyet", "ghi_chu"],
        "w": [26, 18, 22, 18, 14, 22, 60, 36, 22, 28, 40, 28, 12, 30],
    },
    "Sổ đồ vật": {
        "note": "Mỗi vật quan trọng một dòng. Cửa có người hoặc máy đi qua, hoặc cửa mở trong shot: điền Chiều mở cửa và Ảnh phía sau cửa (ver 24, xem bo-canh.md). Loại: CO_DINH, DI_DONG, DAO_CU, NGUOI_NEN. Hộp x0,y0,x1,y1 (mét). Mặt tiếp cận: tập con của W,E,N,S (phía đứng được). Nguồn: mã dòng kịch bản, HO_SO, ANH_DA_DUYET hoặc DE-XUAT (cần cột Duyệt đề xuất = Đã duyệt).",
        "cols": ["ID", "Biến thể", "Loại", "Từ khóa EN (cách nhau |)", "Số lượng", "Duy nhất", "Hộp (x0,y0,x1,y1)", "Mặt tiếp cận",
                 "Vị trí đúng (từ khóa EN)", "Vị trí cấm (từ khóa EN)", "Trạng thái theo clip (JSON)", "Nguồn", "Duyệt đề xuất",
                 "Chiều mở cửa (vào trong|ra ngoài)", "Ảnh phía sau cửa (tên asset)"],
        "keys": ["id", "bien_the", "loai", "kw", "so_luong", "duy_nhat", "hop", "mat", "vi_tri_dung", "vi_tri_cam", "trang_thai", "nguon", "duyet", "chieu_mo", "anh_sau_cua"],
        "w": [18, 24, 12, 30, 10, 10, 20, 12, 22, 22, 44, 22, 14, 18, 24],
    },
    "Sổ hành động": {
        "note": "Mỗi dòng hành động (A) của kịch bản tách thành beat nhỏ nhất: ai, làm gì, với vật nào, tay nào, kết quả. Từ khóa EN: nhóm cách nhau dấu +, trong nhóm cách nhau |; MỌI nhóm phải có trong shot đã gán.",
        "cols": ["Mã beat", "Mã dòng", "Cảnh", "Chủ thể", "Hành động", "Vật", "Tay", "Kết quả", "Từ khóa EN", "Cần hình học (JSON)", "Clip", "Shot"],
        "keys": ["ma", "dong", "canh", "chu_the", "hanh_dong", "vat", "tay", "ket_qua", "kw", "hinh_hoc", "clip", "shot"],
        "w": [12, 12, 10, 14, 34, 18, 14, 30, 42, 30, 10, 8],
    },
    "Sổ nhân vật cảnh": {
        "note": "Trạng thái từng nhân vật theo cảnh: trang phục bắt buộc, đồ mang theo, thứ CẤM xuất hiện (từ khóa EN, cách nhau |). Nguồn là mã dòng kịch bản hoặc hồ sơ.",
        "cols": ["Cảnh", "Nhân vật", "Trang phục bắt buộc (EN kw)", "Đồ mang theo (EN kw)", "Cấm xuất hiện (EN kw)", "Trạng thái khác", "Nguồn"],
        "keys": ["canh", "ten", "trang_phuc", "mang", "cam", "khac", "nguon"],
        "w": [10, 14, 44, 36, 36, 36, 18],
    },
    "Số liệu": {
        "note": "Con số và số lượng nêu trong kịch bản. Mẫu EN là biểu thức chính quy phải khớp trong prompt của các clip liệt kê.",
        "cols": ["Mã", "Cảnh", "Nội dung", "Số", "Mẫu EN (regex)", "Clip bắt buộc (cách nhau ,)", "Nguồn"],
        "keys": ["ma", "canh", "noi_dung", "so", "mau", "clip", "nguon"],
        "w": [10, 10, 40, 8, 40, 24, 16],
    },
    "Hiện diện": {
        "note": "Ai có mặt từ đầu cảnh, ai vào ở dòng nào, ai ra ở dòng nào, qua lối nào.",
        "cols": ["Cảnh", "Nhân vật", "Có mặt từ đầu", "Vào ở dòng", "Ra ở dòng", "Lối vào ra", "Nguồn"],
        "keys": ["canh", "ten", "tu_dau", "vao", "ra", "loi", "nguon"],
        "w": [10, 14, 14, 14, 14, 30, 16],
    },
    "Điểm mơ hồ": {
        "note": "Chỗ kịch bản mơ hồ hoặc mâu thuẫn. Cách hiểu tối thiểu là mặc định; người dùng duyệt thì Trạng thái = Đã trả lời. Chưa trả lời thì chưa được viết prompt cảnh đó.",
        "cols": ["Mã", "Cảnh", "Dòng kịch bản", "Điều mơ hồ", "Cách hiểu tối thiểu (mặc định)", "Trả lời của người dùng", "Trạng thái"],
        "keys": ["ma", "canh", "dong", "mo_ho", "mac_dinh", "tra_loi", "trang_thai"],
        "w": [8, 10, 14, 50, 50, 30, 14],
    },
    "Sổ trạng thái": {
        "note": "Sổ sự kiện nhân quả (ver 20): MỌI thay đổi nhìn thấy được (vào, rời, ngoài khung, đi chỗ khác, đổi tư thế, cầm, đặt, đưa, hỏng, mở, đóng, phản ứng, biết) là một dòng. Sự kiện: VAO, ROI, NGOAI_KHUNG, DI_CHUYEN, DOI_TU_THE, CAM, DAT, DUA, HONG, DOI_TRANG_THAI, PHAN_UNG, BIET. Thực thể: tên người hoặc ID ở Sổ đồ vật. Giây: mốc giây trong clip. Nguyên nhân: mã dòng kịch bản, mã sự kiện trước (S001) hoặc một câu EN ngắn. Nguồn: mã dòng kịch bản hoặc de-xuat-toi-thieu (phải nêu mã sự kiện ở Phản biện). Từ khóa EN phải có trong đoạn Shot hoặc khối TIMELINE tương ứng của prompt.",
        "cols": ["Mã", "Cảnh", "Clip", "Shot", "Giây", "Thực thể", "Sự kiện", "Tác nhân", "Nguyên nhân", "Cách thức (EN)", "Từ khóa EN", "Nguồn"],
        "keys": ["ma", "canh", "clip", "shot", "giay", "thuc_the", "su_kien", "tac_nhan", "nguyen_nhan", "cach", "kw", "nguon"],
        "w": [8, 10, 10, 8, 8, 18, 16, 14, 34, 30, 34, 18],
    },
    "Sổ mặt bằng": {
        "note": "Mặt bằng nhà nhiều phòng (ver 25). Loại: PHONG (một phòng: Nhà, Phòng A, kích thước, tầng, Khối phong cách), CUA (một cửa hoặc lối thông: Phòng A với Tường A, Phòng B với Tường B, chiều mở, ảnh phía sau cửa; hai tường phải đối nhau: E-W, N-S), DI (một chuyến đi theo kịch bản: Phòng A đến Phòng B qua Cửa = mã dòng CUA, Nguồn). Tường: E, W, N, S theo hướng Bắc của nhà. Kiểm bằng kiem_mat_bang.py (B09 đến B11).",
        "cols": ["Mã", "Loại", "Nhà", "Phòng A", "Tường A", "Phòng B", "Tường B", "Chiều mở (vào trong|ra ngoài)", "Ảnh phía sau cửa (tên asset)", "Khối phong cách", "Kích thước (m)", "Tầng", "Nguồn"],
        "keys": ["ma", "loai", "nha", "a", "tuong_a", "b", "tuong_b", "chieu_mo", "anh", "phong_cach", "kich_thuoc", "tang", "nguon"],
        "w": [8, 8, 12, 14, 8, 14, 8, 14, 22, 18, 12, 6, 18],
    },
    "Ngoại lệ": {
        "note": "Ngoại lệ có lý do của kiem_nhan_qua.py (ver 23): lỗi có Mã lỗi khớp và Chuỗi vị trí nằm trong vị trí lỗi thì được bỏ qua và in thành [NGOẠI LỆ]. Lý do bắt buộc; ghi cả vào cột Rủi ro còn mở của clip.",
        "cols": ["Mã lỗi", "Chuỗi vị trí", "Lý do", "Người duyệt"],
        "keys": ["ma_loi", "vi_tri", "ly_do", "duyet"],
        "w": [10, 30, 60, 14],
    },
    "Phiếu đối chiếu": {
        "note": "Sau khi chạy: mỗi dòng kịch bản (A, D, C) một dòng. Kết quả: Khớp, Lệch, Thiếu, Thừa. Lệch, Thiếu, Thừa phải có phân loại lỗi (Sổ, Ảnh, Prompt, Mô hình) và cách sửa.",
        "cols": ["Mã dòng", "Clip", "Shot", "Mốc giây", "Kết quả", "Bằng chứng (khung hình, mốc giây)", "Phân loại lỗi", "Cách sửa", "Nhân quả (ver 20)"],
        "keys": ["dong", "clip", "shot", "moc", "ket_qua", "bang_chung", "phan_loai", "cach_sua", "nhan_qua"],
        "w": [12, 10, 8, 12, 10, 60, 14, 40, 16],
    },
}
RESULTS = ("Khớp", "Lệch", "Thiếu", "Thừa")
CLASSES = ("Sổ", "Ảnh", "Prompt", "Mô hình")
CAUSAL = ("Vào", "Rời", "Đổi chỗ", "Tư thế", "Vật", "Trạng thái", "Phản ứng", "Tiếng", "Thừa", "Không liên quan")


def sheet_rows(wb, name):
    """Trả về danh sách dict theo khóa nội bộ (keys) của tab; tab thiếu thì None."""
    if name not in wb.sheetnames:
        return None
    ws = wb[name]
    spec = TABS[name]
    hdr = [ws.cell(3, c).value for c in range(1, ws.max_column + 1)]
    out = []
    for r in range(4, ws.max_row + 1):
        row = {}
        empty = True
        for k, col in zip(spec["keys"], spec["cols"]):
            if col in hdr:
                v = ws.cell(r, hdr.index(col) + 1).value
            else:
                v = None
            v = "" if v is None else str(v).strip()
            if v:
                empty = False
            row[k] = v
        if not empty:
            row["_r"] = r
            out.append(row)
    return out


def jparse(s, default=None):
    if not s:
        return default
    try:
        return json.loads(s)
    except Exception:
        return default


def split_kw(s):
    return [x.strip() for x in re.split(r"[|]", s or "") if x.strip()]


def has_kw(text, kws):
    t = text.lower()
    return any(k.lower() in t for k in kws)


def beat_groups(s):
    """'a|b + c' thành [[a, b], [c]]."""
    return [[x.strip() for x in g.split("|") if x.strip()] for g in (s or "").split("+") if g.strip()]


def video_clips(wb):
    """Mọi clip của mọi tab Prompt video: [{clip, canh, refs, prompt, tab}] theo thứ tự tập, clip."""
    out = []
    for n in wb.sheetnames:
        if not n.startswith("Prompt video"):
            continue
        ws = wb[n]
        hdr = [ws.cell(3, c).value for c in range(1, ws.max_column + 1)]
        ix = {h: i + 1 for i, h in enumerate(hdr) if h}
        for r in range(4, ws.max_row + 1):
            cid = ws.cell(r, ix["Clip"]).value
            if not cid:
                continue
            out.append({
                "clip": str(cid), "canh": str(ws.cell(r, ix["Cảnh"]).value or ""), "tab": n,
                "refs": [x.strip() for x in str(ws.cell(r, ix["Tham chiếu đính kèm (theo thứ tự)"]).value or "").split(",") if x.strip()],
                "prompt": str(ws.cell(r, ix["Prompt (EN)"]).value or ""),
            })
    return out


def specs(wb):
    """Tab ẩn Đặc tả: {clip: dict}."""
    out = {}
    if "Đặc tả" in wb.sheetnames:
        ws = wb["Đặc tả"]
        for r in range(4, ws.max_row + 1):
            cid = ws.cell(r, 1).value
            if cid:
                try:
                    out[str(cid)] = json.loads(ws.cell(r, 2).value)
                except Exception:
                    pass
    return out


def script_lines(wb):
    """Tab Kịch bản tách: [{tap, canh, ma, loai, ...}]."""
    if "Kịch bản tách" not in wb.sheetnames:
        return []
    ws = wb["Kịch bản tách"]
    hdr = [ws.cell(3, c).value for c in range(1, ws.max_column + 1)]
    ix = {h: i + 1 for i, h in enumerate(hdr) if h}
    out = []
    for r in range(4, ws.max_row + 1):
        ma = ws.cell(r, ix["Mã dòng"]).value
        if ma:
            out.append({"tap": ws.cell(r, ix["Tập"]).value, "canh": str(ws.cell(r, ix["Cảnh"]).value or ""), "ma": str(ma),
                        "loai": str(ws.cell(r, ix["Loại"]).value or "")})
    return out


def shots_of(prompt):
    """Tách prompt thành {số shot: đoạn văn}. Nhận cả dạng 'Shot 3 (...)' lẫn khối timeline; không thấy thì {}."""
    parts = {}
    ms = list(re.finditer(r"(?m)^Shot (\d+)\b", prompt))
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(prompt)
        parts.setdefault(int(m.group(1)), prompt[m.start():end])
    # ver 23: thêm đoạn TIMELINE của shot (nơi sinh_prompt đặt hành động); trước đây từ khóa hành động chỉ nằm ở TIMELINE nên T01 báo thiếu
    th = list(re.finditer(r"(?m)^[\d.]+-[\d.]+s \| .*?\bShot (\d+)\b", prompt))
    for i, m in enumerate(th):
        end = th[i + 1].start() if i + 1 < len(th) else len(prompt)
        stop = re.search(r"(?m)^(SOUND|NEGATIVES)\b", prompt[m.start():end])
        if stop:
            end = m.start() + stop.start()
        n = int(m.group(1))
        if n in parts:
            parts[n] += "\n" + prompt[m.start():end]
    return parts


def norm_ws(s):
    return re.sub(r"\s+", " ", s or "").strip()


def clip_order(clip):
    m = re.match(r"T(\d+)C(\d+)", clip)
    return (int(m.group(1)), int(m.group(2))) if m else (999, 999)


DOOR_RE = r"\b(doors?|gates?|doorway)\b"
DOOR_KINDS = ("VAO", "ROI", "NGOAI_KHUNG", "DOI_TRANG_THAI")


def door_objects(wb):
    """Vật là cửa (từ khóa door/gate) của Sổ đồ vật: {id: dòng}."""
    import re
    return {o["id"]: o for o in (sheet_rows(wb, "Sổ đồ vật") or []) if re.search(DOOR_RE, o["id"] + " " + o["kw"], re.I)}


def door_events(wb):
    """Ver 24: {clip: {id cửa}} từ Sổ trạng thái: sự kiện mở cửa hoặc người vào, ra qua cửa (thực thể là cửa)."""
    doors = door_objects(wb)
    out = {}
    for r in sheet_rows(wb, "Sổ trạng thái") or []:
        if r["su_kien"] in DOOR_KINDS and r["thuc_the"] in doors:
            out.setdefault(r["clip"], set()).add(r["thuc_the"])
    return out


def image_assets(wb):
    """Tên asset trong mọi tab 'Ảnh tham chiếu': {tên: trạng thái}."""
    out = {}
    if "Ảnh tham chiếu" not in wb.sheetnames:
        return out
    ws = wb["Ảnh tham chiếu"]
    for r in range(1, ws.max_row + 1):
        if ws.cell(r, 1).value == "STT":
            hdr = [ws.cell(r, c).value for c in range(1, ws.max_column + 1)]
            i, j = hdr.index("Tên asset") + 1, hdr.index("Trạng thái") + 1
            k = r + 1
            while ws.cell(k, i).value:
                out[str(ws.cell(k, i).value).strip()] = str(ws.cell(k, j).value or "").strip()
                k += 1
    return out
