#!/usr/bin/env python3
"""Tính bố cục một shot trong phòng chữ nhật từ tọa độ.

Quy ước: x tăng về phía Đông, y tăng về phía Bắc, đơn vị mét. Phòng chữ nhật có bốn tường
N (y = n), S (y = s), W (x = w), E (x = e).

Ví dụ:
  python bo_cuc.py --room "N=2.2,S=-6.8,W=-3.5,E=3.5" --cam "2.6,-3.2" --look "1.35,-2.1" \\
      --lens 85 --people "Luca=-1.3,-2.2;Dante=0.2,-2.4;Elena=1.35,-2.1"

In ra:
  - hướng nhìn của máy;
  - mỗi người ở bên TRÁI hay PHẢI trục nhìn, lệch bao nhiêu độ, có nằm trong khung hay không
    (khung 9:16 dọc, sensor 36 x 20.25 mm xoay dọc, nên tiêu cự 85 mm chỉ thấy khoảng 14 độ ngang);
  - TƯỜNG nằm sau chủ thể: tia từ máy qua điểm nhìn kéo dài chạm tường nào, ở đâu, cách góc nào bao xa.
"""
import argparse
import math
import sys


def parse_room(s):
    d = {}
    for part in s.split(","):
        k, v = part.split("=")
        d[k.strip().upper()] = float(v)
    for k in "NSWE":
        if k not in d:
            sys.exit("--room cần đủ N, S, W, E")
    return d


def parse_pt(s):
    x, y = s.split(",")
    return float(x), float(y)


def parse_people(s):
    out = {}
    if not s:
        return out
    for part in s.split(";"):
        if not part.strip():
            continue
        name, pt = part.split("=", 1)
        out[name.strip()] = parse_pt(pt)
    return out


def heading(dx, dy):
    return math.degrees(math.atan2(dy, dx)) % 360


def norm180(a):
    a = (a + 180) % 360 - 180
    return a


