#!/usr/bin/env python3
"""Công cụ xlsx cho skill dung-phim-seedance-ver-16.

Một file xlsx cho cả phim, các tab:
  Ảnh tham chiếu | Voice tham chiếu | Chữ trên hình | Báo cáo đầu vào | Thông tin cố định | Nhật ký | Prompt video T1, T2, ...
Tab ẩn (nguồn nhúng nguyên văn, để chat mới chỉ cần đính kèm xlsx): Nguồn - Kịch bản, Nguồn - Hồ sơ nhân vật, Nguồn - Tóm tắt tập,
  Nguồn - Thông tin chung, Kịch bản tách, Thuật ngữ, Sổ chuẩn, Khung cuối thật, Phiếu vá T{N}.

Lệnh (mọi tham số --json nhận đường dẫn file JSON hoặc chuỗi JSON):
  init FILE --title TEN
  add-images FILE --episode N --json rows.json        thêm một đoạn ảnh mới ở cuối tab Ảnh
  update-image FILE --ten TEN [--trang-thai X] [--du-lieu X] [--ghi-chu X]
  add-voices FILE --json rows.json
  set-voice FILE --ten TEN --trang-thai X [--ghi-chu X]
  set-fixed FILE --json rows.json                     upsert theo (nhom, muc)
  set-status FILE --json obj.json                     khối "Tình hình hiện tại" ở đầu tab Nhật ký
  add-log FILE --json rows.json
  add-video FILE --episode N --json clips.json [--replace]
  set-clip FILE --episode N --clip T1C01 --json obj.json
  add-source FILE --name "Kịch bản" --text-file F      nhúng nguyên văn một khối đầu vào vào tab ẩn "Nguồn - <name>" (chia dòng, dưới 32.000 ký tự mỗi ô)
  add-parsed FILE --json rows.json                      tab ẩn "Kịch bản tách" (từ doc_kich_ban.py rows): mã dòng, loại, người nói, kênh, nội dung, nối tiếp
  add-onscreen FILE --json rows.json [--replace]        tab "Chữ trên hình" (từ doc_kich_ban.py onscreen), cột Chuẩn hóa và Cờ do Claude điền
  set-glossary FILE --json rows.json                    tab ẩn "Thuật ngữ": gốc (Trung, Anh...), tên asset EN, loại, ghi chú (upsert theo gốc)
  add-report FILE --json rows.json [--replace]          tab "Báo cáo đầu vào": CẦN XÁC NHẬN có đánh số, mặc định đề xuất, trả lời, trạng thái
  set-report FILE --stt N --tra-loi X [--trang-thai Y]  ghi câu trả lời của người dùng cho mục N
  add-next-request FILE --episode M [--json rows.json] [--replace]   tạo tab "Phiếu vá TM" (chỗ video thật lệch kịch bản, cần vá tập M)
  set-next-request FILE --episode M --muc K --json obj.json          sửa khối K của phiếu vá (1 đến 4)
  add-canon FILE --json rows.json                                    tab "Sổ chuẩn": mỗi dòng một điều video đã chốt (tap, muc, noi_dung, khac, da_biet)
  add-presence FILE --char Baker --state NGOAI --tap 1 --clip T1C03 --qua "..."   ghi dòng "Hiện diện" vào Sổ chuẩn (ai trong hay ngoài phòng)
  add-frame FILE --json rows.json      ghi tab "Khung cuối thật" (từ video: ai trong khung, tay trái, tay phải, vị trí)
  set-stations FILE --location SanhChinh --json tram.json   ghi bảng trạm máy vào "Thông tin cố định" (chỉ để tính)
  apply-visibility FILE [--show "Tab1,Tab2"]   ẩn mọi tab trừ Ảnh, Voice, các tab Prompt video và ẩn cột phụ trong ba loại tab đó (--all-cols để giữ cột)
  mark-canon-known FILE                                              đánh dấu mọi dòng Sổ chuẩn là đã vá vào tập sau
  new-version FILE [--outdir DIR]                     sao chép thành _vN+1 và in đường dẫn
  show FILE                                           tóm tắt nội dung file

Sau khi thêm tab video, chạy recalc của skill xlsx để cột "Số ký tự" (công thức LEN) có giá trị.
"""
import argparse
import json
import os
import re
import shutil
import sys

from openpyxl import Workbook, load_workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

IMG, VOI, FIX, LOG = "Ảnh tham chiếu", "Voice tham chiếu", "Thông tin cố định", "Nhật ký"


def VID(n):
    return f"Prompt video T{n}"


FONT = "Arial"
IMG_COLS = ["STT", "Loại", "Tên asset", "Đính kèm khi tạo", "Prompt ảnh (EN)", "Tỉ lệ",
            "Trạng thái", "Dữ liệu ghi từ ảnh", "Ghi chú duyệt / Prompt sửa"]
IMG_W = [6, 14, 20, 34, 90, 8, 14, 44, 44]
VOI_COLS = ["Tên audio", "Nhân vật", "Mô tả giọng (EN, dán vào ElevenLabs)", "Câu thoại mẫu (EN)",
            "Dùng ở tập", "Trạng thái", "Ghi chú"]
VOI_W = [18, 16, 70, 50, 12, 14, 36]
FIX_COLS = ["Nhóm", "Mục", "Nội dung"]
FIX_W = [20, 34, 120]
LOG_COLS = ["Lần", "Tập", "Mục", "Kết quả", "Lỗi", "Cách sửa", "Trạng thái giả thuyết"]
LOG_W = [22, 8, 28, 40, 40, 40, 24]
STATUS_KEYS = ["Phiên bản file", "Đã xong", "Đang chờ", "Việc tiếp theo", "Đoạn bàn giao sang chat mới"]
LOG_HEADER_ROW = 10
VID_COLS = ["Clip", "Cảnh", "Thời lượng (s)", "Số shot", "Tham chiếu đính kèm (theo thứ tự)", "Audio đính kèm",
            "Ảnh đầu", "Shot list", "Prompt (EN)", "Số ký tự", "Thoại (EN)", "Trạng thái đầu clip",
            "Trạng thái cuối clip", "Phản biện", "Rủi ro còn mở", "Mức rủi ro", "Trạng thái",
            "Kết quả tạo và lỗi", "Cách sửa", "Quy tắc"]
VID_W = [9, 10, 10, 8, 34, 22, 20, 50, 100, 10, 40, 36, 36, 46, 30, 10, 14, 40, 40, 9]
VID_KEYS = ["clip", "canh", "thoi_luong", "so_shot", "tham_chieu", "audio", "anh_dau", "shot_list", "prompt",
            None, "thoai", "trang_thai_dau", "trang_thai_cuoi", "phan_bien", "rui_ro", "muc_rui_ro",
            "trang_thai", "ket_qua", "cach_sua", "quy_tac"]
PROMPT_COL = VID_COLS.index("Prompt (EN)") + 1
LEN_COL = VID_COLS.index("Số ký tự") + 1

HEAD_FILL = PatternFill("solid", fgColor="1F3864")
BAND_FILL = PatternFill("solid", fgColor="D9E2F3")
OK_FILL = PatternFill("solid", fgColor="C6EFCE")
BAD_FILL = PatternFill("solid", fgColor="FFC7CE")
WARN_FILL = PatternFill("solid", fgColor="FFEB9C")
GREY_FILL = PatternFill("solid", fgColor="D9D9D9")
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")


# ---------- tiện ích ----------
def load_json(arg):
    if arg is None:
        return None
    if os.path.exists(arg):
        with open(arg, encoding="utf-8") as f:
            return json.load(f)
    return json.loads(arg)


def style(cell, bold=False, color="000000", fill=None, border=True):
    cell.font = Font(name=FONT, size=10, bold=bold, color=color)
    cell.alignment = WRAP
    if fill:
        cell.fill = fill
    if border:
        cell.border = BORDER


