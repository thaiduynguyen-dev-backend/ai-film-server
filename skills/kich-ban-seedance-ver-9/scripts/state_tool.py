# -*- coding: utf-8 -*-
"""Trạng thái kịch bản nằm trong tab 'Trạng thái kịch bản' của file xlsx dự án (hoặc một tệp .json khi thử).
  python state_tool.py init FILE [--project TEN] [--lang EN] [--sens NHE|VUA]
  python state_tool.py show FILE
  python state_tool.py get FILE ĐƯỜNG.DẪN
  python state_tool.py set FILE ĐƯỜNG.DẪN --json '{...}'        (ghi đè)
  python state_tool.py merge FILE ĐƯỜNG.DẪN --json '{...}'      (gộp dict)
  python state_tool.py append FILE ĐƯỜNG.DẪN --json '{...}'     (thêm vào danh sách)
  python state_tool.py blocks FILE --n 80                       (chia khối, ghi blocks và paywall)
  python state_tool.py export-tabs FILE.xlsx                    (ghi tab 'Kịch bản tổng' và 'Chỉ mục kịch bản' từ trạng thái)
  python state_tool.py add-script FILE.xlsx --file TAP.md [--status Nháp|Đã duyệt]   (nhúng tập, chạy kiểm, cập nhật chỉ mục)
Đường dẫn dùng dấu chấm, ví dụ: episodes.2.cau_treo ; characters.Nora.nhom_tuoi
"""
import argparse, json, os, re, sys, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kb_lib as K
import chia_khoi
import kiem_tap

FONT = "Arial"
BIB, IDX = "Kịch bản tổng", "Chỉ mục kịch bản"


def jarg(s):
    if s is None:
        return None
    if os.path.exists(s):
        with open(s, encoding="utf-8") as f:
            return json.load(f)
    return json.loads(s)


def ensure_file(path):
    if path.lower().endswith(".xlsx") and not os.path.exists(path):
        from openpyxl import Workbook
        wb = Workbook()
        wb.active.title = "Nhật ký"
        wb.save(path)


def get_path(obj, path):
    cur = obj
    for part in path.split("."):
        if isinstance(cur, list):
            cur = cur[int(part)]
        else:
            cur = cur[part]
    return cur


def set_path(obj, path, val, mode="set"):
    parts = path.split(".")
    cur = obj
    for i, part in enumerate(parts):
        last = i == len(parts) - 1
        key = int(part) if isinstance(cur, list) else part
        if last:
            if mode == "set":
                cur[key] = val
            elif mode == "merge":
                cur.setdefault(key, {}).update(val)
            elif mode == "append":
                cur.setdefault(key, []).append(val)
        else:
            if isinstance(cur, dict):
                cur = cur.setdefault(key, {})
            else:
                cur = cur[key]


def cmd_init(a):
    ensure_file(a.file)
    st = K.load_state(a.file) if os.path.exists(a.file) else None
    if st:
        sys.exit("Đã có trạng thái kịch bản trong file này. Dùng set, merge, append để sửa.")
    st = K.new_state(a.project or "", "AU_MY", a.lang, a.sens)
    K.save_state(a.file, st)
    print("Đã tạo trạng thái kịch bản:", a.file)


def load_or_die(path):
    st = K.load_state(path)
    if st is None:
        sys.exit("File chưa có trạng thái kịch bản (chạy init).")
    return st


def cmd_show(a):
    st = load_or_die(a.file)
    print(f"Dự án: {st.get('project')} | thị trường {st.get('market')} | thoại {st.get('language')} | nhạy cảm {st.get('sensitivity')} | {st.get('n_episodes')} tập")
    for k in ("characters", "props", "locations", "secrets", "promises"):
        print(f"{k}: {len(st.get(k, {}))} mục ({', '.join(list(st.get(k, {}))[:8])})")
    print("khối:", [(b['id'], b['from'], b['to']) for b in st.get("blocks", [])], "| paywall:", st.get("paywall"))
    eps = st.get("episodes", {})
    for n in sorted(eps, key=int):
        e = eps[n]
        print(f"  T{n}: {e.get('tieu_de','')} | loại {e.get('loai_tap','?')} | treo {e.get('cau_treo','?')} | kết {e.get('kieu_ket','?')} | mở {e.get('kieu_mo','?')} | {e.get('trang_thai','kế hoạch')}")
    print(f"sự kiện: {len(st.get('events', []))}")


