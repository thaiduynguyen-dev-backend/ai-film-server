#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm bối cảnh (ver 18, chỉ ERROR hoặc ĐẠT). Đọc tab Sổ bối cảnh, Sổ đồ vật, Sổ hành động, Prompt video và tab ẩn Đặc tả.

Dùng:
  python kiem_bo_canh.py --xlsx phim.xlsx [--tab "Prompt video T1"] [--clip T1C01]

Mã:
  B01  cảnh chưa gán biến thể; clip không đính kèm ảnh bối cảnh; ảnh thuộc biến thể không dùng cho cảnh đó; ảnh của hai biến thể lẫn
       trong một clip; biến thể chưa "Đã duyệt" ảnh.
  B02  hành động cần hình học (Sổ hành động, cột Cần hình học {"obj","side"}) mà vật không có mặt tiếp cận đó trong Sổ đồ vật, hoặc vật chưa có trong sổ.
  B03  người trong Đặc tả (có xy) đứng trong vùng cấm của biến thể, hoặc đứng ở mặt không tiếp cận của vật gần đó (cách hộp vật dưới 1,2 m).
  B04  vật "Duy nhất" có câu trong prompt nhắc vật cùng từ khóa vị trí cấm mà không có từ khóa vị trí đúng (vật bị đặt sai chỗ hoặc nhân đôi).
  B05  dòng Lighting của biến thể không nằm nguyên văn trong prompt; biến thể thiếu Lighting.
  B06  hai clip liền nhau cùng cảnh khác biến thể mà biến thể sau không khai "Chuyển từ" đúng biến thể trước, hoặc từ khóa sự kiện chuyển
       không có trong prompt của hai clip đó.
  B07  trạng thái cuối clip trước của một vật (Sổ đồ vật, Trạng thái theo clip) khác trạng thái đầu clip sau (hai clip liền nhau cùng cảnh).