def header_row(ws, row, cols):
    for i, name in enumerate(cols, start=1):
        c = ws.cell(row=row, column=i, value=name)
        style(c, bold=True, color="FFFFFF", fill=HEAD_FILL)


def set_widths(ws, widths):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def band(ws, row, text, ncols):
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=ncols)
    c = ws.cell(row=row, column=1, value=text)
    style(c, bold=True, fill=BAND_FILL)


def img_status_kind(v):
    """ver 28: 'ok' (xanh), 'redo' (hồng), 'off' (xám) hoặc None."""
    v = str(v or "").strip().lower()
    if v.startswith("đã"):
        return "ok"
    if v.startswith("cần tạo") or "tạo lại" in v:
        return "redo"
    if v.startswith("không dùng"):
        return "off"
    return None


def img_row_fill(ws, row, ncols, status):
    """ver 28: tô cả hàng ảnh: xanh = Đã duyệt, hồng = Cần tạo lại / Cần tạo mới, xám = Không dùng."""
    k = img_status_kind(status)
    f = {"ok": OK_FILL, "redo": BAD_FILL, "off": GREY_FILL}.get(k, PatternFill(fill_type=None))
    for c in range(1, ncols + 1):
        ws.cell(row=row, column=c).fill = f


def status_fill(cell):
    v = str(cell.value or "")
    if v.startswith("Đã"):
        cell.fill = OK_FILL
    elif "tạo lại" in v.lower() or "lỗi" in v.lower() or v.startswith("Cần tạo"):
        cell.fill = BAD_FILL
    elif v:
        cell.fill = PatternFill(fill_type=None)


def open_wb(path):
    if not os.path.exists(path):
        sys.exit(f"Không thấy file: {path}")
    return load_workbook(path)


def need_sheet(wb, name):
    if name not in wb.sheetnames:
        sys.exit(f"File không có tab '{name}'. Các tab hiện có: {wb.sheetnames}")
    return wb[name]


# ---------- lệnh ----------
def cmd_init(a):
    if os.path.exists(a.file):
        sys.exit(f"File đã tồn tại: {a.file}")
    wb = Workbook()
    ws = wb.active
    ws.title = IMG
    ws["A1"] = f"ẢNH THAM CHIẾU — {a.title}"
    ws["A1"].font = Font(name=FONT, size=12, bold=True)
    ws["A2"] = ("Mỗi tập một đoạn. Đoạn của tập sau thêm ở dưới, không chèn vào đoạn cũ. "
                "Trạng thái: Chưa tạo / Đã duyệt / Cần tạo lại.")
    ws["A2"].font = Font(name=FONT, size=9, italic=True)
    set_widths(ws, IMG_W)

    wv = wb.create_sheet(VOI)
    wv["A1"] = f"VOICE THAM CHIẾU — {a.title}"
    wv["A1"].font = Font(name=FONT, size=12, bold=True)
    header_row(wv, 3, VOI_COLS)
    set_widths(wv, VOI_W)
    wv.freeze_panes = "A4"

    wf = wb.create_sheet(FIX)
    wf["A1"] = f"THÔNG TIN CỐ ĐỊNH — {a.title}"
    wf["A1"].font = Font(name=FONT, size=12, bold=True)
    wf["A2"] = ("Luật thế giới, dấu hiệu duy nhất của nhân vật, khối mô tả và dòng Lighting của từng địa điểm "
                "(giống hệt từng chữ ở mọi ảnh và prompt), tọa độ bố cục, ngôn ngữ thoại.")
    wf["A2"].font = Font(name=FONT, size=9, italic=True)
    header_row(wf, 4, FIX_COLS)
    set_widths(wf, FIX_W)
    wf.freeze_panes = "A5"
    for i, v in enumerate(["Dự án", "Thị trường mục tiêu (mặc định)",
                           "Châu Âu và châu Mỹ: nhân vật có ngoại hình và nét mặt của người châu Âu hoặc châu Mỹ "
                           "(gốc và nét cụ thể ghi ở từng nhân vật), trừ khi gói sản xuất ghi khác và người dùng đã xác nhận."]):
        style(wf.cell(row=5, column=i + 1, value=v), bold=(i == 0))

    wl = wb.create_sheet(LOG)
    wl["A1"] = f"NHẬT KÝ — {a.title}"
    wl["A1"].font = Font(name=FONT, size=12, bold=True)
    wl["A2"] = "TÌNH HÌNH HIỆN TẠI (cập nhật mỗi lần giao file; dùng làm đoạn bàn giao sang chat mới)"
    wl["A2"].font = Font(name=FONT, size=10, bold=True)
    for i, k in enumerate(STATUS_KEYS):
        r = 3 + i
        c = wl.cell(row=r, column=1, value=k)
        style(c, bold=True, fill=BAND_FILL)
        wl.merge_cells(start_row=r, start_column=2, end_row=r, end_column=7)
        v = wl.cell(row=r, column=2, value=os.path.basename(a.file) if k == STATUS_KEYS[0] else "")
        style(v)
    wl.cell(row=LOG_HEADER_ROW - 1, column=1, value="NHẬT KÝ THỬ NGHIỆM VÀ SỬA LỖI").font = Font(
        name=FONT, size=10, bold=True)
    header_row(wl, LOG_HEADER_ROW, LOG_COLS)
    set_widths(wl, LOG_W)
    wb.save(a.file)
    print(f"Đã tạo {a.file} với các tab: {wb.sheetnames}")


def next_row(ws, min_row):
    r = ws.max_row + 1
    return max(r, min_row)


def cmd_add_images(a):
    wb = open_wb(a.file)
    ws = need_sheet(wb, IMG)
    rows = load_json(a.json)
    base = f"TẬP {a.episode} — TẠO ẢNH"
    existing = 0
    stt = 0
    for r in range(1, ws.max_row + 1):
        v = ws.cell(row=r, column=1).value
        if isinstance(v, str) and v.startswith(base):
            existing += 1
        if isinstance(v, int):
            stt = max(stt, v)
    title = base if existing == 0 else f"{base} BỔ SUNG {existing}"
    r = next_row(ws, 4)
    if ws.max_row >= 4:
        r = ws.max_row + 2
    band(ws, r, title, len(IMG_COLS))
    header_row(ws, r + 1, IMG_COLS)
    r += 2
    for row in rows:
        stt += 1
        # ver 16: bỏ cột "Dùng cho"; cột "Đính kèm khi tạo" đứng ngay sau Tên asset (khóa dung_cho trong JSON cũ bị bỏ qua)
        vals = [stt, row.get("loai", ""), row.get("ten", ""), row.get("dinh_kem", ""), row.get("prompt", ""),
                row.get("ty_le", "16:9"), row.get("trang_thai", "Chưa tạo"),
                row.get("du_lieu", ""), row.get("ghi_chu", "")]
        for i, v in enumerate(vals, start=1):
            c = ws.cell(row=r, column=i, value=v)
            style(c)
        status_fill(ws.cell(row=r, column=IMG_COLS.index("Trạng thái") + 1))
        img_row_fill(ws, r, len(IMG_COLS), vals[IMG_COLS.index("Trạng thái")])
        ws.row_dimensions[r].height = 160
        r += 1
    ws.freeze_panes = "D4"
    wb.save(a.file)
    print(f"Đã thêm đoạn '{title}' với {len(rows)} ảnh")


def img_col_map(ws, row):
    """Tên cột -> số cột của đoạn ảnh chứa dòng `row` (hàng tiêu đề gần nhất phía trên có STT ở cột 1); đọc được cả file cũ có cột Dùng cho."""
    for r in range(row, 0, -1):
        if ws.cell(row=r, column=1).value == "STT":
            return {ws.cell(row=r, column=c).value: c for c in range(1, ws.max_column + 1) if ws.cell(row=r, column=c).value}
    return {}


