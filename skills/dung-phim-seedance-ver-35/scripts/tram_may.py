# -*- coding: utf-8 -*-
"""Trạm máy: bảng trạm của từng địa điểm nằm trong tab 'Thông tin cố định' (nhóm 'Trạm máy <Địa điểm>'),
chỉ dùng để TÍNH (trái phải, thẳng hàng, tay nào gần máy) và để dựng chọn trạm. Hướng máy KHÔNG BAO GIỜ đưa vào prompt.
  python tram_may.py --xlsx FILE --list
  python tram_may.py --xlsx FILE --station SanhChinhTrai --people "Nora=0,-0.3:N;Damian=0,0.1:S"
Mỗi người: Tên=x,y:hướng mặt (N, NE, E, SE, S, SW, W, NW hoặc độ, 0 = Đông, 90 = Bắc). In bên của khung (screen-left|center|right),
độ lệch, trong hay ngoài khung (tiêu cự 28 mm), bên khung của tay TRÁI và tay PHẢI (hoặc tay nào gần máy khi nhìn ngang hông),
và cặp người thẳng hàng với máy (che nhau).
Giá trị mỗi trạm (JSON): {"cam":[x,y], "look":[x,y], "cao":"mắt|thấp|cao", "mo_ta":"mô tả tiếng Anh CHỈ nội dung nhìn thấy trong ảnh, không hướng máy"}.
"""
import argparse, json, math, re, sys

DIRS = {"E": 0, "NE": 45, "N": 90, "NW": 135, "W": 180, "SW": 225, "S": 270, "SE": 315}
GROUP = "Trạm máy "


def load_stations(xlsx):
    try:
        from openpyxl import load_workbook
        wb = load_workbook(xlsx)
    except Exception:
        return {}
    return load_stations_wb(wb)


def load_stations_wb(wb):
    out = {}
    if "Thông tin cố định" not in wb.sheetnames:
        return out
    ws = wb["Thông tin cố định"]
    for r in range(1, ws.max_row + 1):
        g, m, v = ws.cell(row=r, column=1).value, ws.cell(row=r, column=2).value, ws.cell(row=r, column=3).value
        if g and str(g).startswith(GROUP) and m and v:
            try:
                rec = json.loads(v)
            except ValueError:
                continue
            rec["dia_diem"] = str(g)[len(GROUP):].strip()
            out[str(m).strip()] = rec
    return out


def heading(dx, dy):
    return math.degrees(math.atan2(dy, dx)) % 360


def norm180(a):
    return (a + 180) % 360 - 180


def hfov(lens):
    return math.degrees(2 * math.atan(10.125 / lens))


def face_deg(f):
    f = str(f).strip().upper()
    return DIRS[f] if f in DIRS else float(f)


def screen_info(rec, xy, facing=None, lens=28.0):
    cam, look = rec["cam"], rec["look"]
    view = heading(look[0] - cam[0], look[1] - cam[1])
    dx, dy = xy[0] - cam[0], xy[1] - cam[1]
    off = norm180(heading(dx, dy) - view)                 # dương = bên TRÁI màn hình
    side = "center" if abs(off) < 3 else ("left" if off > 0 else "right")
    info = {"off": off, "screen": side, "inside": abs(off) <= hfov(lens) / 2, "dist": math.hypot(dx, dy), "hands": None}
    if facing is not None:
        ux, uy = math.cos(math.radians(view)), math.sin(math.radians(view))
        rx, ry = uy, -ux
        fx, fy = math.cos(math.radians(face_deg(facing))), math.sin(math.radians(face_deg(facing)))
        lx, ly = -fy, fx
        sc, dz = lx * rx + ly * ry, lx * ux + ly * uy
        if abs(sc) < 0.4:
            info["hands"] = {"profile": True, "near": "LEFT" if dz < 0 else "RIGHT"}
        else:
            info["hands"] = {"profile": False, "LEFT": "right" if sc > 0 else "left", "RIGHT": "left" if sc > 0 else "right"}
    return info


def aligned_pairs(rec, pts, thr_m=0.25):
    """Cặp người thẳng hàng với máy: khoảng cách NGANG giữa hai người (mét, vuông góc với trục nhìn) nhỏ hơn thr_m,
    nên người gần máy che người xa. Hai người đứng cạnh nhau (nhìn ngang hông) cách nhau 0,4 m vẫn không bị coi là che nhau."""
    out = []
    names = list(pts)
    infos = {n: screen_info(rec, pts[n]) for n in names}
    lat = {n: infos[n]["dist"] * math.sin(math.radians(infos[n]["off"])) for n in names}
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            if abs(lat[names[i]] - lat[names[j]]) < thr_m:
                out.append((names[i], names[j]))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--xlsx", required=True)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--station")
    ap.add_argument("--people", default="")
    ap.add_argument("--lens", type=float, default=28.0)
    a = ap.parse_args()
    st = load_stations(a.xlsx)
    if a.list or not a.station:
        for n, r in st.items():
            print(f"{n}: {r['dia_diem']} | máy {r['cam']} nhìn {r['look']} | {r.get('cao','mắt')} | {r.get('mo_ta','')[:80]}")
        return
    rec = st[a.station]
    pts, face = {}, {}
    for part in a.people.split(";"):
        if "=" not in part:
            continue
        n, rest = part.split("=", 1)
        xy, _, f = rest.partition(":")
        x, y = xy.split(",")
        pts[n.strip()] = (float(x), float(y))
        if f:
            face[n.strip()] = f
    for n, p in pts.items():
        i = screen_info(rec, p, face.get(n), a.lens)
        h = ""
        if i["hands"]:
            h = (f" | NGANG HÔNG: tay {i['hands']['near']} gần máy" if i["hands"]["profile"] else f" | tay TRÁI ở screen-{i['hands']['LEFT']}, tay PHẢI ở screen-{i['hands']['RIGHT']}")
        print(f"  {n:10s} screen-{i['screen']:6s} lệch {abs(i['off']):5.1f}° cách {i['dist']:4.1f} m {'TRONG' if i['inside'] else 'NGOÀI'} khung{h}")
    for x, y in aligned_pairs(rec, pts):
        print(f"  CẢNH BÁO: {x} và {y} thẳng hàng với máy (che nhau); chọn trạm khác, hoặc đổi tư thế (một người quỳ hay ngồi thì che ít hơn)")


if __name__ == "__main__":
    main()