Công cụ chỉ kiểm khớp với SỔ. Sổ có đúng ý kịch bản hay không do Claude (Phản biện) và người dùng duyệt; mô hình video có làm đúng prompt hay không
chỉ biết khi xem video (Phiếu đối chiếu). B03 dùng tọa độ của đặc tả: nó bắt đặc tả tự mâu thuẫn, KHÔNG bắt được chuyện mô hình tự đổi chỗ.
Thoát mã 1 nếu có ERROR.
"""
import argparse, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from openpyxl import load_workbook
import bo_canh_lib as L

VIEWS = ["Master", "Cua", "Trai", "Phai", "Tren", "San", "Sau", "Goc", "GocDoi"]
SEATED = re.compile(r"(?i)\b(sit|sits|seated|sitting|lying|lies|kneel|kneeling|crouch|leaning|leans|bent|bending|perched)\b")
NEAR = 1.2


def scenes_of(v):
    return {x.strip() for x in re.split(r"[;,]", v.get("canh", "")) if x.strip()}


def variant_of_image(name, variants):
    for v in variants:
        pre = v["tien_to"]
        if pre and name.startswith(pre) and name[len(pre):] in VIEWS:
            return v
    return None


def clip_variants(clip, variants):
    """Biến thể (theo ảnh đính kèm) của clip: danh sách duy nhất, giữ thứ tự."""
    out = []
    for n in clip["refs"]:
        v = variant_of_image(n, variants)
        if v and v not in out:
            out.append(v)
    return out


def sentences(text):
    return [s for s in re.split(r"(?<=[.;\n])\s+", text) if s.strip()]


def box_of(o):
    try:
        x0, y0, x1, y1 = [float(t) for t in o["hop"].split(",")]
        return min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)
    except Exception:
        return None


def side_of(pt, b):
    """Mặt (W/E/N/S) của hộp b mà điểm pt đang đứng; None nếu trong hộp; (side, khoảng cách)."""
    x, y = pt
    x0, y0, x1, y1 = b
    dx = x0 - x if x < x0 else (x - x1 if x > x1 else 0.0)
    dy = y0 - y if y < y0 else (y - y1 if y > y1 else 0.0)
    if dx == 0 and dy == 0:
        return None, 0.0
    if dx >= dy:
        return ("W" if x < x0 else "E"), dx if dy == 0 else (dx * dx + dy * dy) ** 0.5
    return ("S" if y < y0 else "N"), dy if dx == 0 else (dx * dx + dy * dy) ** 0.5


def check(wb, tab=None, only=None):
    errs = []
    variants = L.sheet_rows(wb, "Sổ bối cảnh")
    if variants is None:
        return ["B01 chưa có tab 'Sổ bối cảnh' (làm Bước 1.5, xem references/bo-canh.md)"], 0
    objects = L.sheet_rows(wb, "Sổ đồ vật") or []
    beats = L.sheet_rows(wb, "Sổ hành động") or []
    clips = [c for c in L.video_clips(wb)]
    spec = L.specs(wb)
    scoped = [c for c in clips if (not tab or c["tab"] == tab) and (not only or c["clip"] == only)]
    byid = {o["id"]: o for o in objects}

    # B02 (độc lập với clip)
    for b in beats:
        g = L.jparse(b["hinh_hoc"])
        if not g:
            continue
        for item in (g if isinstance(g, list) else [g]):
            o = byid.get(item.get("obj", ""))
            if not o:
                errs.append(f"B02 {b['ma']}: vật '{item.get('obj')}' chưa có trong Sổ đồ vật")
                continue
            sides = [s.strip() for s in re.split(r"[,; ]+", str(item.get("side", ""))) if s.strip()]
            ok = set(re.findall(r"[WENS]", o["mat"].upper()))
            bad = [s for s in sides if s.upper() not in ok]
            if bad:
                errs.append(f"B02 {b['ma']} ({b['dong']}): kịch bản cần người ở mặt {bad} của {o['id']} nhưng sổ chỉ cho mặt {sorted(ok) or 'không mặt nào'}; "
                            f"tách biến thể bố cục mới (ví dụ bàn kéo ra giữa phòng) hoặc ghi Điểm mơ hồ")

    # B08 (ver 24): cửa có sự kiện phải có chiều mở và ảnh phía sau cửa đã duyệt
    assets = L.image_assets(wb)
    _spf = L.specs(wb)
    for cid, ds in sorted(L.door_events(wb).items()):
        if _spf.get(cid, {}).get('frozen'):   # ver 25: clip đã chạy và duyệt
            continue
        if tab or only:
            if only and cid != only:
                continue
        for d in sorted(ds):
            o = byid[d]
            if o.get("chieu_mo") not in ("vào trong", "ra ngoài"):
                errs.append(f"B08 {cid} cửa {d}: cột 'Chiều mở cửa' phải là 'vào trong' hoặc 'ra ngoài' (đang '{o.get('chieu_mo') or 'trống'}')")
            a = o.get("anh_sau_cua")
            if not a:
                errs.append(f"B08 {cid} cửa {d}: cảnh có cửa mở hoặc người đi qua nhưng chưa có 'Ảnh phía sau cửa'; thêm ảnh {{Địa điểm}}Ngoai{{TênCửa}} (anh-dia-diem.md mục cửa)")
            elif a not in assets:
                errs.append(f"B08 {cid} cửa {d}: ảnh phía sau cửa '{a}' chưa có trong tab Ảnh tham chiếu")
            elif assets[a] != "Đã duyệt":
                errs.append(f"B08 {cid} cửa {d}: ảnh phía sau cửa '{a}' chưa duyệt (trạng thái '{assets[a] or 'trống'}')")

    # theo clip
    cv = {}
    for c in scoped:
        scene = c["canh"]
        vs = clip_variants(c, variants)
        allowed = [v for v in variants if scene in scenes_of(v)]
        cv[c["clip"]] = vs[0] if len(vs) == 1 else None
        if scene and not allowed:
            errs.append(f"{c['clip']} B01 cảnh {scene} chưa gán biến thể nào trong Sổ bối cảnh")
            continue
        if not vs:
            errs.append(f"{c['clip']} B01 không đính kèm ảnh bối cảnh nào thuộc Sổ bối cảnh (tên ảnh phải là <Tiền tố ảnh> + {'/'.join(VIEWS)})")
            continue
        if len(vs) > 1:
            errs.append(f"{c['clip']} B01 lẫn ảnh của {len(vs)} biến thể: {[v['ma'] for v in vs]}")
            continue
        v = vs[0]
        if allowed and v not in allowed:
            errs.append(f"{c['clip']} B01 dùng ảnh của biến thể {v['ma']} nhưng cảnh {scene} chỉ được dùng {[a['ma'] for a in allowed]}")
        if v["anh_duyet"] != "Đã duyệt":
            errs.append(f"{c['clip']} B01 biến thể {v['ma']} chưa 'Đã duyệt' ảnh")
        light = L.norm_ws(v["lighting"])
        if not light:
            errs.append(f"{c['clip']} B05 biến thể {v['ma']} chưa có dòng Lighting")
        elif light not in L.norm_ws(c["prompt"]):
            errs.append(f"{c['clip']} B05 prompt không chứa nguyên văn dòng Lighting của {v['ma']}")
        # B04
        for o in objects:
            if o["duy_nhat"] not in ("Có", "Co", "Yes") or not o["vi_tri_cam"]:
                continue
            if o["bien_the"] and o["bien_the"] != v["ma"]:
                continue
            kws, cam, dung = L.split_kw(o["kw"]), L.split_kw(o["vi_tri_cam"]), L.split_kw(o["vi_tri_dung"])
            for s in sentences(c["prompt"]):
                if L.has_kw(s, kws) and L.has_kw(s, cam) and not L.has_kw(s, dung):
                    errs.append(f"{c['clip']} B04 {o['id']} (vật duy nhất) bị đặt sai chỗ: \"{L.norm_ws(s)[:110]}...\" có từ khóa vị trí cấm {cam} và không có {dung}")
                    break
        # B03
        sp = spec.get(c["clip"])
        if sp:
            vung = L.jparse(v["vung_cam"], []) or []
            for sh in sp.get("shots", []):
                items = sh.get("in", [])
                if not isinstance(items, list):
                    continue
                for it in items:
                    p = it.get("person") if isinstance(it, dict) else None
                    if not p or not p.get("xy"):
                        continue
                    pt = tuple(p["xy"])
                    for rect in vung:
                        x0, y0, x1, y1 = rect[:4]
                        if min(x0, x1) <= pt[0] <= max(x0, x1) and min(y0, y1) <= pt[1] <= max(y0, y1):
                            errs.append(f"{c['clip']} B03 shot {sh.get('n')}: {p['name']} đứng trong vùng cấm ({rect[4] if len(rect) > 4 else rect})")
                    for o in objects:
                        if o["bien_the"] and o["bien_the"] != v["ma"]:
                            continue
                        b = box_of(o)
                        if not b or not o["mat"]:
                            continue
                        side, d = side_of(pt, b)
                        ok = set(re.findall(r"[WENS]", o["mat"].upper()))
                        if side is None:
                            if not SEATED.search(p.get("pose", "")) and o["loai"] == "CO_DINH":
                                errs.append(f"{c['clip']} B03 shot {sh.get('n')}: {p['name']} đứng trong hộp của {o['id']}")
                        elif d <= NEAR and side not in ok:
                            errs.append(f"{c['clip']} B03 shot {sh.get('n')}: {p['name']} ở mặt {side} của {o['id']} (cách {d:.1f} m) nhưng sổ chỉ cho mặt {sorted(ok)}")

    # B06, B07 theo cặp clip liền nhau cùng cảnh (trong phạm vi tất cả clip, kết quả chỉ báo cho clip thuộc phạm vi)
    full = sorted(clips, key=lambda c: L.clip_order(c["clip"]))
    names = {c["clip"] for c in scoped}
    for a, b in zip(full, full[1:]):
        if a["canh"] != b["canh"] or (b["clip"] not in names and a["clip"] not in names):
            continue
        va, vb = clip_variants(a, variants), clip_variants(b, variants)
        if len(va) == 1 and len(vb) == 1 and va[0] is not vb[0]:
            v2, v1 = vb[0], va[0]
            if v2["chuyen_tu"] != v1["ma"]:
                errs.append(f"{b['clip']} B06 đổi biến thể {v1['ma']} sang {v2['ma']} giữa {a['clip']} và {b['clip']} mà Sổ bối cảnh không khai 'Chuyển từ' = {v1['ma']}")
            else:
                kws = L.split_kw(v2["kw_chuyen"])
                if not kws:
                    errs.append(f"{b['clip']} B06 biến thể {v2['ma']} chưa có từ khóa sự kiện chuyển")
                elif not (L.has_kw(a["prompt"], kws) or L.has_kw(b["prompt"], kws)):
                    errs.append(f"{b['clip']} B06 không clip nào trong {a['clip']}, {b['clip']} diễn sự kiện chuyển {kws}")
        for o in objects:
            st = L.jparse(o["trang_thai"], {}) or {}
            if a["clip"] in st and b["clip"] in st:
                e, s = L.norm_ws(st[a["clip"]].get("end", "")), L.norm_ws(st[b["clip"]].get("start", ""))
                if e and s and e.lower() != s.lower():
                    errs.append(f"{b['clip']} B07 {o['id']}: cuối {a['clip']} là \"{e}\" nhưng đầu {b['clip']} là \"{s}\"")
    return errs, len(scoped)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--xlsx", required=True)
    ap.add_argument("--tab")
    ap.add_argument("--clip")
    a = ap.parse_args()
    wb = load_workbook(a.xlsx, read_only=False)
    errs, n = check(wb, a.tab, a.clip)
    for e in errs:
        print("ERROR", e)
    print(f"Kiểm bối cảnh: {n} clip, " + (f"{len(errs)} ERROR" if errs else "ĐẠT"))
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