def compass(h):
    names = ["E", "NE", "N", "NW", "W", "SW", "S", "SE"]
    return names[int(((h + 22.5) % 360) // 45)]


def hfov_for(lens):
    # khung dọc 9:16: cạnh ngắn của sensor 36 x 20.25 mm nằm ngang
    return math.degrees(2 * math.atan(10.125 / lens))


def background(room, cam, look):
    dx, dy = look[0] - cam[0], look[1] - cam[1]
    d = math.hypot(dx, dy)
    if d == 0:
        return None
    ux, uy = dx / d, dy / d
    cands = []
    if abs(uy) > 1e-9:
        for name, yv in (("N", room["N"]), ("S", room["S"])):
            t = (yv - cam[1]) / uy
            x = cam[0] + t * ux
            if t > d + 1e-9 and room["W"] - 1e-6 <= x <= room["E"] + 1e-6:
                cands.append((t, name, x))
    if abs(ux) > 1e-9:
        for name, xv in (("W", room["W"]), ("E", room["E"])):
            t = (xv - cam[0]) / ux
            y = cam[1] + t * uy
            if t > d + 1e-9 and room["S"] - 1e-6 <= y <= room["N"] + 1e-6:
                cands.append((t, name, y))
    if not cands:
        return None
    t, name, pos = min(cands)
    corners = {
        "N": [("NW", room["W"]), ("NE", room["E"])],
        "S": [("SW", room["W"]), ("SE", room["E"])],
        "W": [("SW", room["S"]), ("NW", room["N"])],
        "E": [("SE", room["S"]), ("NE", room["N"])],
    }[name]
    near = min(corners, key=lambda c: abs(pos - c[1]))
    return name, pos, abs(pos - near[1]), near[0], t


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--room", required=True)
    p.add_argument("--cam", required=True, help="x,y của máy")
    p.add_argument("--look", required=True, help="x,y của điểm máy nhìn vào (thường là chủ thể)")
    p.add_argument("--lens", type=float, default=24.0, help="tiêu cự tương đương (mm), mặc định 24")
    p.add_argument("--people", default="", help='"Ten=x,y;Ten2=x,y"')
    p.add_argument("--face", default="", help='hướng mặt từng người, "Ten=N;Ten2=S" (N,NE,E,SE,S,SW,W,NW) hoặc độ (0 = Đông, 90 = Bắc); in bên khung hình của tay TRÁI và tay PHẢI theo thân người')
    # cho phép giá trị bắt đầu bằng dấu trừ (ví dụ --look "-0.7,-2.3")
    argv, i = [], 1
    raw = sys.argv
    while i < len(raw):
        tok = raw[i]
        if tok in ("--room", "--cam", "--look", "--people", "--face") and i + 1 < len(raw) and raw[i + 1].startswith("-"):
            argv.append(tok + "=" + raw[i + 1])
            i += 2
        else:
            argv.append(tok)
            i += 1
    a = p.parse_args(argv)

    room = parse_room(a.room)
    cam, look = parse_pt(a.cam), parse_pt(a.look)
    people = parse_people(a.people)
    if not (room["W"] <= cam[0] <= room["E"] and room["S"] <= cam[1] <= room["N"]):
        print("CẢNH BÁO: máy nằm ngoài phòng")

    view = heading(look[0] - cam[0], look[1] - cam[1])
    fov = hfov_for(a.lens)
    print(f"Máy ({cam[0]}, {cam[1]}) nhìn về {compass(view)} (hướng {view:.0f}°), tiêu cự {a.lens:g} mm, "
          f"khung ngang khoảng {fov:.0f}°")
    rows = []
    for name, pt in people.items():
        dx, dy = pt[0] - cam[0], pt[1] - cam[1]
        off = norm180(heading(dx, dy) - view)
        dist = math.hypot(dx, dy)
        side = "giữa" if abs(off) < 3 else ("TRÁI" if off > 0 else "PHẢI")
        inside = abs(off) <= fov / 2
        rows.append((off, name, side, dist, inside))
    for off, name, side, dist, inside in sorted(rows, reverse=True):
        print(f"  {name:10s} {side:5s} lệch {abs(off):5.1f}°  cách máy {dist:4.1f} m  "
              f"{'TRONG khung' if inside else 'NGOÀI khung'}")
    if rows:
        order = [n for _, n, _, _, ins in sorted(rows, reverse=True) if ins]
        print("  Thứ tự trái đến phải (người trong khung): " + (", ".join(order) if order else "không có"))
    if a.face:
        dirs = {"E": 0, "NE": 45, "N": 90, "NW": 135, "W": 180, "SW": 225, "S": 270, "SE": 315}
        ux, uy = math.cos(math.radians(view)), math.sin(math.radians(view))
        rx, ry = uy, -ux                        # vector "phải màn hình" trong hệ bản đồ
        print("Bên khung hình của tay (theo thân người):")
        for part in a.face.split(";"):
            if "=" not in part:
                continue
            nm, d = part.split("=", 1)
            nm, d = nm.strip(), d.strip().upper()
            ang = dirs[d] if d in dirs else float(d)
            fx, fy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            lx, ly = -fy, fx                    # vector tay trái của người (xoay mặt +90 độ)
            sc = lx * rx + ly * ry                  # thành phần ngang màn hình của tay trái
            dz = lx * ux + ly * uy                  # thành phần theo hướng nhìn (dương = xa máy)
            if abs(sc) < 0.4:                       # nhìn ngang hông: tay nằm theo chiều sâu
                near_left = dz < 0
                print(f"  {nm:10s} hướng mặt {compass(ang % 360)}: NGANG HÔNG so với máy; tay {'TRÁI' if near_left else 'PHẢI'} ở GẦN máy (thấy rõ), tay {'PHẢI' if near_left else 'TRÁI'} ở XA máy (bị thân che một phần)")
            else:
                left_on_right = sc > 0
                print(f"  {nm:10s} hướng mặt {compass(ang % 360)}: tay TRÁI ở bên {'PHẢI' if left_on_right else 'TRÁI'} màn hình, tay PHẢI ở bên {'TRÁI' if left_on_right else 'PHẢI'} màn hình")
    bg = background(room, cam, look)
    if bg:
        name, pos, dist, corner, t = bg
        axis = "y" if name in "WE" else "x"
        print(f"Nền sau chủ thể: tường {name} tại {axis} = {pos:.2f}, cách góc {corner} {dist:.2f} m "
              f"(tia dài {t:.1f} m)")
    else:
        print("Nền sau chủ thể: không tính được")


if __name__ == "__main__":
    main()
