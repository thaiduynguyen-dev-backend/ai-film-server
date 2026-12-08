# -*- coding: utf-8 -*-
"""Thư viện spec ver 33: đọc bảng markdown, hình học camera, trạng thái kế thừa.
Quy ước tọa độ (nội bộ, KHÔNG đưa vào prompt gửi Dreamnia), đơn vị mét:
  gốc ở góc giữa tường cửa và tường cửa sổ; x tăng từ tường cửa sổ sang tường giá sách;
  y tăng từ tường cửa sang tường lò sưởi; z là độ cao từ sàn.
  Hướng (bearing) tính độ từ +y (nhìn về tường lò sưởi) quay sang +x: 0 = nhìn lò sưởi, 90 = nhìn tường giá sách,
  180 = nhìn tường cửa, 270 = nhìn tường cửa sổ. (Chỉ là hệ tọa độ tính toán; tên tường theo từng phòng ở bảng VATMOC.)
Camera dọc 9:16, cảm biến full-frame: cạnh ngắn 24 mm (ngang), cạnh dài 36 mm (dọc).
"""
import json, math, re, sys

SENSOR_W, SENSOR_H = 24.0, 36.0
COMPASS = re.compile(r"\b(north|south|east|west|northern|southern|eastern|western|north-west|north-east|south-west|south-east)\b", re.I)


def num(s):
    if s is None:
        return None
    t = str(s).strip()
    if t == "" or t == "-":
        return None
    try:
        v = float(t)
        return int(v) if v == int(v) and "." not in t else v
    except ValueError:
        return t


def parse_tables(text):
    """## TÊN_BẢNG rồi bảng pipe -> {TÊN: [dict,...]}. Dòng '|---|' bị bỏ."""
    out, cur, hdr = {}, None, None
    for raw in text.splitlines():
        line = raw.strip()
        m = re.match(r"^#{1,6}\s*([A-Z0-9_]+)\b", line)
        if m and not line.startswith("|"):
            cur = m.group(1)
            out.setdefault(cur, [])
            hdr = None
            continue
        if cur and line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                continue
            if hdr is None:
                hdr = cells
                continue
            row = {hdr[i]: num(cells[i]) if i < len(cells) else None for i in range(len(hdr))}
            out[cur].append(row)
    return out


def load_spec(path):
    t = open(path, encoding="utf-8").read()
    if path.endswith(".json"):
        return json.loads(t)
    return parse_tables(t)


def split(s):
    if s is None:
        return []
    return [x.strip() for x in str(s).replace(",", ";").split(";") if x.strip()]


# ---------- hình học ----------
def hfov(f, land=False):
    return math.degrees(2 * math.atan((SENSOR_H if land else SENSOR_W) / 2 / f))


def vfov(f, land=False):
    return math.degrees(2 * math.atan((SENSOR_W if land else SENSOR_H) / 2 / f))


def bearing(dx, dy):
    return math.degrees(math.atan2(dx, dy)) % 360


def landmark_samples(lm, step=0.2):
    x1, x2 = sorted([float(lm["x1"]), float(lm["x2"])])
    y1, y2 = sorted([float(lm["y1"]), float(lm["y2"])])
    z1, z2 = sorted([float(lm["z1"]), float(lm["z2"])])
    def rng(a, b):
        n = max(1, int(round((b - a) / step)))
        return [a + (b - a) * i / n for i in range(n + 1)] if b > a else [a]
    return [(x, y, z) for x in rng(x1, x2) for y in rng(y1, y2) for z in rng(z1, z2)]


class Cam:
    def __init__(self, x, y, z, yaw, tilt_down, f, land=False):
        self.x, self.y, self.z, self.yaw, self.tilt, self.f, self.land = x, y, z, yaw, tilt_down, f, land
        self.h, self.v = hfov(f, land), vfov(f, land)
        r = math.radians(yaw)
        self.fx, self.fy = math.sin(r), math.cos(r)
        self.rx, self.ry = math.cos(r), -math.sin(r)

    def project(self, p):
        """-> (visible, sx, depth): sx -1 (mép trái khung) .. +1 (mép phải)."""
        dx, dy = p[0] - self.x, p[1] - self.y
        depth = dx * self.fx + dy * self.fy
        if depth < 0.15:
            return False, None, depth
        lat = dx * self.rx + dy * self.ry
        az = math.degrees(math.atan2(lat, depth))
        el = math.degrees(math.atan2(p[2] - self.z, depth))
        ok = abs(az) <= self.h / 2 and abs(el + self.tilt) <= self.v / 2
        sx = math.tan(math.radians(az)) / math.tan(math.radians(self.h / 2))
        return ok, sx, depth

    def moved(self, d):
        return Cam(self.x + self.fx * d, self.y + self.fy * d, self.z, self.yaw, self.tilt, self.f, self.land)


