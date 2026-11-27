# -*- coding: utf-8 -*-
# BẢN SAO của kich-ban-seedance-ver-9/scripts/kb_lib.py (giao thức GT-5, định dạng KB-TAP v2). Giữ đồng bộ khi sửa định dạng tệp tập (tests/dong_bo.py kiểm).
# Skill dựng phim chỉ dùng phần đọc tệp tập (parse_tap), đếm, đọc hiện diện và Khung cuối thật; phần trạng thái để cho đủ bộ.
"""Thư viện dùng chung của skill kich-ban-seedance-ver-9: đếm, đọc tệp tập (KB-TAP v1), đọc/ghi trạng thái.

Mọi script khác import từ đây. Không phụ thuộc gì ngoài thư viện chuẩn (openpyxl chỉ khi dùng xlsx).
"""
import json, re, os, hashlib

# ---------------------------------------------------------------- hằng số
FUNC_CODES = ["THOAI_EP", "THOAI_MAC_CA", "THOAI_TIET_LO", "THOAI_LAC_HUONG", "THOAI_THU_THACH",
              "THOAI_TU_CHOI", "THOAI_DE_DOA_TAI_CHINH", "THOAI_GIAO_DICH"]
CLIFF_TYPES = ["VAT_CHUNG_BAI_LO", "TOI_HAU_THU", "LIEN_MINH_BAT_NGO", "SU_THAT_NUA_VOI",
               "DON_TRIET_HA_MOI_TRUONG", "THAN_PHAN_DAO_CHIEU"]
END_TYPES = ["DONG_BANG_HANH_DONG", "DONG_BANG_TOI_HAU_THU"]
OPEN_TYPES = ["LIEN_MACH", "CUT"]
SENS_LEVELS = ["NHE", "VUA"]
MAX_EN, MAX_EN_URGENT, MAX_VO_EN = 12, 6, 8
MAX_VI, MAX_VI_URGENT, MAX_VO_VI = 14, 7, 10
STEP_M = 0.7

TOKEN_RE = re.compile(r"[^\W_]+(?:[-'’.,][^\W_]+)*", re.UNICODE)


def tokens(s):
    """Tách đơn vị đếm theo khoảng trắng, bỏ dấu câu rời; từ gạch nối và rút gọn (don't) là 1 đơn vị.
    Định danh CamelCase là 1 đơn vị; '0.8 m' là 2 đơn vị (số và đơn vị)."""
    return TOKEN_RE.findall(s)


def count(s):
    return len(tokens(s))


def norm_tok(t):
    return re.sub(r"[^\w]", "", t.lower(), flags=re.UNICODE)


# ---------------------------------------------------------------- đọc tệp tập
class Dialogue:
    def __init__(self, speaker, code, flag, line_no):
        self.speaker, self.code, self.flag, self.line_no = speaker, code, flag, line_no
        self.quote = None
        self.numbered = None      # danh sách (token, số)
        self.claimed = None       # số ghi sau '->'
        self.num_line_no = None


class Beat:
    def __init__(self, bid, scene, line_no):
        self.id, self.scene, self.line_no = bid, scene, line_no
        self.items = []           # ('action', text, line_no) | ('dialogue', Dialogue)
        self.tay = {}             # char -> {'T': x, 'P': y}
        self.vitri = {}           # char -> (x, y)
        self.phan_ung = []
        self.raw_tay_line = None
        self.dien = {}            # tên -> mô tả diễn xuất toàn thân (dòng dien:)
        self.ra = []              # [(tên, ghi chú)] nhân vật rời phòng trong beat này
        self.vao = []             # [(tên, ghi chú)] nhân vật vào phòng trong beat này


class Tap:
    def __init__(self):
        self.number = None
        self.title = ""
        self.meta = {}
        self.init = {}            # tên nhân vật hoặc 'chung' -> {key: value}
        self.exit = {}
        self.scenes = []          # [{'id':..., fields..., 'line': n}]
        self.beats = []
        self.sections = {}        # tên thẻ -> danh sách (số dòng, nội dung): MAM, SU_KIEN, BI_MAT_SAU_TAP, TAI_SAN_MOI
        self.errors = []          # lỗi cú pháp lúc đọc
        self.lines = []