def cmd_update_image(a):
    wb = open_wb(a.file)
    ws = need_sheet(wb, IMG)
    target = None
    for r in range(ws.max_row, 0, -1):
        if ws.cell(row=r, column=3).value == a.ten:
            target = r
            break
    if target is None:
        sys.exit(f"Không thấy asset '{a.ten}' trong tab {IMG}")
    cm = img_col_map(ws, target)
    c_st, c_du, c_gc = cm.get("Trạng thái", 7), cm.get("Dữ liệu ghi từ ảnh", 8), cm.get("Ghi chú duyệt / Prompt sửa", 9)
    if a.trang_thai is not None:
        ws.cell(row=target, column=c_st, value=a.trang_thai)
        status_fill(ws.cell(row=target, column=c_st))
        img_row_fill(ws, target, max(cm.values()) if cm else len(IMG_COLS), a.trang_thai)
    if a.du_lieu is not None:
        ws.cell(row=target, column=c_du, value=a.du_lieu)
    if a.ghi_chu is not None:
        ws.cell(row=target, column=c_gc, value=a.ghi_chu)
    wb.save(a.file)
    print(f"Đã cập nhật {a.ten} (dòng {target})")


def recolor_images(ws):
    n = 0
    for r in range(1, ws.max_row + 1):
        if ws.cell(row=r, column=1).value == "STT":
            cm = img_col_map(ws, r)
            c_st, nc = cm.get("Trạng thái", 7), max(cm.values())
            rr = r + 1
            while rr <= ws.max_row and ws.cell(row=rr, column=3).value:
                img_row_fill(ws, rr, nc, ws.cell(row=rr, column=c_st).value)
                n += 1
                rr += 1
    return n


def cmd_recolor_images(a):
    wb = open_wb(a.file)
    n = recolor_images(need_sheet(wb, IMG))
    wb.save(a.file)
    print(f"Đã tô lại {n} hàng ảnh (xanh = Đã duyệt, hồng = Cần tạo lại hoặc mới, xám = Không dùng)")


def cmd_add_voices(a):
    wb = open_wb(a.file)
    ws = need_sheet(wb, VOI)
    rows = load_json(a.json)
    r = next_row(ws, 4)
    for row in rows:
        vals = [row.get("ten_audio", ""), row.get("nhan_vat", ""), row.get("mo_ta", ""),
                row.get("thoai_mau", ""), row.get("tap", ""), row.get("trang_thai", "Chưa tạo"),
                row.get("ghi_chu", "")]
        for i, v in enumerate(vals, start=1):
            style(ws.cell(row=r, column=i, value=v))
        status_fill(ws.cell(row=r, column=6))
        ws.row_dimensions[r].height = 75
        r += 1
    wb.save(a.file)
    print(f"Đã thêm {len(rows)} giọng")


def cmd_set_voice(a):
    wb = open_wb(a.file)
    ws = need_sheet(wb, VOI)
    for r in range(4, ws.max_row + 1):
        if ws.cell(row=r, column=1).value == a.ten:
            ws.cell(row=r, column=6, value=a.trang_thai)
            status_fill(ws.cell(row=r, column=6))
            if a.ghi_chu is not None:
                ws.cell(row=r, column=7, value=a.ghi_chu)
            wb.save(a.file)
            print(f"Đã cập nhật {a.ten}")
            return
    sys.exit(f"Không thấy audio '{a.ten}'")