def cmd_get(a):
    print(json.dumps(get_path(load_or_die(a.file), a.path), ensure_ascii=False, indent=1))


def cmd_mut(a, mode):
    st = load_or_die(a.file)
    set_path(st, a.path, jarg(a.json), mode)
    K.save_state(a.file, st)
    print("Đã ghi", a.path)


def cmd_blocks(a):
    key, blocks = chia_khoi.chia(a.n)
    st = load_or_die(a.file)
    old = {b["id"]: b for b in st.get("blocks", [])}
    for b in blocks:
        for k in ("muc_tieu", "keo_keo", "dau_dao"):
            if k in old.get(b["id"], {}):
                b[k] = old[b["id"]][k]
    st["blocks"], st["n_episodes"], st["paywall"] = blocks, a.n, [b["to"] for b in blocks[:-1]]
    K.save_state(a.file, st)
    print("Đã chia khối:", [(b["id"], b["from"], b["to"]) for b in blocks], "paywall:", st["paywall"])


# ------------------------------------------------------------------ tab đọc được
def _style():
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    thin = Side(style="thin", color="BFBFBF")
    return Font, Alignment(wrap_text=True, vertical="top"), PatternFill("solid", fgColor="1F3864"), Border(left=thin, right=thin, top=thin, bottom=thin)


def _write_table(wb, name, title, note, cols, widths, rows):
    from openpyxl.styles import Font
    from openpyxl.utils import get_column_letter
    if name in wb.sheetnames:
        del wb[name]
    ws = wb.create_sheet(name)
    F, wrap, fill, border = _style()
    ws["A1"], ws["A2"] = title, note
    ws["A1"].font, ws["A2"].font = F(name=FONT, size=12, bold=True), F(name=FONT, size=9, italic=True)
    for i, c in enumerate(cols, 1):
        cell = ws.cell(row=3, column=i, value=c)
        cell.font, cell.fill, cell.alignment, cell.border = F(name=FONT, size=10, bold=True, color="FFFFFF"), fill, wrap, border
        ws.column_dimensions[get_column_letter(i)].width = widths[i - 1]
    for r, row in enumerate(rows, 4):
        for i, v in enumerate(row, 1):
            cell = ws.cell(row=r, column=i, value=v)
            cell.font, cell.alignment, cell.border = F(name=FONT, size=10, bold=(i == 1)), wrap, border
        longest = max((len(str(v)) / max(widths[i] * 1.1, 10) for i, v in enumerate(row)), default=1)
        ws.row_dimensions[r].height = min(409, max(18, 14 * (1 + int(longest))))
    ws.freeze_panes = "A4"
    return ws


def bible_rows(st):
    rows = []
    p = st.get("premise", {})
    if p:
        lines = [f"{k}: {v}" for k, v in p.items()]
        rows.append(("Tờ premise", "toàn phim", "\n".join(lines)))
    ch = st.get("characters", {})
    if ch:
        rows.append(("Nhân vật", "toàn phim", "\n".join(
            f"{c}: {v.get('vai_tro','')} | xung đột {v.get('xung_dot_4_tu','')} | nhóm tuổi {v.get('nhom_tuoi','')} | dấu hiệu {v.get('visual_tell','')} | "
            f"việc không bao giờ làm: {v.get('never_do','')}" for c, v in ch.items())))
    sec = st.get("secrets", {})
    if sec:
        out = []
        for sid, s in sec.items():
            biet = "; ".join(f"{who} từ T{ep}" + (f" (cảnh: {s.get('canh',{}).get(who,'?')})" if ep else "") for who, ep in s.get("biet", {}).items())
            out.append(f"{sid}: {s.get('noi_dung','')} | vật chứng {s.get('vat_chung','')} | nổ T{s.get('no_tap','?')} | biết: {biet or 'chưa ai'}")
        rows.append(("Ma trận bí mật", "toàn phim", "\n".join(out)))
    bl = st.get("blocks", [])
    if bl:
        rows.append(("Khối", "toàn phim", "\n".join(
            f"Khối {b['id']}: tập {b['from']} đến {b['to']} ({b['size']} tập)" + (f" | mục tiêu: {b['muc_tieu']}" if b.get("muc_tieu") else "") +
            (f" | đòn đảo: {b['dau_dao']}" if b.get("dau_dao") else "") for b in bl) + f"\nNgưỡng paywall (câu treo mở): {st.get('paywall')}"))
    eps = st.get("episodes", {})
    for b in bl:
        lines = []
        for n in range(b["from"], b["to"] + 1):
            e = eps.get(str(n))
            if e:
                lines.append(f"T{n} {e.get('tieu_de','')} | loại {e.get('loai_tap','?')} | {e.get('tom_tat','')} | treo {e.get('cau_treo','?')} | kết {e.get('kieu_ket','?')} | mở {e.get('kieu_mo','?')} | "
                             f"{e.get('dia_diem_dau','?')}→{e.get('dia_diem_cuoi','?')} {e.get('gio_dau','')}-{e.get('gio_cuoi','')} | {e.get('trang_thai','kế hoạch')}")
        if lines:
            rows.append(("Bản đồ tập", f"{b['from']}-{b['to']}", "\n".join(lines)))
    pr = st.get("promises", {})
    if pr:
        rows.append(("Sổ mầm", "toàn phim", "\n".join(
            f"{pid}: {v.get('mo_ta','')} | gieo T{v.get('gieo','?')} thu T{v.get('thu','?')} | nguồn {v.get('nguon','KE_HOACH')} | trong video: {v.get('xac_nhan_trong_video','CHUA_RO')}" for pid, v in pr.items())))
    return rows


