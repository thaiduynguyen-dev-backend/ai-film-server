# -*- coding: utf-8 -*-
"""Kiểm tab Ảnh tham chiếu (ver 28). Chỉ ERROR hoặc ĐẠT.
  A01  prompt ảnh Nhân vật không chứa vật tháo được: từ khóa EN của mọi dòng Sổ đồ vật loại DAO_CU hoặc DI_DONG
       (găng, áo khoác, mũ, nhẫn...); vật đó phải là đạo cụ riêng, không nằm trong ảnh nhân vật.
  A02  màu cả hàng đúng trạng thái: Đã duyệt = xanh C6EFCE, Cần tạo lại hoặc Cần tạo mới = hồng FFC7CE, Không dùng = xám D9D9D9.
  A03  mọi vật loại DI_DONG trong Sổ đồ vật có hàng ảnh (tên asset trùng id) trong tab Ảnh.
Dùng:  python kiem_anh.py --xlsx phim.xlsx
"""
import argparse, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
EXPECT = {"ok": "C6EFCE", "redo": "FFC7CE", "off": "D9D9D9"}


def kind(v):
    v = str(v or "").strip().lower()
    if v.startswith("đã"):
        return "ok"
    if v.startswith("cần tạo") or "tạo lại" in v:
        return "redo"
    if v.startswith("không dùng"):
        return "off"
    return None


def costume_part(prompt):
    """Chỉ đoạn THE PERSON / COSTUME, bỏ câu 'Nothing else is worn or held: no ring, ...' (liệt kê phủ định)."""
    out = []
    for ln in prompt.splitlines():
        ln2 = re.sub(r"(?i)\bno ring.*$|Nothing else is worn or held.*$", "", ln)
        out.append(ln2)
    return "\n".join(out)


def check(wb):
    import bo_canh_lib as L
    E = []
    if "Ảnh tham chiếu" not in wb.sheetnames:
        return E
    ws = wb["Ảnh tham chiếu"]
    objs = [o for o in (L.sheet_rows(wb, "Sổ đồ vật") or []) if str(o.get("loai", "")) in ("DAO_CU", "DI_DONG")]
    names, hdr = {}, None
    for r in range(1, ws.max_row + 1):
        v = ws.cell(r, 1).value
        if v == "STT":
            hdr = {ws.cell(r, c).value: c for c in range(1, ws.max_column + 1) if ws.cell(r, c).value}
            continue
        ten = ws.cell(r, 3).value
        if not hdr or not ten or v is None or ws.cell(r, 2).value is None:
            continue
        loai = str(ws.cell(r, 2).value)
        st = ws.cell(r, hdr.get("Trạng thái", 7)).value
        names[str(ten)] = st
        prompt = str(ws.cell(r, hdr.get("Prompt ảnh (EN)", 5)).value or "")
        if loai == "Nhân vật" and not str(st or "").startswith("Không dùng"):
            body = costume_part(prompt).lower()
            for o in objs:
                for k in [x.strip().lower() for x in str(o.get("kw", "")).split("|") if x.strip()]:
                    if re.search(r"(?<![a-z])" + re.escape(k), body):
                        E.append(("A01", f"ảnh nhân vật {ten}: prompt có '{k}' ({o['id']}) là vật tháo được hoặc đạo cụ, phải có ảnh riêng và không nằm trong ảnh nhân vật"))
                        break
        k = kind(st)
        if k:
            nc = max(hdr.values())
            for c in range(1, nc + 1):
                rgb = str(ws.cell(r, c).fill.fgColor.rgb or "")[-6:] if ws.cell(r, c).fill.fill_type else ""
                if rgb != EXPECT[k]:
                    E.append(("A02", f"{ten} (dòng {r}): trạng thái '{st}' cần tô cả hàng màu {EXPECT[k]}; chạy xlsx_tools.py recolor-images"))
                    break
    for o in L.sheet_rows(wb, "Sổ đồ vật") or []:
        if str(o.get("loai", "")) == "DI_DONG" and o["id"] not in names:
            E.append(("A03", f"{o['id']} (DI_DONG) chưa có hàng ảnh trong tab Ảnh tham chiếu"))
    return E


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--xlsx", required=True)
    a = ap.parse_args()
    from openpyxl import load_workbook
    E = check(load_workbook(a.xlsx))
    for code, msg in E:
        print(f"[ERROR] {code} {msg}")
    print("=> " + ("ĐẠT" if not E else f"{len(E)} lỗi"))
    sys.exit(1 if E else 0)


if __name__ == "__main__":
    main()