HEAD_RE = re.compile(r"^===\s*(?:TẬP|TAP|EPISODE)\s*(\d+)\s*[:\-]?\s*(.*?)\s*===\s*$", re.I)
TAG_RE = re.compile(r"^\[(/?)([A-Z_0-9]+)\]\s*(.*)$")
DLG_RE = re.compile(r"^([A-Za-z][A-Za-z0-9]*)\s*\[(THOAI_[A-Z_]+|VO)(?:\|([A-Z]+))?\]\s*:\s*$")
QUOTE_RE = re.compile(r"^\s*[\"“](.+)[\"”]\s*$")
NUM_RE = re.compile(r"^\s*\((.*)\)\s*->\s*(\d+)\s*$")
NUMTOK_RE = re.compile(r"(\S+?)\((\d+)\)")
KV_RE = re.compile(r"^\s*([a-z_0-9]+)\s*:\s*(.*)$")
CHAR_RE = re.compile(r"^([A-Za-z][A-Za-z0-9]*)\s*:\s*$")
TAY_RE = re.compile(r"([A-Za-z][A-Za-z0-9]*)\(\s*T\s*=\s*([^,)]*?)\s*,\s*P\s*=\s*([^)]*?)\s*\)")
POS_RE = re.compile(r"([A-Za-z][A-Za-z0-9]*)\(\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)\s*\)")