def cmd_export_tabs(a):
    from openpyxl import load_workbook
    st = load_or_die(a.file)
    wb = load_workbook(a.file)
    rows = bible_rows(st)
    _write_table(wb, BIB, "KỊCH BẢN TỔNG (do skill kich-ban-seedance-ver-9 ghi từ trạng thái; sửa qua skill, không sửa tay)",
                 "Mục | Phạm vi | Nội dung. Skill dựng phim đọc tab này để biết cốt truyện, bản đồ tập và sổ mầm.",
                 ["Mục", "Phạm vi", "Nội dung"], [22, 14, 150], rows)
    wb.save(a.file)
    print(f"Đã ghi tab {BIB}: {len(rows)} dòng")


def cmd_add_script(a):
    from openpyxl import load_workbook
    text = K.read_text(a.file_md)
    tap = K.parse_tap(text)
    if tap.number is None:
        sys.exit("Tệp không có dòng '=== TẬP N: ... ==='")
    st = K.load_state(a.file) or K.new_state()
    args = types.SimpleNamespace(level=None, paywall=tap.number in (st.get("paywall") or []), state=a.file)
    prev = None
    eps_prev = (st.get("episodes", {}).get(str(tap.number - 1)) or {})
    if eps_prev.get("tep"):
        try:
            prev = K.parse_tap(K.read_text(eps_prev["tep"]))
        except OSError:
            prev = None
    R, lang, level = kiem_tap.check(tap, args, prev, st)
    est = K.estimate(tap)
    n_err = len(R.errors)
    n_warn = len(R.items) - n_err
    ep = st.setdefault("episodes", {}).setdefault(str(tap.number), {})
    ep.update({"tieu_de": tap.title, "loai_tap": tap.meta.get("loai_tap"), "cau_treo": tap.meta.get("cau_treo"), "kieu_ket": tap.meta.get("kieu_ket"),
               "kieu_mo": tap.meta.get("kieu_mo_tap_sau"), "diem_noi": tap.meta.get("diem_noi"), "cao_trao_dau_tap_sau": tap.meta.get("cao_trao_dau_tap_sau"),
               "dia_diem_dau": (tap.init.get("chung", {}).get("dia_diem")), "dia_diem_cuoi": (tap.exit.get("chung", {}).get("dia_diem")),
               "ngoai_dau": sorted(c for c, v in tap.init.items() if c != "chung" and v.get("hien_dien", "TRONG").split(";")[0].strip().upper() == "NGOAI"),
               "ngoai_cuoi": sorted(c for c, v in tap.exit.items() if c != "chung" and v.get("hien_dien", "TRONG").split(";")[0].strip().upper() == "NGOAI"),
               "so_beat": len(tap.beats), "don_vi": est["total_units"], "loi_E": n_err, "canh_bao_W": n_warn, "ma_bam": K.sha(text),
               "trang_thai": a.status or ep.get("trang_thai") or "Nháp", "tep": os.path.abspath(a.file_md)})
    # nhúng văn bản vào tab
    wb = load_workbook(a.file)
    name = f"Kịch bản T{tap.number}"
    if name in wb.sheetnames:
        del wb[name]
    ws = wb.create_sheet(name)
    F, wrap, fill, border = _style()
    ws["A1"] = f"KỊCH BẢN TẬP {tap.number} (nhúng từ tệp .md; skill dựng phim đọc tab này)"
    ws["A1"].font = F(name=FONT, size=12, bold=True)
    ws["A2"] = f"Mã băm {ep['ma_bam']} | {n_err} lỗi E, {n_warn} cảnh báo W khi nhúng | trạng thái {ep['trang_thai']}"
    ws["A2"].font = F(name=FONT, size=9, italic=True)
    lines = text.splitlines()
    chunks, cur = [], ""
    for ln in lines:
        if len(cur) + len(ln) + 1 > 28000:
            chunks.append(cur)
            cur = ""
        cur += ln + "\n"
    if cur:
        chunks.append(cur)
    for i, ch in enumerate(chunks, 1):
        cell = ws.cell(row=2 + i, column=1, value=ch.rstrip("\n"))
        cell.data_type = "s"  # đoạn bắt đầu bằng "===" không được coi là công thức
        cell.font = F(name="Consolas", size=10)
        cell.alignment = wrap
    ws.column_dimensions["A"].width = 160
    ws.sheet_state = "hidden"   # ver 7: tab phụ ẩn mặc định; chỉ 'Kịch bản tổng' hiện
    wb.save(a.file)
    K.save_state(a.file, st)
    # chỉ mục
    wb = load_workbook(a.file)
    rows = []
    for n in sorted(st["episodes"], key=int):
        e = st["episodes"][n]
        if e.get("ma_bam"):
            rows.append([int(n), e.get("tieu_de"), e.get("loai_tap"), e.get("cau_treo"), e.get("kieu_ket"), e.get("kieu_mo"), e.get("diem_noi"),
                         e.get("so_beat"), e.get("don_vi"), f"{e.get('loi_E')} E / {e.get('canh_bao_W')} W", e.get("ma_bam"), e.get("trang_thai")])
    _write_table(wb, IDX, "CHỈ MỤC KỊCH BẢN", "Mỗi tập một dòng. Văn bản đầy đủ ở tab 'Kịch bản T{N}'; tệp .md là bản dễ đọc.",
                 ["Tập", "Tiêu đề", "Loại tập", "Câu treo", "Kiểu kết", "Kiểu mở tập sau", "ĐIỂM NỐI", "Số beat", "Đơn vị", "Kiểm", "Mã băm", "Trạng thái"],
                 [6, 22, 9, 18, 24, 14, 70, 8, 8, 12, 14, 12], rows)
    wb[IDX].sheet_state = "hidden"
    wb.save(a.file)
    print(f"Đã nhúng tập {tap.number} vào {name}; kiểm: {n_err} E, {n_warn} W; chỉ mục {len(rows)} tập")
    for x in R.items[:20]:
        print(f"  {x['code']} [{x['where']}] {x['msg']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("init"); p.add_argument("file"); p.add_argument("--project"); p.add_argument("--lang", default="EN"); p.add_argument("--sens", default="NHE")
    p.set_defaults(fn=cmd_init)
    p = sub.add_parser("show"); p.add_argument("file"); p.set_defaults(fn=cmd_show)
    p = sub.add_parser("get"); p.add_argument("file"); p.add_argument("path"); p.set_defaults(fn=cmd_get)
    for m in ("set", "merge", "append"):
        p = sub.add_parser(m); p.add_argument("file"); p.add_argument("path"); p.add_argument("--json", required=True)
        p.set_defaults(fn=(lambda mm: (lambda a: cmd_mut(a, mm)))(m))
    p = sub.add_parser("blocks"); p.add_argument("file"); p.add_argument("--n", type=int, required=True); p.set_defaults(fn=cmd_blocks)
    p = sub.add_parser("export-tabs"); p.add_argument("file"); p.set_defaults(fn=cmd_export_tabs)
    p = sub.add_parser("add-script"); p.add_argument("file"); p.add_argument("--file", dest="file_md", required=True); p.add_argument("--status")
    p.set_defaults(fn=cmd_add_script)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