def cam_from_shot(sh, points):
    """Dựng Cam từ một dòng SHOT; points: id -> (x,y) để giải 'nhin_vao'."""
    t = sh.get("nhin_vao")
    if isinstance(t, (int, float)):
        yaw = float(t)
    else:
        tt = str(t)
        if tt in points:
            tx, ty = points[tt]
        else:
            tx, ty = [float(v) for v in re.split(r"[;,]", tt)[:2]]
        yaw = bearing(tx - float(sh["cam_x"]), ty - float(sh["cam_y"]))
    return Cam(float(sh["cam_x"]), float(sh["cam_y"]), float(sh["cam_z"]), yaw, float(sh.get("nghieng_do") or 0), float(sh["ong_kinh_mm"]), str(sh.get("khung") or "doc").startswith("ngang"))


def landmark_visibility(cam, lm):
    s = landmark_samples(lm)
    vis = [cam.project(p) for p in s]
    n = sum(1 for v in vis if v[0])
    xs = [v[1] for v in vis if v[0]]
    return n / len(s), (sum(xs) / len(xs) if xs else None), (min(v[2] for v in vis if v[0]) if n else None)


def point_visible(cam, p):
    return cam.project(p)


def shot_cams(sh, points):
    """Camera đầu và cuối shot (có dolly dich_m: dương = tiến)."""
    c0 = cam_from_shot(sh, points)
    d = float(sh.get("dich_m") or 0)
    return c0, (c0.moved(d) if d else c0)


def key(sh):
    return (str(sh["clip"]), int(sh["shot"]))


def build_points(spec):
    pts = {}
    for lm in spec.get("VATMOC", []):
        pts[str(lm["id"])] = ((float(lm["x1"]) + float(lm["x2"])) / 2, (float(lm["y1"]) + float(lm["y2"])) / 2)
    return pts


def build_states(spec):
    """Trạng thái cuối mỗi shot, điền tiếp từ shot trước (forward fill). -> {key: {thuc_the: {...}}}, thứ tự shot, sự kiện."""
    shots = sorted(spec.get("SHOT", []), key=key)
    rows = {}
    for r in spec.get("MATRAN", []):
        rows.setdefault((str(r["clip"]), int(r["shot"])), {})[str(r["thuc_the"])] = r
    ents = sorted({str(r["thuc_the"]) for r in spec.get("MATRAN", [])})
    FIELDS = ["x", "y", "z", "huong", "nhin", "tay_trai", "tay_phai", "trang_thai", "trang_thai_en", "tu_the"]
    cur, states, changes = {}, {}, {}
    for sh in shots:
        k = key(sh)
        for e in ents:
            row = rows.get(k, {}).get(e)
            prev = dict(cur.get(e, {}))
            now = dict(prev)
            if row:
                for f in FIELDS:
                    if row.get(f) not in (None, ""):
                        now[f] = row[f]
                    elif f in ("tay_trai", "tay_phai", "nhin") and row.get(f) is None and e in rows.get(k, {}):
                        pass
            ch = [f for f in FIELDS if prev and prev.get(f) != now.get(f)] if prev else []
            if prev and ch:
                changes[(k, e)] = (ch, row.get("nguyen_nhan") if row else None, prev, now)
            cur[e] = now
        states[k] = {e: dict(cur[e]) for e in cur}
    return shots, states, changes


def clip_duration_ok(d):
    return 4 <= float(d) <= 15


def people_ids(spec):
    return {str(r["id"]) for r in spec.get("NHANVAT_DAOCU", []) if r.get("loai") == "nhan_vat"}


def prop_ids(spec):
    return {str(r["id"]) for r in spec.get("NHANVAT_DAOCU", []) if r.get("loai") == "dao_cu"}


def head_z(spec, ent, tu_the):
    for r in spec.get("NHANVAT_DAOCU", []):
        if str(r["id"]) == ent:
            if str(tu_the or "").startswith("ngoi") or str(tu_the) == "seated":
                return float(r.get("cao_ngoi") or 1.2)
            return float(r.get("cao_dung") or 1.7)
    return 1.7


def say(msg):
    print(msg)


def report(errs, ok_msg):
    if errs:
        for e in errs:
            print("[ERROR] " + e)
        print("=> CÒN %d LỖI" % len(errs))
        return 1
    print("ĐẠT (%s)" % ok_msg)
    return 0