def read_text(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()


def parse_tap(text):
    t = Tap()
    t.lines = text.splitlines()
    section = None            # 'META', 'KHOI_TAO', 'THOAT', 'CANH', 'BEAT', hoặc tên phần khác
    cur_char = None
    cur_beat = None
    cur_scene = None
    pending = None            # Dialogue đang chờ dòng trích dẫn hoặc dòng đánh số
    for i, raw in enumerate(t.lines, 1):
        line = raw.rstrip()
        s = line.strip()
        if not s:
            continue
        m = HEAD_RE.match(s)
        if m:
            t.number, t.title = int(m.group(1)), m.group(2)
            continue
        m = TAG_RE.match(s)
        if m and not DLG_RE.match(s):
            close, name, rest = m.groups()
            if close:
                section, cur_char = None, None
                continue
            pending = None
            if name == "META":
                section, cur_char = "META", None
            elif name == "KHOI_TAO":
                section, cur_char = "KHOI_TAO", None
            elif name == "THOAT":
                section, cur_char = "THOAT", None
            elif name == "CANH":
                cur_scene = {"id": rest.strip(), "line": i}
                t.scenes.append(cur_scene)
                section, cur_char, cur_beat = "CANH", None, None
            elif re.fullmatch(r"B\d+", name):
                cur_beat = Beat(name, cur_scene["id"] if cur_scene else None, i)
                t.beats.append(cur_beat)
                section, cur_char = "BEAT", None
            else:
                section, cur_char = name, None
                t.sections.setdefault(name, [])
            continue
        if section in ("META", "CANH"):
            mm = KV_RE.match(line)
            if mm:
                (t.meta if section == "META" else cur_scene)[mm.group(1)] = mm.group(2).strip()
            else:
                t.errors.append((i, f"dòng không đọc được trong {section}: {s[:60]}"))
            continue
        if section in ("KHOI_TAO", "THOAT"):
            target = t.init if section == "KHOI_TAO" else t.exit
            mc = CHAR_RE.match(s)
            if mc and not raw.startswith(" "):
                cur_char = mc.group(1)
                target.setdefault(cur_char, {})
                continue
            mm = KV_RE.match(line)
            if mm and cur_char:
                target[cur_char][mm.group(1)] = mm.group(2).strip()
            else:
                t.errors.append((i, f"dòng không đọc được trong {section}: {s[:60]}"))
            continue
        if section == "BEAT" and cur_beat is not None:
            md = DLG_RE.match(s)
            if md:
                pending = Dialogue(md.group(1), md.group(2), md.group(3), i)
                cur_beat.items.append(("dialogue", pending))
                continue
            if pending is not None and pending.quote is None:
                mq = QUOTE_RE.match(s)
                if mq:
                    pending.quote = mq.group(1)
                    continue
            if pending is not None and pending.quote is not None and pending.numbered is None:
                mn = NUM_RE.match(s)
                if mn:
                    pending.numbered = [(a, int(b)) for a, b in NUMTOK_RE.findall(mn.group(1))]
                    pending.claimed = int(mn.group(2))
                    pending.num_line_no = i
                    pending = None
                    continue
            low = s.lower()
            if low.startswith("tay:"):
                cur_beat.raw_tay_line = s
                for who, tt, pp in TAY_RE.findall(s):
                    cur_beat.tay[who] = {"T": tt.strip(), "P": pp.strip()}
                continue
            if low.startswith("vi_tri:"):
                for who, x, y in POS_RE.findall(s):
                    cur_beat.vitri[who] = (float(x), float(y))
                continue
            if low.startswith("dien:"):
                for part in s.split(":", 1)[1].split("|"):
                    mm = re.match(r"\s*([A-Za-z][A-Za-z0-9]*)\s*:\s*(.+)$", part)
                    if mm:
                        cur_beat.dien[mm.group(1)] = (cur_beat.dien.get(mm.group(1), "") + " " + mm.group(2)).strip()
                continue
            if low.startswith("vao:") or low.startswith("ra:"):
                key = "vao" if low.startswith("vao:") else "ra"
                for part in s.split(":", 1)[1].split(";"):
                    mm = re.match(r"\s*([A-Za-z][A-Za-z0-9]*)\s*(?:\((.*)\))?\s*$", part)
                    if mm:
                        getattr(cur_beat, key).append((mm.group(1), mm.group(2) or ""))
                continue
            if low.startswith("phan_ung:"):
                cur_beat.phan_ung.append(s[len("phan_ung:"):].strip())
                continue
            cur_beat.items.append(("action", s, i))
            continue
        if section:
            t.sections.setdefault(section, []).append((i, s))
    return t


# ---------------------------------------------------------------- tiện ích giá trị
def machine_item(val):
    """'ManhLyVo ; mô tả' -> 'ManhLyVo'; '-' hoặc rỗng -> '-'."""
    v = (val or "").split(";")[0].strip()
    if v.lower() in ("", "-", "rong", "rỗng", "khong", "không", "none"):
        return "-"
    return v


def parse_xy(val):
    m = re.search(r"(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)", val or "")
    return (float(m.group(1)), float(m.group(2))) if m else None


def dist(a, b):
    return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5


def action_text(beat):
    return " ".join(x[1] for x in beat.items if x[0] == "action")


def estimate(tap):
    """Đếm đơn vị hành động và thoại từng beat. Không ước lượng giây ở cấp tập: chưa có số đo thật để hiệu chỉnh."""
    out, a_tot, d_tot = [], 0, 0
    for b in tap.beats:
        a = sum(count(x[1]) for x in b.items if x[0] == "action")
        d = sum(count(x[1].quote or "") for x in b.items if x[0] == "dialogue")
        out.append({"beat": b.id, "action_units": a, "dialogue_units": d})
        a_tot += a
        d_tot += d
    return {"beats": out, "action_units": a_tot, "dialogue_units": d_tot, "total_units": a_tot + d_tot}


# ---------------------------------------------------------------- trạng thái (JSON) trong tệp json hoặc tab xlsx
STATE_SHEET = "Trạng thái kịch bản"
CHUNK = 28000


def new_state(project="", market="AU_MY", language="EN", sens="NHE"):
    return {"version": 1, "project": project, "market": market, "language": language, "sensitivity": sens,
            "premise": {}, "characters": {}, "props": {}, "locations": {}, "costumes": {}, "secrets": {},
            "promises": {}, "events": [], "episodes": {}, "blocks": [], "n_episodes": 0, "paywall": [],
            "assets_done": []}


def load_state(path):
    if path.lower().endswith(".json"):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    from openpyxl import load_workbook
    wb = load_workbook(path)
    if STATE_SHEET not in wb.sheetnames:
        return None
    ws = wb[STATE_SHEET]
    parts = []
    for r in range(4, ws.max_row + 1):
        v = ws.cell(row=r, column=2).value
        if v:
            parts.append(str(v))
    return json.loads("".join(parts)) if parts else None


def save_state(path, state):
    if path.lower().endswith(".json"):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=1)
        return
    from openpyxl import load_workbook
    from openpyxl.styles import Font, Alignment
    wb = load_workbook(path)
    if STATE_SHEET in wb.sheetnames:
        del wb[STATE_SHEET]
    ws = wb.create_sheet(STATE_SHEET)
    ws["A1"] = "TRẠNG THÁI KỊCH BẢN (JSON, do skill kich-ban-seedance-ver-9 ghi; đừng sửa tay)"
    ws["A1"].font = Font(name="Arial", size=12, bold=True)
    ws["A2"] = "Nguồn dữ liệu duy nhất của kịch bản. Chia nhiều dòng vì mỗi ô Excel tối đa 32.767 ký tự."
    ws["A2"].font = Font(name="Arial", size=9, italic=True)
    ws["A3"], ws["B3"] = "Phần", "Nội dung"
    data = json.dumps(state, ensure_ascii=False)
    for k, i in enumerate(range(0, len(data), CHUNK), 1):
        ws.cell(row=3 + k, column=1, value=k)
        c = ws.cell(row=3 + k, column=2, value=data[i:i + CHUNK])
        c.alignment = Alignment(wrap_text=False, vertical="top")
    ws.column_dimensions["A"].width = 8
    ws.column_dimensions["B"].width = 120
    ws.sheet_state = "hidden"   # ver 7: tab dữ liệu máy đọc, ẩn
    wb.save(path)


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