def cmd_set_fixed(a):
    wb = open_wb(a.file)
    ws = need_sheet(wb, FIX)
    rows = load_json(a.json)
    for row in rows:
        nhom, muc, nd = row.get("nhom", ""), row.get("muc", ""), row.get("noi_dung", "")
        target = None
        for r in range(5, ws.max_row + 1):
            if ws.cell(row=r, column=1).value == nhom and ws.cell(row=r, column=2).value == muc:
                target = r
                break
        if target is None:
            target = next_row(ws, 5)
            style(ws.cell(row=target, column=1, value=nhom), bold=True)
            style(ws.cell(row=target, column=2, value=muc))
        ws.cell(row=target, column=3, value=nd)
        style(ws.cell(row=target, column=3))
        ws.row_dimensions[target].height = min(409, max(30, 15 * (1 + len(str(nd)) // 110)))
    wb.save(a.file)
    print(f"Đã ghi {len(rows)} mục vào {FIX}")


def cmd_set_status(a):
    wb = open_wb(a.file)
    ws = need_sheet(wb, LOG)
    obj = load_json(a.json)
    for i, k in enumerate(STATUS_KEYS):
        if k in obj:
            ws.cell(row=3 + i, column=2, value=obj[k])
    wb.save(a.file)
    print("Đã cập nhật khối tình hình hiện tại")


def cmd_add_log(a):
    wb = open_wb(a.file)
    ws = need_sheet(wb, LOG)
    rows = load_json(a.json)
    r = next_row(ws, LOG_HEADER_ROW + 1)
    n = r - LOG_HEADER_ROW
    for row in rows:
        vals = [row.get("lan", n), row.get("tap", ""), row.get("muc", ""), row.get("ket_qua", ""),
                row.get("loi", ""), row.get("cach_sua", ""), row.get("gia_thuyet", "")]
        for i, v in enumerate(vals, start=1):
            style(ws.cell(row=r, column=i, value=v))
        r += 1
        n += 1
    wb.save(a.file)
    print(f"Đã thêm {len(rows)} dòng nhật ký")


def vid_row_values(clip, r):
    vals = []
    for key in VID_KEYS:
        if key is None:
            vals.append(f"=LEN({get_column_letter(PROMPT_COL)}{r})")
        elif key == "trang_thai":
            vals.append(clip.get(key, "Chưa chạy"))
        elif key == "rui_ro":
            vals.append(clip.get("rui_ro", clip.get("canh_bao", "")))
        else:
            vals.append(clip.get(key, ""))
    return vals


SPEC_TAB = "Đặc tả"


def write_spec(wb, clips):
    """Tab ẩn 'Đặc tả' (ver 17): mỗi clip một dòng, cột A mã clip, cột B JSON đặc tả. kiem_noi_clip.py đọc để so vị trí giữa các clip."""
    import json as _j
    rows = [(c["clip"], c["dac_ta"]) for c in clips if c.get("dac_ta")]
    if not rows:
        return 0
    if SPEC_TAB in wb.sheetnames:
        ws = wb[SPEC_TAB]
    else:
        ws = wb.create_sheet(SPEC_TAB)
        ws["A1"] = "ĐẶC TẢ CLIP (tab ẩn, do sinh_prompt.py ghi; không sửa tay)"
        ws["A1"].font = Font(name=FONT, size=12, bold=True)
        header_row(ws, 3, ["Clip", "Đặc tả (JSON)"])
        set_widths(ws, [10, 120])
    existing = {str(ws.cell(row=r, column=1).value): r for r in range(4, ws.max_row + 1) if ws.cell(row=r, column=1).value}
    for cid, spec in rows:
        txt = _j.dumps(spec, ensure_ascii=False)
        if len(txt) > 32000:
            sys.exit(f"Đặc tả clip {cid} dài {len(txt)} ký tự, vượt giới hạn ô Excel")
        r = existing.get(cid) or (max([3] + list(existing.values())) + 1)
        existing[cid] = r
        ws.cell(row=r, column=1, value=cid)
        ws.cell(row=r, column=2, value=txt)
    ws.sheet_state = "hidden"
    return len(rows)


def cmd_add_video(a):
    wb = open_wb(a.file)
    name = VID(a.episode)
    if name in wb.sheetnames:
        if not a.replace:
            sys.exit(f"Tab '{name}' đã có. Dùng --replace nếu thật sự muốn thay.")
        del wb[name]
    clips = load_json(a.json)
    ws = wb.create_sheet(name)
    ws["A1"] = f"PROMPT VIDEO — TẬP {a.episode}"
    ws["A1"].font = Font(name=FONT, size=12, bold=True)
    ws["A2"] = ("Đính kèm ảnh và audio theo đúng thứ tự cột E, F, G. Prompt ở cột I dán nguyên văn vào Dreamnia. "
                "Giới hạn 15.000 ký tự (cột J: cam khi > 14.500, đỏ khi > 15.000).")
    ws["A2"].font = Font(name=FONT, size=9, italic=True)
    header_row(ws, 3, VID_COLS)
    set_widths(ws, VID_W)
    r = 4
    for clip in clips:
        clip.setdefault("quy_tac", "v18")   # cột Quy tắc
        prompt = clip.get("prompt", "")
        if len(prompt) > 32000:
            sys.exit(f"Prompt clip {clip.get('clip')} dài {len(prompt)} ký tự, vượt giới hạn ô Excel")
        for i, v in enumerate(vid_row_values(clip, r), start=1):
            style(ws.cell(row=r, column=i, value=v))
        ws.cell(row=r, column=LEN_COL).number_format = "#,##0"
        ws.row_dimensions[r].height = 220
        status_fill(ws.cell(row=r, column=VID_COLS.index("Trạng thái") + 1))
        r += 1
    rng = f"{get_column_letter(LEN_COL)}4:{get_column_letter(LEN_COL)}{max(r, 5)}"
    ws.conditional_formatting.add(rng, CellIsRule(operator="greaterThan", formula=["15000"], fill=BAD_FILL))
    ws.conditional_formatting.add(rng, CellIsRule(operator="greaterThan", formula=["14500"], fill=WARN_FILL))
    ws.freeze_panes = "C4"
    n_spec = write_spec(wb, clips)
    wb.save(a.file)
    print(f"Đã tạo tab '{name}' với {len(clips)} clip" + (f", ghi {n_spec} đặc tả vào tab ẩn '{SPEC_TAB}'" if n_spec else "") + ". Chạy recalc để cột Số ký tự có giá trị.")


def cmd_set_clip(a):
    wb = open_wb(a.file)
    ws = need_sheet(wb, VID(a.episode))
    obj = load_json(a.json)
    for r in range(4, ws.max_row + 1):
        if ws.cell(row=r, column=1).value == a.clip:
            for key, val in obj.items():
                if key == "Cảnh báo":
                    key = "Rủi ro còn mở"   # tên cột cũ
                if key in VID_COLS:
                    col = VID_COLS.index(key) + 1
                elif key in VID_KEYS and key is not None:
                    col = VID_KEYS.index(key) + 1
                else:
                    sys.exit(f"Không biết cột '{key}'")
                ws.cell(row=r, column=col, value=val)
                if VID_COLS[col - 1] == "Trạng thái":
                    status_fill(ws.cell(row=r, column=col))
            wb.save(a.file)
            print(f"Đã cập nhật clip {a.clip}")
            return
    sys.exit(f"Không thấy clip '{a.clip}' trong tab {VID(a.episode)}")


# ---------- tab Phiếu vá (ver 14: thay tab "Yêu cầu kịch bản") ----------
# Kịch bản do người dùng đưa (Dreamina viết cả bộ). Video thật thắng kịch bản, nên khi video lệch kịch bản thì các tập sau
# phải được VÁ: phiếu vá liệt kê chỗ lệch và đề xuất đoạn thay để người dùng đưa lại cho phần mềm viết kịch bản hoặc duyệt để dựng theo.
NXT_COLS = ["Mục", "Nội dung", "Nguồn", "Trạng thái"]
NXT_W = [38, 120, 34, 14]
NXT_TITLES = {
    1: "1. Video thật của tập {p} khác kịch bản ở đâu (kèm mã dòng)",
    2: "2. Trạng thái cuối tập {p} theo khung cuối thật",
    3: "3. Tập {m} cần vá: dòng nào bị ảnh hưởng và đề xuất đoạn thay",
    4: "4. Yêu cầu riêng của người dùng",
}
NXT_SRC = {1: "Nhật ký và video thật", 2: "Khung cuối thật của video, không lấy từ prompt", 3: "Claude đề xuất, người dùng duyệt", 4: "Người dùng"}


def nxt_name(m):
    return f"Phiếu vá T{m}"


def nxt_default(k, m):
    if k == 4:
        return "(Không có yêu cầu riêng.)"
    return "CẦN ĐIỀN (Claude điền sau khi xem video của tập trước)"


def cmd_add_next_request(a):
    wb = open_wb(a.file)
    m = a.episode
    name = nxt_name(m)
    if name in wb.sheetnames:
        if not a.replace:
            sys.exit(f"Tab '{name}' đã có; thêm --replace nếu thật sự muốn thay.")
        del wb[name]
    ws = wb.create_sheet(name)
    ws["A1"] = f"PHIẾU VÁ: TẬP {m}"
    ws["A1"].font = Font(name=FONT, size=12, bold=True)
    ws["A2"] = ("Video thật thắng kịch bản. Khối 1 và 2 chỉ 'Đã chốt' sau khi người dùng gửi video và feedback. "
                "Khối 3: chỉ vá dòng bị ảnh hưởng, giữ nguyên thoại gốc nếu không buộc phải đổi.")
    ws["A2"].font = Font(name=FONT, size=9, italic=True)
    header_row(ws, 3, NXT_COLS)
    set_widths(ws, NXT_W)
    given = {}
    if a.json:
        for r in load_json(a.json):
            given[int(r["muc_id"])] = r
    for k in range(1, 5):
        g = given.get(k, {})
        row = 3 + k
        ws.cell(row=row, column=1, value=NXT_TITLES[k].format(p=m - 1, m=m))
        ws.cell(row=row, column=2, value=g.get("noi_dung") or nxt_default(k, m))
        ws.cell(row=row, column=3, value=g.get("nguon") or NXT_SRC[k])
        ws.cell(row=row, column=4, value=g.get("trang_thai") or ("Đã chốt" if k == 4 else "Nháp"))
        for c in range(1, 5):
            style(ws.cell(row=row, column=c), bold=(c == 1))
        status_fill(ws.cell(row=row, column=4))
        ws.row_dimensions[row].height = min(409, max(45, 15 * (1 + len(str(ws.cell(row=row, column=2).value)) // 120)))
    ws.freeze_panes = "A4"
    wb.save(a.file)
    print(f"Đã tạo tab {name} (khối 1 đến 3 ở trạng thái Nháp nếu chưa có dữ liệu)")


def cmd_set_next_request(a):
    wb = open_wb(a.file)
    name = nxt_name(a.episode)
    ws = need_sheet(wb, name)
    if not 1 <= a.muc <= 4:
        sys.exit("--muc phải từ 1 đến 4")
    obj = load_json(a.json)
    row = 3 + a.muc
    if "noi_dung" in obj:
        ws.cell(row=row, column=2, value=obj["noi_dung"])
        ws.row_dimensions[row].height = min(409, max(45, 15 * (1 + len(str(obj["noi_dung"])) // 120)))
    if "nguon" in obj:
        ws.cell(row=row, column=3, value=obj["nguon"])
    if "trang_thai" in obj:
        ws.cell(row=row, column=4, value=obj["trang_thai"])
        status_fill(ws.cell(row=row, column=4))
    wb.save(a.file)
    st = [ws.cell(row=3 + k, column=4).value for k in range(1, 5)]
    print(f"Đã cập nhật khối {a.muc} của {name}; trạng thái các khối 1 đến 4: {st}")


# ---------- nguồn đầu vào, kịch bản tách, chữ trên hình, thuật ngữ, báo cáo ----------
SRC_PREFIX = "Nguồn - "
PARSED, GLOS, TXT, REP = "Kịch bản tách", "Thuật ngữ", "Chữ trên hình", "Báo cáo đầu vào"
PARSED_COLS = ["Tập", "Cảnh", "Mã dòng", "Loại", "Người nói", "Kênh", "Cách nói", "Nội dung", "Nối tiếp"]
PARSED_W = [6, 9, 14, 14, 20, 10, 16, 110, 12]
GLOS_COLS = ["Gốc", "Tên asset hoặc bản dịch EN", "Loại", "Ghi chú"]
GLOS_W = [28, 40, 16, 50]
TXT_COLS = ["Mã", "Tập", "Cảnh", "Mã dòng", "Loại", "Vật mang chữ", "Nội dung nguyên văn", "Chuẩn hóa (sau xác nhận)", "Cờ"]
TXT_W = [9, 6, 9, 12, 16, 26, 70, 56, 40]
REP_COLS = ["STT", "Loại", "Nội dung cần xác nhận", "Mặc định đề xuất", "Trả lời của người dùng", "Trạng thái"]
REP_W = [6, 10, 80, 60, 40, 14]


def cmd_add_source(a):
    wb = open_wb(a.file)
    name = SRC_PREFIX + a.name
    text = open(a.text_file, encoding="utf-8").read()
    if name in wb.sheetnames:
        del wb[name]
    ws = wb.create_sheet(name)
    ws["A1"] = f"NGUỒN NGUYÊN VĂN: {a.name} (dán hoặc đính kèm lúc đầu; không sửa tay)"
    ws["A1"].font = Font(name=FONT, size=11, bold=True)
    ws.column_dimensions["A"].width = 150
    chunk, r, buf = [], 3, []
    size = 0
    for line in text.splitlines():
        if size + len(line) + 1 > 30000 and buf:
            ws.cell(row=r, column=1, value="\n".join(buf)); r += 1; buf, size = [], 0
        buf.append(line); size += len(line) + 1
    if buf:
        ws.cell(row=r, column=1, value="\n".join(buf)); r += 1
    for rr in range(3, r):
        ws.cell(row=rr, column=1).font = Font(name=FONT, size=9)
        ws.cell(row=rr, column=1).alignment = Alignment(wrap_text=True, vertical="top")
    ws.sheet_state = "hidden"
    wb.save(a.file)
    print(f"Đã nhúng {len(text)} ký tự vào tab ẩn '{name}' ({r - 3} ô)")


def cmd_add_parsed(a):
    wb = open_wb(a.file)
    if PARSED in wb.sheetnames:
        del wb[PARSED]
    ws = wb.create_sheet(PARSED)
    ws["A1"] = "KỊCH BẢN TÁCH (doc_kich_ban.py): mã dòng, thoại, thẻ chữ; nguồn so thoại (so_thoai.py)"
    ws["A1"].font = Font(name=FONT, size=11, bold=True)
    header_row(ws, 3, PARSED_COLS)
    set_widths(ws, PARSED_W)
    rows = load_json(a.json)
    for i, rw in enumerate(rows):
        vals = [rw["tap"], rw["canh"], rw["ma"], rw["loai"], rw.get("nguoi_noi", ""), rw.get("kenh", ""), rw.get("cach_noi", ""), rw.get("noi_dung", ""), rw.get("noi_tiep", "")]
        for c, v in enumerate(vals, 1):
            cell = ws.cell(row=4 + i, column=c, value=v)
            cell.font = Font(name=FONT, size=9, bold=(rw["loai"] == "Cảnh"))
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A4"
    ws.sheet_state = "hidden"
    wb.save(a.file)
    print(f"Đã ghi {len(rows)} dòng vào tab ẩn '{PARSED}'")


def cmd_add_onscreen(a):
    wb = open_wb(a.file)
    if TXT in wb.sheetnames:
        if not a.replace:
            sys.exit(f"Tab '{TXT}' đã có; thêm --replace nếu thật sự muốn thay (sẽ mất cột Chuẩn hóa đã điền).")
        del wb[TXT]
    ws = wb.create_sheet(TXT)
    ws["A1"] = "CHỮ TRÊN HÌNH: vẽ đúng nguyên văn trong video (AI vẽ chữ, chữ có thể méo thì sửa ở clip). Cột Chuẩn hóa = bản duyệt dùng cho prompt."
    ws["A1"].font = Font(name=FONT, size=11, bold=True)
    header_row(ws, 3, TXT_COLS)
    set_widths(ws, TXT_W)
    rows = load_json(a.json)
    for i, rw in enumerate(rows):
        vals = [rw["ma"], rw["tap"], rw["canh"], rw["dong"], rw["loai"], rw.get("vat_mang_chu", ""), rw["noi_dung"], rw.get("chuan_hoa", ""), rw.get("co", "")]
        for c, v in enumerate(vals, 1):
            style(ws.cell(row=4 + i, column=c, value=v), bold=(c == 1))
    ws.freeze_panes = "A4"
    wb.save(a.file)
    print(f"Đã ghi {len(rows)} dòng vào tab '{TXT}'")


def cmd_set_glossary(a):
    wb = open_wb(a.file)
    ws = wb[GLOS] if GLOS in wb.sheetnames else None
    if ws is None:
        ws = wb.create_sheet(GLOS)
        ws["A1"] = "THUẬT NGỮ: mỗi thuật ngữ gốc chỉ một cách dịch; đồng thời là tên asset (CamelCase không dấu). Dùng khi dịch hành động sang prompt tiếng Anh."
        ws["A1"].font = Font(name=FONT, size=11, bold=True)
        header_row(ws, 3, GLOS_COLS)
        set_widths(ws, GLOS_W)
        ws.freeze_panes = "A4"
        ws.sheet_state = "hidden"
    n = 0
    for rw in load_json(a.json):
        target = next((r for r in range(4, ws.max_row + 1) if ws.cell(row=r, column=1).value == rw["goc"]), None)
        if target is None:
            target = max(ws.max_row + 1, 4)
        for c, v in enumerate([rw["goc"], rw.get("en", ""), rw.get("loai", ""), rw.get("ghi_chu", "")], 1):
            style(ws.cell(row=target, column=c, value=v))
        n += 1
    wb.save(a.file)
    print(f"Đã ghi {n} thuật ngữ vào tab '{GLOS}'")


def cmd_add_report(a):
    wb = open_wb(a.file)
    if REP in wb.sheetnames:
        if not a.replace:
            sys.exit(f"Tab '{REP}' đã có; thêm --replace nếu thật sự muốn thay.")
        del wb[REP]
    ws = wb.create_sheet(REP)
    ws["A1"] = "BÁO CÁO ĐẦU VÀO: những điều cần người dùng xác nhận trước khi làm ảnh (mỗi mục có mặc định; nói 'mặc định' là áp dụng)"
    ws["A1"].font = Font(name=FONT, size=11, bold=True)
    header_row(ws, 3, REP_COLS)
    set_widths(ws, REP_W)
    rows = load_json(a.json)
    for i, rw in enumerate(rows, 1):
        vals = [i, rw.get("loai", ""), rw["noi_dung"], rw.get("mac_dinh", ""), rw.get("tra_loi", ""), rw.get("trang_thai", "Chờ")]
        for c, v in enumerate(vals, 1):
            style(ws.cell(row=3 + i, column=c, value=v), bold=(c == 1))
        status_fill(ws.cell(row=3 + i, column=6))
        ws.row_dimensions[3 + i].height = min(409, max(30, 15 * (1 + len(str(vals[2])) // 90)))
    ws.freeze_panes = "A4"
    wb.save(a.file)
    print(f"Đã ghi {len(rows)} mục vào tab '{REP}'")


def cmd_set_report(a):
    wb = open_wb(a.file)
    ws = need_sheet(wb, REP)
    for r in range(4, ws.max_row + 1):
        if ws.cell(row=r, column=1).value == a.stt:
            ws.cell(row=r, column=5, value=a.tra_loi)
            ws.cell(row=r, column=6, value=a.trang_thai or "Đã trả lời")
            status_fill(ws.cell(row=r, column=6))
            wb.save(a.file)
            print(f"Đã ghi trả lời mục {a.stt}")
            return
    sys.exit(f"Không thấy mục {a.stt}")


# ---------- Sổ chuẩn ----------
CAN = "Sổ chuẩn"
CAN_COLS = ["Tập", "Mục", "Nội dung chuẩn theo video", "Khác kịch bản gốc", "Đã vá vào tập sau"]
CAN_W = [8, 30, 100, 16, 16]


def ensure_canon(wb):
    if CAN in wb.sheetnames:
        return wb[CAN]
    ws = wb.create_sheet(CAN)
    ws["A1"] = "SỔ CHUẨN (những gì video đã dựng; thắng kịch bản khi mâu thuẫn)"
    ws["A1"].font = Font(name=FONT, size=12, bold=True)
    ws["A2"] = ("Mỗi dòng một điều đã chốt theo video. 'Khác kịch bản gốc' = Có nếu mâu thuẫn với kịch bản đã viết. "
                "'Đã vá vào tập sau' = Chưa cho đến khi chỗ lệch này được vá vào kịch bản các tập sau (Phiếu vá).")
    ws["A2"].font = Font(name=FONT, size=9, italic=True)
    header_row(ws, 3, CAN_COLS)
    set_widths(ws, CAN_W)
    ws.freeze_panes = "A4"
    return ws


def cmd_add_canon(a):
    wb = open_wb(a.file)
    ws = ensure_canon(wb)
    n = 0
    for row in load_json(a.json):
        tap, muc = row.get("tap", ""), row.get("muc", "")
        target = None
        for r in range(4, ws.max_row + 1):
            if str(ws.cell(row=r, column=1).value) == str(tap) and ws.cell(row=r, column=2).value == muc:
                target = r
                break
        if target is None:
            target = ws.max_row + 1 if ws.max_row >= 4 else 4
        vals = [tap, muc, row.get("noi_dung", ""), row.get("khac", "Có"), row.get("da_biet", "Chưa")]
        for c, v in enumerate(vals, 1):
            style(ws.cell(row=target, column=c, value=v), bold=(c == 1))
        ws.row_dimensions[target].height = min(409, max(30, 15 * (1 + len(str(vals[2])) // 100)))
        n += 1
    wb.save(a.file)
    print(f"Đã ghi {n} dòng vào {CAN}")


def cmd_add_presence(a):
    """Ghi dòng 'Hiện diện <Tên>' vào Sổ chuẩn: ai đang trong hay ngoài phòng (skill kịch bản đọc)."""
    import json as _json, tempfile as _tf, os as _os
    st = a.state.upper().replace("À", "A")
    txt = f"{'NGOAI' if st.startswith('NGO') else 'TRONG'}: {a.qua}" + (f" ({a.clip})" if a.clip else "")
    row = [{"tap": str(a.tap), "muc": f"Hiện diện {a.char}" + (f" {a.clip}" if a.clip else ""), "noi_dung": txt, "khac": "Có" if st.startswith("NGO") else "Không"}]
    p = _os.path.join(_tf.mkdtemp(), "p.json")
    with open(p, "w", encoding="utf-8") as f:
        _json.dump(row, f, ensure_ascii=False)
    a.json = p
    cmd_add_canon(a)


def cmd_mark_canon_known(a):
    wb = open_wb(a.file)
    ws = need_sheet(wb, CAN)
    n = 0
    for r in range(4, ws.max_row + 1):
        if ws.cell(row=r, column=1).value is not None and ws.cell(row=r, column=5).value == "Chưa":
            ws.cell(row=r, column=5, value="Rồi")
            n += 1
    wb.save(a.file)
    print(f"Đã đánh dấu {n} dòng Sổ chuẩn là kịch bản đã biết")


SHOW_DEFAULT = ["Ảnh tham chiếu", "Voice tham chiếu"]

# Ver 21: chỉ ba loại tab hiện (Ảnh, Voice, Prompt video của các tập) và trong mỗi tab chỉ các cột người dùng cần xem; cột còn lại ẩn (không xóa).
COLS_SHOW = {
    "Ảnh tham chiếu": ["Tên asset", "Đính kèm khi tạo", "Prompt ảnh (EN)", "Trạng thái", "Ghi chú duyệt / Prompt sửa"],
    "Voice tham chiếu": ["Tên audio", "Nhân vật", "Mô tả giọng", "Câu thoại mẫu", "Trạng thái"],
    "Prompt video": ["Clip", "Thời lượng (s)", "Tham chiếu đính kèm", "Audio đính kèm", "Ảnh đầu", "Prompt (EN)", "Trạng thái", "Kết quả tạo và lỗi"],
}


def hide_columns(wb):
    """Ẩn cột phụ trong tab Ảnh, Voice, Prompt video (khớp tiêu đề theo phần đầu). Trả về {tab: [cột đã ẩn]}."""
    out = {}
    for ws in wb.worksheets:
        key = "Prompt video" if ws.title.startswith("Prompt video") else ws.title
        want = COLS_SHOW.get(key)
        if not want:
            continue
        hdr_row = None
        for r in range(1, 9):
            vals = [str(c.value or "") for c in ws[r]]
            if sum(1 for w in want if any(v.strip() == w or v.strip().startswith(w + " (") for v in vals)) >= 3:
                hdr_row = r
                break
        if hdr_row is None:
            continue
        hidden = []
        for c in ws[hdr_row]:
            if not c.value:
                continue
            hv = str(c.value).strip()
            keep = any(hv == w or hv.startswith(w + " (") for w in want)
            ws.column_dimensions[c.column_letter].hidden = not keep
            if not keep:
                hidden.append(str(c.value))
        out[ws.title] = hidden
    return out


def apply_visibility(wb, extra=None, all_cols=False):
    show = set(SHOW_DEFAULT) | set(extra or [])
    for ws in wb.worksheets:
        ws.sheet_state = "visible" if (ws.title in show or ws.title.startswith("Prompt video")) else "hidden"
    vis = [w.title for w in wb.worksheets if w.sheet_state == "visible"]
    if vis:
        wb.active = wb.sheetnames.index(vis[0])
        for w in wb.worksheets:
            w.sheet_view.tabSelected = (w.title == vis[0])
    if not all_cols:
        hide_columns(wb)
    return vis


def cmd_apply_visibility(a):
    wb = open_wb(a.file)
    vis = apply_visibility(wb, [x.strip() for x in (a.show or "").split(",") if x.strip()], getattr(a, "all_cols", False))
    wb.save(a.file)
    print("Tab hiện:", vis)


FRAME_TAB = "Khung cuối thật"
FRAME_COLS = ["Clip", "Nhân vật", "Trong/Ngoài khung", "Tay trái", "Tay phải", "Vị trí (x,y)", "Tư thế", "Bên khung", "Hướng mặt", "Nền sau lưng", "Ghi chú"]


def cmd_add_frame(a):
    """Ghi khung cuối THẬT của clip (từ video): mỗi nhân vật một dòng. START STATE của clip nối lấy từ đây."""
    wb = open_wb(a.file)
    if FRAME_TAB not in wb.sheetnames:
        ws = wb.create_sheet(FRAME_TAB)
        ws["A1"] = "KHUNG CUỐI THẬT (từ video đã dựng; thắng kịch bản và prompt)"
        ws["A1"].font = Font(name=FONT, size=12, bold=True)
        ws["A2"] = "Mỗi clip, mỗi nhân vật một dòng (khung cuối thật = frame cuối của ĐUÔI tham chiếu nếu clip có đuôi). Trong/Ngoài khung = TRONG hoặc NGOAI. Bên khung = left|center|right; Hướng mặt = hướng nhìn trên khung; Nền sau lưng = tường hay vật phía sau. Tay: tên vật, '-' nếu rỗng, '->Tên' nếu giữ người. Chưa nhìn rõ thì ghi 'CHƯA RÕ'."
        ws["A2"].font = Font(name=FONT, size=9, italic=True)
        header_row(ws, 3, FRAME_COLS)
        set_widths(ws, [10, 12, 18, 22, 22, 14, 36, 14, 14, 30, 50])
        ws.freeze_panes = "A4"
    else:
        ws = wb[FRAME_TAB]
        have = {str(ws.cell(row=3, column=c).value) for c in range(1, ws.max_column + 1)}
        for nm in ("Bên khung", "Hướng mặt", "Nền sau lưng"):
            if nm not in have:
                ws.cell(row=3, column=ws.max_column + 1, value=nm)
    hdr_ = {str(ws.cell(row=3, column=c).value): c for c in range(1, ws.max_column + 1)}
    n = 0
    for row in load_json(a.json):
        target = None
        for r in range(4, ws.max_row + 1):
            if ws.cell(row=r, column=1).value == row["clip"] and ws.cell(row=r, column=2).value == row["nhan_vat"]:
                target = r
        if target is None:
            target = ws.max_row + 1 if ws.max_row >= 4 else 4
        vals = {"Clip": row["clip"], "Nhân vật": row["nhan_vat"], "Trong/Ngoài khung": row.get("khung", "TRONG"), "Tay trái": row.get("tay_trai", "CHƯA RÕ"),
                "Tay phải": row.get("tay_phai", "CHƯA RÕ"), "Vị trí (x,y)": row.get("xy", ""), "Tư thế": row.get("tu_the", ""), "Bên khung": row.get("ben_khung", ""),
                "Hướng mặt": row.get("huong_mat", ""), "Nền sau lưng": row.get("nen", ""), "Ghi chú": row.get("ghi_chu", "")}
        for name_, v in vals.items():
            c = hdr_.get(name_)
            if c:
                style(ws.cell(row=target, column=c, value=v), bold=(name_ in ("Clip", "Nhân vật")))
        n += 1
    wb.save(a.file)
    print(f"Đã ghi {n} dòng vào {FRAME_TAB}")


def cmd_set_stations(a):
    """Ghi trạm máy của một địa điểm vào 'Thông tin cố định' (nhóm 'Trạm máy <Địa điểm>'). Chỉ để tính, không vào prompt."""
    wb = open_wb(a.file)
    if "Thông tin cố định" not in wb.sheetnames:
        ws = wb.create_sheet("Thông tin cố định")
        ws["A1"] = "THÔNG TIN CỐ ĐỊNH"
        ws["A1"].font = Font(name=FONT, size=12, bold=True)
        header_row(ws, 4, ["Nhóm", "Mục", "Giá trị"])
        set_widths(ws, [34, 34, 120])
    ws = wb["Thông tin cố định"]
    n = 0
    for st in load_json(a.json):
        rec = {k: v for k, v in st.items() if k != "ten"}
        grp = f"Trạm máy {a.location}"
        target = None
        for r in range(1, ws.max_row + 1):
            if ws.cell(row=r, column=1).value == grp and ws.cell(row=r, column=2).value == st["ten"]:
                target = r
        if target is None:
            target = ws.max_row + 1
        for c, v in enumerate([grp, st["ten"], json.dumps(rec, ensure_ascii=False)], 1):
            style(ws.cell(row=target, column=c, value=v), bold=(c == 1))
        n += 1
    wb.save(a.file)
    print(f"Đã ghi {n} trạm máy cho {a.location}")


def cmd_add_spec(a):
    """ver 33: ghi bảng spec (SHOT, MATRAN, DIENXUAT, KICHTINH) của một tập vào tab 'Spec T{N}'."""
    import spec_lib as SL
    wb = open_wb(a.file)
    spec = SL.load_spec(a.spec)
    name = "Spec T%d" % a.episode
    if name in wb.sheetnames:
        del wb[name]
    ws = wb.create_sheet(name)
    r = 1
    for tb in ("SHOT", "MATRAN", "DIENXUAT", "KICHTINH", "DIPCHUYEN", "DUONGCAMXUC", "AMTHANH", "TRANGPHUC", "BIMAT", "NOITAP", "NHANVAT_DAOCU", "VATMOC", "PHONG_ANH", "NV_BIBLE", "BIMAT_SERIES"):
        rows = spec.get(tb) or []
        if not rows:
            continue
        cols = list(rows[0].keys())
        band(ws, r, "%s (spec ver 34, internal coordinates, never put in prompts)" % tb, max(len(cols), 4)); r += 1
        header_row(ws, r, cols); r += 1
        for row in rows:
            for i, c in enumerate(cols, start=1):
                v = row.get(c)
                style(ws.cell(row=r, column=i, value=v))
            r += 1
        r += 1
    set_widths(ws, [14] * 24)
    ws.freeze_panes = "A3"
    wb.save(a.file)
    print("Đã ghi tab '%s'" % name)


def cmd_add_ghep(a):
    """ver 33: tab 'Ghép phim': thứ tự clip, đoạn cắt, điểm nối, ghi chú dựng. JSON: [{thu_tu, clip, file_video, cat_dau_s, cat_duoi_s, diem_noi, ghi_chu}]"""
    wb = open_wb(a.file)
    rows = load_json(a.json)
    name = "Assembly"
    if name in wb.sheetnames and not a.replace:
        ws = wb[name]
    else:
        if name in wb.sheetnames:
            del wb[name]
        ws = wb.create_sheet(name)
        header_row(ws, 1, ["Order", "Clip", "Video file", "Trim start (s)", "Trim end (s)", "Cut point", "Edit notes"])
        set_widths(ws, [8, 12, 28, 12, 12, 30, 50])
    r = ws.max_row + 1
    for x in rows:
        for i, k in enumerate(["thu_tu", "clip", "file_video", "cat_dau_s", "cat_duoi_s", "diem_noi", "ghi_chu"], start=1):
            style(ws.cell(row=r, column=i, value=x.get(k)))
        r += 1
    wb.save(a.file)
    print("Đã ghi %d dòng vào tab '%s'" % (len(rows), name))


def cmd_add_context(a):
    """ver 34: ghi gói ngữ cảnh (markdown nhiều bảng) vào tab 'Ngữ cảnh' (mỗi bảng một khối)."""
    import spec_lib as SL
    wb = open_wb(a.file)
    tabs = SL.parse_tables(open(a.md, encoding="utf-8").read())
    name = "Context"
    if name in wb.sheetnames:
        del wb[name]
    ws = wb.create_sheet(name)
    r = 1
    for tb, rows in tabs.items():
        if not rows:
            continue
        cols = list(rows[0].keys())
        band(ws, r, tb, max(len(cols), 4)); r += 1
        header_row(ws, r, cols); r += 1
        for row in rows:
            for i, c in enumerate(cols, start=1):
                style(ws.cell(row=r, column=i, value=row.get(c)))
            r += 1
        r += 1
    set_widths(ws, [22, 40, 40, 40, 30, 30, 30, 30, 30, 30, 30])
    wb.save(a.file)
    print("Đã ghi tab '%s': %d bảng" % (name, len([t for t in tabs if tabs[t]])))


def cmd_add_tab(a):
    """ver 34: tab tự do từ JSON [{cột: giá trị}] (ví dụ 'Lỗi Jenova', 'Nối tập', 'Bí mật')."""
    wb = open_wb(a.file)
    rows = load_json(a.json)
    if a.name in wb.sheetnames:
        if not a.replace:
            ws = wb[a.name]
        else:
            del wb[a.name]
            ws = None
    else:
        ws = None
    cols = list(rows[0].keys())
    if ws is None:
        ws = wb.create_sheet(a.name)
        header_row(ws, 1, cols)
        set_widths(ws, [18] * max(len(cols), 6))
    r = ws.max_row + 1
    for x in rows:
        for i, c in enumerate(cols, start=1):
            style(ws.cell(row=r, column=i, value=x.get(c)))
        r += 1
    wb.save(a.file)
    print("Đã ghi %d dòng vào tab '%s'" % (len(rows), a.name))


def cmd_new_version(a):
    src = a.file
    if not os.path.exists(src):
        sys.exit(f"Không thấy file: {src}")
    d, f = os.path.split(src)
    stem, ext = os.path.splitext(f)
    m = re.match(r"^(.*)_v(\d+)$", stem)
    new_stem = f"{m.group(1)}_v{int(m.group(2)) + 1}" if m else f"{stem}_v2"
    out = os.path.join(a.outdir or d or ".", new_stem + ext)
    shutil.copyfile(src, out)
    wb = load_workbook(out)
    if LOG in wb.sheetnames:
        wb[LOG].cell(row=3, column=2, value=os.path.basename(out))
    apply_visibility(wb)
    wb.save(out)
    print(out)


def cmd_show(a):
    wb = open_wb(a.file)
    print(f"File: {a.file}")
    print(f"Tab: {wb.sheetnames}")
    if IMG in wb.sheetnames:
        ws = wb[IMG]
        counts, sections = {}, []
        for r in range(1, ws.max_row + 1):
            v = ws.cell(row=r, column=1).value
            if isinstance(v, str) and v.startswith("TẬP "):
                sections.append(v)
            if isinstance(v, int):
                st = ws.cell(row=r, column=img_col_map(ws, r).get("Trạng thái", 7)).value or ""
                counts[st] = counts.get(st, 0) + 1
        print(f"Ảnh: đoạn {sections}; theo trạng thái {counts}")
    if VOI in wb.sheetnames:
        ws = wb[VOI]
        print("Giọng:", [(ws.cell(row=r, column=1).value, ws.cell(row=r, column=6).value)
                         for r in range(4, ws.max_row + 1) if ws.cell(row=r, column=1).value])
    if LOG in wb.sheetnames:
        ws = wb[LOG]
        for i, k in enumerate(STATUS_KEYS):
            print(f"  {k}: {ws.cell(row=3 + i, column=2).value}")
    for n in wb.sheetnames:
        if n.startswith("Phiếu vá"):
            ws = wb[n]
            print(f"{n}: trạng thái khối 1 đến 4 = {[ws.cell(row=3 + k, column=4).value for k in range(1, 5)]}")
        if n.startswith(SRC_PREFIX):
            print(f"(nguồn nhúng: {n})")
        if n in (PARSED, GLOS, TXT, REP):
            ws = wb[n]
            print(f"{n}: {max(ws.max_row - 3, 0)} dòng")
    if CAN in wb.sheetnames:
        ws = wb[CAN]
        rows = [r for r in range(4, ws.max_row + 1) if ws.cell(row=r, column=1).value is not None]
        moi = sum(1 for r in rows if ws.cell(row=r, column=5).value == "Chưa")
        print(f"{CAN}: {len(rows)} dòng, {moi} dòng chưa vá vào tập sau")
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import bo_canh_lib as _BL
        _cnt = {n: len(_BL.sheet_rows(wb, n) or []) for n in _BL.TABS if n in wb.sheetnames}
        if _cnt:
            print("Bối cảnh và truy vết (ver 18):", _cnt)
    except Exception:
        pass
    for n in wb.sheetnames:
        if n.startswith("Prompt video"):
            ws = wb[n]
            clips = [ws.cell(row=r, column=1).value for r in range(4, ws.max_row + 1)
                     if ws.cell(row=r, column=1).value]
            lens = [len(str(ws.cell(row=r, column=PROMPT_COL).value or "")) for r in range(4, ws.max_row + 1)
                    if ws.cell(row=r, column=1).value]
            print(f"{n}: clip {clips}; độ dài prompt {lens}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    def add(name, fn, **kw):
        sp = sub.add_parser(name)
        sp.add_argument("file")
        sp.set_defaults(fn=fn)
        return sp

    sp = add("init", cmd_init); sp.add_argument("--title", required=True)
    sp = add("add-images", cmd_add_images); sp.add_argument("--episode", type=int, required=True); sp.add_argument("--json", required=True)
    sp = add("update-image", cmd_update_image); sp.add_argument("--ten", required=True)
    sp.add_argument("--trang-thai"); sp.add_argument("--du-lieu"); sp.add_argument("--ghi-chu")
    sp = add("add-voices", cmd_add_voices); sp.add_argument("--json", required=True)
    sp = add("set-voice", cmd_set_voice); sp.add_argument("--ten", required=True); sp.add_argument("--trang-thai", required=True); sp.add_argument("--ghi-chu")
    sp = add("set-fixed", cmd_set_fixed); sp.add_argument("--json", required=True)
    sp = add("set-status", cmd_set_status); sp.add_argument("--json", required=True)
    sp = add("add-log", cmd_add_log); sp.add_argument("--json", required=True)
    sp = add("add-video", cmd_add_video); sp.add_argument("--episode", type=int, required=True); sp.add_argument("--json", required=True); sp.add_argument("--replace", action="store_true")
    sp = add("set-clip", cmd_set_clip); sp.add_argument("--episode", type=int, required=True); sp.add_argument("--clip", required=True); sp.add_argument("--json", required=True)
    sp = add("add-source", cmd_add_source); sp.add_argument("--name", required=True); sp.add_argument("--text-file", required=True)
    sp = add("add-parsed", cmd_add_parsed); sp.add_argument("--json", required=True)
    sp = add("add-onscreen", cmd_add_onscreen); sp.add_argument("--json", required=True); sp.add_argument("--replace", action="store_true")
    sp = add("set-glossary", cmd_set_glossary); sp.add_argument("--json", required=True)
    sp = add("add-report", cmd_add_report); sp.add_argument("--json", required=True); sp.add_argument("--replace", action="store_true")
    sp = add("set-report", cmd_set_report); sp.add_argument("--stt", type=int, required=True); sp.add_argument("--tra-loi", required=True); sp.add_argument("--trang-thai")
    sp = add("add-next-request", cmd_add_next_request); sp.add_argument("--episode", type=int, required=True); sp.add_argument("--json"); sp.add_argument("--replace", action="store_true")
    sp = add("set-next-request", cmd_set_next_request); sp.add_argument("--episode", type=int, required=True); sp.add_argument("--muc", type=int, required=True); sp.add_argument("--json", required=True)
    sp = add("add-canon", cmd_add_canon); sp.add_argument("--json", required=True)
    sp = add("add-presence", cmd_add_presence); sp.add_argument("--char", required=True); sp.add_argument("--state", required=True, help="TRONG hoặc NGOAI")
    sp.add_argument("--tap", type=int, required=True); sp.add_argument("--clip"); sp.add_argument("--qua", required=True, help="ở đâu, qua cửa nào, cửa đóng hay mở")
    sp = add("apply-visibility", cmd_apply_visibility); sp.add_argument("--show", help="thêm tab hiện, cách nhau dấu phẩy (mặc định chỉ hiện Ảnh, Voice và các tab Prompt video)"); sp.add_argument("--all-cols", action="store_true", help="không ẩn cột phụ")
    sp = add("add-frame", cmd_add_frame); sp.add_argument("--json", required=True)
    sp = add("set-stations", cmd_set_stations); sp.add_argument("--location", required=True); sp.add_argument("--json", required=True)
    add("mark-canon-known", cmd_mark_canon_known)
    sp = add("add-spec", cmd_add_spec); sp.add_argument("--episode", type=int, required=True); sp.add_argument("--spec", required=True)
    sp = add("add-ghep", cmd_add_ghep); sp.add_argument("--json", required=True); sp.add_argument("--replace", action="store_true")
    sp = add("add-context", cmd_add_context); sp.add_argument("--md", required=True)
    sp = add("add-tab", cmd_add_tab); sp.add_argument("--name", required=True); sp.add_argument("--json", required=True); sp.add_argument("--replace", action="store_true")
    sp = add("recolor-images", cmd_recolor_images)
    sp = add("new-version", cmd_new_version); sp.add_argument("--outdir")
    add("show", cmd_show)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