# ---------------------------------------------------------------- hiện diện lấy từ tab Sổ chuẩn (do skill dựng ghi)
def canon_presence(xlsx_path):
    """Trả về {tên: (TRONG hoặc NGOAI, mô tả, tập)} lấy từ các dòng 'Hiện diện <Tên> ...' của tab Sổ chuẩn; dòng sau thắng dòng trước."""
    out = {}
    try:
        from openpyxl import load_workbook
        wb = load_workbook(xlsx_path)
    except Exception:
        return out
    if "Sổ chuẩn" not in wb.sheetnames:
        return out
    ws = wb["Sổ chuẩn"]
    for r in range(4, ws.max_row + 1):
        muc = str(ws.cell(row=r, column=2).value or "")
        m = re.match(r"^Hiện diện\s+([A-Za-z][A-Za-z0-9]*)", muc)
        if not m:
            continue
        nd = str(ws.cell(row=r, column=3).value or "")
        st = "NGOAI" if nd.upper().startswith("NGOAI") or nd.upper().startswith("NGOÀI") else "TRONG"
        out[m.group(1)] = (st, nd, ws.cell(row=r, column=1).value)
    return out


def canon_open_items(xlsx_path):
    """Các dòng Sổ chuẩn có mục bắt đầu bằng 'Chưa xác nhận' (điều chưa biết từ video)."""
    rows = []
    try:
        from openpyxl import load_workbook
        wb = load_workbook(xlsx_path)
    except Exception:
        return rows
    if "Sổ chuẩn" not in wb.sheetnames:
        return rows
    ws = wb["Sổ chuẩn"]
    for r in range(4, ws.max_row + 1):
        muc = str(ws.cell(row=r, column=2).value or "")
        if muc.lower().startswith("chưa xác nhận"):
            rows.append((ws.cell(row=r, column=1).value, muc, str(ws.cell(row=r, column=3).value or "")))
    return rows


# ---------------------------------------------------------------- tab Khung cuối thật (nguồn trạng thái cuối clip duy nhất, do skill dựng ghi)
FRAME_TAB = "Khung cuối thật"


def _clip_key(c):
    m = re.match(r"^T(\d+)C(\d+)$", str(c))
    return (int(m.group(1)), int(m.group(2))) if m else (0, 0)


def canon_frame(xlsx_path):
    """{clip: {tên: {'khung','tay_trai','tay_phai','xy','tu_the','ben_khung','huong_mat','nen'}}} từ tab 'Khung cuối thật' (đọc theo tên cột)."""
    out = {}
    try:
        from openpyxl import load_workbook
        wb = load_workbook(xlsx_path)
    except Exception:
        return out
    if FRAME_TAB not in wb.sheetnames:
        return out
    ws = wb[FRAME_TAB]
    hdr = {str(ws.cell(row=3, column=c).value): c for c in range(1, ws.max_column + 1)}
    col = lambda name, default: hdr.get(name, default)
    c_clip, c_name = col("Clip", 1), col("Nhân vật", 2)
    cols = {"khung": col("Trong/Ngoài khung", 3), "tay_trai": col("Tay trái", 4), "tay_phai": col("Tay phải", 5), "xy": col("Vị trí (x,y)", 6),
            "tu_the": col("Tư thế", 7), "ben_khung": hdr.get("Bên khung"), "huong_mat": hdr.get("Hướng mặt"), "nen": hdr.get("Nền sau lưng")}
    for r in range(4, ws.max_row + 1):
        c, n = ws.cell(row=r, column=c_clip).value, ws.cell(row=r, column=c_name).value
        if c and n:
            row = {k: (str(ws.cell(row=r, column=v).value or "") if v else "") for k, v in cols.items()}
            row["khung"] = row["khung"].upper()
            out.setdefault(str(c), {})[str(n)] = row
    return out


def last_frame(xlsx_path, tap_no):
    """Khung cuối thật của clip cuối cùng của tập tap_no (hoặc None)."""
    fr = canon_frame(xlsx_path)
    cl = sorted([c for c in fr if _clip_key(c)[0] == tap_no], key=_clip_key)
    return (cl[-1], fr[cl[-1]]) if cl else (None, None)


def presence_latest(xlsx_path):
    """Hiện diện mới nhất của từng nhân vật: ưu tiên bảng Khung cuối thật (clip mới nhất có dòng của người đó);
    chỉ khi chưa có dòng nào ở bảng này mới dùng dòng 'Hiện diện <Tên>' trong Sổ chuẩn. Trả {tên: (TRONG|NGOAI, mô tả, tập)}."""
    out = dict(canon_presence(xlsx_path))
    fr = canon_frame(xlsx_path)
    seen = {}
    for c in sorted(fr, key=_clip_key):
        for n, row in fr[c].items():
            seen[n] = (c, row)
    for n, (c, row) in seen.items():
        out[n] = ("NGOAI" if row["khung"].startswith("NGO") else "TRONG", f"khung cuối thật {c}: {row.get('tu_the','')}", _clip_key(c)[0])
    return out
