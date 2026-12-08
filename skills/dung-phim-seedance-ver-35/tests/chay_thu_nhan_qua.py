# -*- coding: utf-8 -*-
"""Thử bộ kiểm nhân quả (ver 20): python tests/chay_thu_nhan_qua.py (thoát mã 1 nếu có ca hỏng).
Dựng xlsx tối thiểu (Đặc tả, Sổ trạng thái, Hiện diện, Sổ đồ vật), mỗi ca phá đúng một quy tắc."""
import copy, json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(HERE, "..", "scripts")
sys.path.insert(0, S)
from openpyxl import Workbook
bad = 0
tmp = tempfile.mkdtemp()


def run(*a):
    return subprocess.run([sys.executable, *a], capture_output=True, text=True, encoding="utf-8")


def case(name, cond, info=""):
    global bad
    print(("OK  " if cond else "HỎNG"), name, "" if cond else info[-700:])
    bad += (not cond)


def person(name, x, y, pose="standing", lh="empty, hanging", rh="empty, hanging"):
    return {"person": {"name": name, "depth": "mid-ground", "pose": pose, "lh": lh, "rh": rh, "xy": [x, y], "nguon": "T1-1.A1"}}


def shot(n, t0, t1, kind, people, action=""):
    return {"n": n, "t0": t0, "t1": t1, "kind": kind, "in": people, "action": action, "events": []}


PROMPT = ("Opening.\n"
          "Shot 1 (0.0-3.0 s): medium shot. Nora and Vivian stand at the worktable. Vivian walks out through the south door.\n"
          "Shot 2 (3.0-6.0 s): medium shot. Nora alone at the worktable; Nora sits down on the stool.\n"
          "Shot 3 (6.0-9.0 s): medium shot. Caleb steps in through the south door; Nora picks up the needle box.\n")


def base_spec():
    s1 = shot(1, 0.0, 3.0, "wide shot of the room", [person("Nora", -1, 0), person("Vivian", 0, 0)], "At 0.2 s Vivian says flatly: {Finish this.}")
    s2 = shot(2, 3.0, 6.0, "wide shot of the room", [person("Nora", -1, 0)])
    s3 = shot(3, 6.0, 9.0, "wide shot of the room", [person("Nora", -1, 0, pose="sitting on the stool"), person("Caleb", 1.5, -2, pose="outside the frame, enters through the south door at 0.5 s")])
    s3["events"] = [{"id": "caleb_in", "kw": ["steps in"], "after": "x", "moves": ["Caleb"]}]
    return {"clip": "T1C01", "canh": "T1-1", "dur": 9, "bien_the": "V1", "refs": [], "sound": "Effects: <a stool scraping> at 4.0 s.", "phan_bien": "",
            "shots": [s1, s2, s3]}


def ev(ma, shot_, giay, who, kind, cause, cach, kw, nguon="T1-1.A1", agent=None):
    return {"ma": ma, "canh": "T1-1", "clip": "T1C01", "shot": shot_, "giay": giay, "thuc_the": who, "su_kien": kind, "tac_nhan": agent or who,
            "nguyen_nhan": cause, "cach": cach, "kw": kw, "nguon": nguon}


def base_ledger():
    return [
        ev("S001", 1, 2.0, "Vivian", "ROI", "T1-1.A1", "walks out through the south door", "walks out", agent="Vivian"),
        ev("S002", 2, 4.0, "Nora", "DOI_TU_THE", "T1-1.A1", "sits down on the stool", "sits down"),
        ev("S003", 3, 6.5, "Caleb", "VAO", "T1-1.A1", "steps in through the south door", "steps in"),
        ev("S004", 3, 7.5, "NeedleBox", "CAM", "S003", "picks up the needle box", "picks up", agent="Nora"),
    ]


def build(path, spec=None, ledger=None, prompt=PROMPT, present=None, beats=None, objects=None, phieu=None):
    spec = spec or base_spec()
    wb = Workbook()
    ws = wb.active
    ws.title = "Prompt video T1"
    for i, h in enumerate(["Clip", "Cảnh", "Tham chiếu đính kèm (theo thứ tự)", "Prompt (EN)"], 1):
        ws.cell(3, i, h)
    for i, v in enumerate(["T1C01", "T1-1", "Nora, Vivian", prompt], 1):
        ws.cell(4, i, v)
    w2 = wb.create_sheet("Đặc tả")
    w2.cell(3, 1, "Clip"); w2.cell(3, 2, "Đặc tả (JSON)")
    w2.cell(4, 1, "T1C01"); w2.cell(4, 2, json.dumps(spec, ensure_ascii=False))
    w3 = wb.create_sheet("Kịch bản tách")
    for i, h in enumerate(["Tập", "Cảnh", "Mã dòng", "Loại"], 1):
        w3.cell(3, i, h)
    for r, row in enumerate([(1, "T1-1", "T1-1.A1", "Hành động"), (1, "T1-1", "T1-1.A2", "Hành động"), (1, "T1-1", "T1-1.D1", "Thoại")], 4):
        for i, v in enumerate(row, 1):
            w3.cell(r, i, v)
    wb.save(path)

    def add(tab, rows):
        p = path + "." + tab + ".json"
        json.dump(rows, open(p, "w", encoding="utf-8"), ensure_ascii=False)
        r = run(os.path.join(S, "so_bo_canh.py"), "add", path, "--tab", tab, "--json", p)
        assert r.returncode == 0, r.stdout + r.stderr
    add("trang-thai", ledger if ledger is not None else base_ledger())
    add("hien-dien", present or [{"canh": "T1-1", "ten": "Nora", "tu_dau": "Có"}, {"canh": "T1-1", "ten": "Vivian", "tu_dau": "Có"},
                                 {"canh": "T1-1", "ten": "Caleb", "tu_dau": "Không", "vao": "T1-1.A2"}])
    add("do-vat", objects or [{"id": "NeedleBox", "bien_the": "", "loai": "DAO_CU", "kw": "needle box", "so_luong": 1, "duy_nhat": "Có", "nguon": "T1-1.A1"}])
    if beats:
        add("hanh-dong", beats)
    if phieu:
        add("doi-chieu", phieu)


def fresh(name, **kw):
    p = os.path.join(tmp, name + ".xlsx")
    build(p, **kw)
    return p


def kn(p, *extra):
    return run(os.path.join(S, "kiem_nhan_qua.py"), "--xlsx", p, *extra)


def has(r, *codes):
    return all(c in r.stdout for c in codes)


r = kn(fresh("ok"))
case("bộ sổ đúng thì ĐẠT", r.returncode == 0 and "ĐẠT" in r.stdout, r.stdout + r.stderr)

# C01 người tự biến mất
r = kn(fresh("c01", ledger=[e for e in base_ledger() if e["ma"] != "S001"]))
case("C01 bắt Vivian biến mất khỏi shot toàn cảnh 2 khi không có ROI", has(r, "C01", "Vivian"), r.stdout)
r = kn(fresh("c01b", ledger=[dict(e, su_kien="NGOAI_KHUNG", cach="") if e["ma"] == "S001" else e for e in base_ledger()]))
case("NGOAI_KHUNG (còn trong phòng, máy không quay) được chấp nhận thay cho ROI", "C01" not in r.stdout, r.stdout)
sp = base_spec()
sp["shots"][1]["kind"] = "medium shot of Nora"; sp["shots"][2]["kind"] = "medium two-shot of Nora and Caleb"
r = kn(fresh("c01c", spec=sp, ledger=[e for e in base_ledger() if e["ma"] != "S001"]))
case("C01 không bắt khi shot sau là trung hoặc cận (máy chỉ quay một phần cảnh)", "C01" not in r.stdout, r.stdout)

# C02 người tự xuất hiện
r = kn(fresh("c02", ledger=[e for e in base_ledger() if e["ma"] != "S003"]))
case("C02 bắt Caleb tự xuất hiện ở shot 3 khi không có VAO", has(r, "C02", "Caleb"), r.stdout)

# C03 dịch chuyển
sp = base_spec(); sp["shots"][2]["in"][0] = person("Nora", 5.5, 2.0, pose="sitting on the stool")
r = kn(fresh("c03", spec=sp))
case("C03 bắt Nora đổi chỗ 6,9 m không có DI_CHUYEN", has(r, "C03", "Nora"), r.stdout)
led = base_ledger() + [ev("S005", 2, 5.0, "Nora", "DI_CHUYEN", "T1-1.A1", "walks across the room", "sits down")]
r = kn(fresh("c03b", spec=sp, ledger=led))
case("C03 bắt tốc độ vượt 1,8 m/s khi chỉ đi bộ (6,9 m trong 3 s)", "m/s" in r.stdout and "C03" in r.stdout, r.stdout)
led = base_ledger() + [ev("S005", 2, 5.0, "Nora", "DI_CHUYEN", "T1-1.A1", "runs across the room", "sits down")]
r = kn(fresh("c03c", spec=sp, ledger=led))
case("C03 cho qua khi Cách thức là run (2,3 m/s < 4,5 m/s)", "m/s" not in r.stdout, r.stdout)

# C04 vật
sp = base_spec(); sp["shots"][2]["in"][0]["person"]["rh"] = "right hand gripping the needle box"
r = kn(fresh("c04", spec=sp, ledger=[e for e in base_ledger() if e["ma"] != "S004"]))
case("C04 bắt NeedleBox tự vào tay Nora", has(r, "C04", "NeedleBox"), r.stdout)
r = kn(fresh("c04b", spec=sp))
case("C04 đạt khi có sự kiện CAM", "C04" not in r.stdout, r.stdout)

# C05 tư thế và trạng thái vật
r = kn(fresh("c05", ledger=[e for e in base_ledger() if e["ma"] != "S002"]))
case("C05 bắt Nora đứng thành ngồi không có DOI_TU_THE", has(r, "C05", "Nora"), r.stdout)
obj = [{"id": "SouthDoor", "bien_the": "", "loai": "CO_DINH", "kw": "south door", "so_luong": 1, "duy_nhat": "Có", "nguon": "ANH_DA_DUYET",
        "trang_thai": {"T1C01": {"start": "closed", "end": "open"}}}]
r = kn(fresh("c05b", objects=obj))
case("C05 bắt cửa đầu clip đóng cuối clip mở không có sự kiện", has(r, "C05", "SouthDoor"), r.stdout)
r = kn(fresh("c05c", objects=obj, ledger=base_ledger() + [ev("S006", 1, 1.0, "SouthDoor", "DOI_TRANG_THAI", "T1-1.A1", "swings open", "walks out", agent="Vivian")]))
case("C05 đạt khi cửa có DOI_TRANG_THAI", "SouthDoor" not in r.stdout, r.stdout)

# C06 cấu trúc sổ
led = base_ledger(); led[0]["nguyen_nhan"] = ""
case("C06 bắt sự kiện thiếu nguyên nhân", "C06" in kn(fresh("c06a", ledger=led)).stdout)
led = base_ledger(); led[0]["nguon"] = "T9-9.A9"
case("C06 bắt nguồn không có trong Kịch bản tách", "C06" in kn(fresh("c06b", ledger=led)).stdout)
led = base_ledger(); led[0]["nguon"] = "de-xuat-toi-thieu"
case("C06 bắt de-xuat-toi-thieu khi Phản biện không nêu mã", "C06" in kn(fresh("c06c", ledger=led)).stdout)
sp = base_spec(); sp["phan_bien"] = "S001: Vivian rời vì hết việc, kịch bản không nói."
case("C06 cho qua de-xuat-toi-thieu khi Phản biện nêu mã", "S001" not in kn(fresh("c06d", spec=sp, ledger=led)).stdout.replace("S001: ", ""))
led = base_ledger(); led[0]["thuc_the"] = "Zed"
case("C06 bắt thực thể lạ", "C06" in kn(fresh("c06e", ledger=led)).stdout)

# C07 ranh giới clip: đuôi bỏ rơi một người đang trong khung
sp = base_spec(); sp["tail"] = {"dur": 1.0, "items": "x", "add": []}
sp["shots"][2]["in"] = [person("Caleb", 1.5, -2)]
case("C07/C01 bắt Nora đang trong khung biến mất ở shot cuối", "Nora" in kn(fresh("c07", spec=sp)).stdout)

# C08 Hiện diện và Sổ trạng thái
beats = [{"ma": "B002", "dong": "T1-1.A2", "canh": "T1-1", "chu_the": "Caleb", "hanh_dong": "walks in", "kw": "steps in", "clip": "T1C01", "shot": "3"}]
led = [dict(e, nguon="T1-1.A1") if e["ma"] == "S003" else e for e in base_ledger()]
r = kn(fresh("c08", ledger=led, beats=beats))
case("C08 bắt Caleb vào ở dòng T1-1.A2 mà sự kiện VAO có Nguồn khác", has(r, "C08"), r.stdout)
led = [dict(e, nguon="T1-1.A2") if e["ma"] == "S003" else e for e in base_ledger()]
case("C08 đạt khi Nguồn của VAO đúng dòng", "C08" not in kn(fresh("c08b", ledger=led, beats=beats)).stdout)

# C09 người nói
sp = base_spec(); sp["shots"][1]["action"] = "At 3.5 s Vivian says quietly: {Hm.}"
r = kn(fresh("c09", spec=sp))
case("C09 bắt Vivian nói ở shot 2 khi đã ROI (ngoài cảnh)", has(r, "C09", "Vivian"), r.stdout)

# C10 thứ tự nhân quả
led = base_ledger(); led[3]["nguyen_nhan"] = "S003"; led[2]["nguyen_nhan"] = "S004"
case("C10 bắt nguyên nhân xảy ra sau kết quả", "C10" in kn(fresh("c10a", ledger=led)).stdout)
led = base_ledger() + [ev("S005", 3, 8.0, "Nora", "PHAN_UNG", "she was startled", "turns her head", "turns")]
case("C10 bắt PHAN_UNG không có nguyên nhân S### hay mã dòng", "C10" in kn(fresh("c10b", ledger=led)).stdout)
led = base_ledger() + [ev("S005", 3, 8.0, "Nora", "PHAN_UNG", "S003", "turns her head toward Caleb", "turns")]
pr = PROMPT + "Nora turns her head.\n"
sp = base_spec()
case("PHAN_UNG có nguyên nhân S003 thì qua C10", "C10" not in kn(fresh("c10c", ledger=led, prompt=PROMPT.replace("picks up the needle box.", "picks up the needle box; Nora turns her head."))).stdout)

# C11 tiếng động
sp = base_spec(); sp["sound"] = "Effects: <a glass breaking> at 8.8 s."
r = kn(fresh("c11", spec=sp))
case("C11 bắt tiếng động không có hành động nguồn trong ±1 s", has(r, "C11", "glass"), r.stdout)

# C12 thừa
led = [e for e in base_ledger() if e["ma"] != "S003"]
r = kn(fresh("c12a", ledger=led))
case("C12 bắt sự kiện moves trong Đặc tả không có trong Sổ trạng thái", has(r, "C12", "caleb_in"), r.stdout)
led = base_ledger(); led[0]["kw"] = "dances"
r = kn(fresh("c12b", ledger=led))
case("C12 bắt từ khóa sự kiện không có trong đoạn Shot của prompt", has(r, "C12", "dances"), r.stdout)

# audit
ph = [{"dong": "T1-1.A1", "clip": "T1C01", "shot": "1", "moc": "0-3", "ket_qua": "Thừa", "bang_chung": "người thứ ba xuất hiện ở cuối cảnh",
       "phan_loai": "Mô hình", "cach_sua": "nhắc lại số người"}]
r = kn(fresh("au", phieu=ph), "--audit")
case("--audit bắt Phiếu đối chiếu Thừa thiếu cột Nhân quả", has(r, "Nhân quả"), r.stdout)
ph[0]["nhan_qua"] = "Vào"
case("--audit đạt khi có Nhân quả", "Nhân quả" not in kn(fresh("au2", phieu=ph), "--audit").stdout)

# ver 21: vật tự chuyển tay xuyên cảnh (C04 giữa hai clip khác cảnh)
def build2(path, with_event):
    spec1 = {"clip": "T1C01", "canh": "T1-1", "dur": 3, "bien_the": "V1", "refs": [], "sound": "", "phan_bien": "",
             "shots": [shot(1, 0.0, 3.0, "wide shot of the room", [person("Caleb", 0, 0, rh="holding the notice")])]}
    spec2 = {"clip": "T1C02", "canh": "T1-2", "dur": 3, "bien_the": "V1", "refs": [], "sound": "", "phan_bien": "",
             "shots": [shot(1, 0.0, 3.0, "wide shot of the hall", [person("Elaine", 0, 0, rh="holding the notice")])]}
    wb = Workbook()
    ws = wb.active; ws.title = "Prompt video T1"
    for i, h in enumerate(["Clip", "Cảnh", "Tham chiếu đính kèm (theo thứ tự)", "Prompt (EN)"], 1):
        ws.cell(3, i, h)
    pr1 = "Opening.\nShot 1 (0.0-3.0 s): wide shot. Caleb stands holding the notice.\n"
    pr2 = "Opening.\nShot 1 (0.0-3.0 s): wide shot. Elaine stands holding the notice" + ("; Elaine picks up the notice from the table" if with_event else "") + ".\n"
    for r, row in enumerate([("T1C01", "T1-1", "Caleb", pr1), ("T1C02", "T1-2", "Elaine", pr2)], 4):
        for i, v in enumerate(row, 1):
            ws.cell(r, i, v)
    w2 = wb.create_sheet("Đặc tả")
    w2.cell(3, 1, "Clip"); w2.cell(3, 2, "Đặc tả (JSON)")
    w2.cell(4, 1, "T1C01"); w2.cell(4, 2, json.dumps(spec1, ensure_ascii=False))
    w2.cell(5, 1, "T1C02"); w2.cell(5, 2, json.dumps(spec2, ensure_ascii=False))
    w3 = wb.create_sheet("Kịch bản tách")
    for i, h in enumerate(["Tập", "Cảnh", "Mã dòng", "Loại"], 1):
        w3.cell(3, i, h)
    for r, row in enumerate([(1, "T1-1", "T1-1.A1", "Hành động"), (1, "T1-2", "T1-2.A1", "Hành động")], 4):
        for i, v in enumerate(row, 1):
            w3.cell(r, i, v)
    wb.save(path)

    def add(tab, rows):
        pth = path + "." + tab + ".json"
        json.dump(rows, open(pth, "w", encoding="utf-8"), ensure_ascii=False)
        r = run(os.path.join(S, "so_bo_canh.py"), "add", path, "--tab", tab, "--json", pth)
        assert r.returncode == 0, r.stdout + r.stderr
    led = []
    if with_event:
        e = ev("S001", 1, 1.0, "Notice", "CAM", "T1-2.A1", "Elaine picks up the notice from the table", "picks up the notice", nguon="T1-2.A1", agent="Elaine")
        e["canh"], e["clip"] = "T1-2", "T1C02"
        led.append(e)
    add("trang-thai", led)
    add("hien-dien", [{"canh": "T1-1", "ten": "Caleb", "tu_dau": "Có"}, {"canh": "T1-2", "ten": "Elaine", "tu_dau": "Có"}])
    add("do-vat", [{"id": "Notice", "bien_the": "", "loai": "DI_DONG", "kw": "notice", "so_luong": 1, "duy_nhat": "Có", "nguon": "T1-1.A1"}])


p1 = os.path.join(tmp, "xs1.xlsx"); build2(p1, False)
r = kn(p1)
case("C04 bắt vật chuyển từ Caleb sang Elaine giữa hai cảnh không có sự kiện", has(r, "C04", "Notice"), r.stdout + r.stderr)
p2 = os.path.join(tmp, "xs2.xlsx"); build2(p2, True)
r = kn(p2)
case("C04 xuyên cảnh qua khi có sự kiện CAM của Elaine ở clip sau", "C04" not in r.stdout, r.stdout + r.stderr)

# ver 21: đeo nhẫn và bỏ kim vào hộp không phải là cầm vật
import importlib.util
sp_ = importlib.util.spec_from_file_location("knq", os.path.join(S, "kiem_nhan_qua.py")); knq = importlib.util.module_from_spec(sp_); sp_.loader.exec_module(knq)
case("holds: 'wearing the engagement ring' không phải cầm nhẫn", not knq.holds("wearing the engagement ring, pulling back", "ring"))
case("holds: 'sliding a pin into the open needle box' không phải cầm hộp", not knq.holds("sliding a pin into the open needle box", "needle box"))
case("holds: 'holding the notice' là cầm", knq.holds("holding the notice's folded edge", "notice"))

# ---- ver 22: C13 đến C22 -------------------------------------------------------------------------------------------
import copy
def sp_mod(fn):
    sp = base_spec(); fn(sp); return sp
HEAD = "HARD RULES\n1. x\n2. People visible per shot, no more and no fewer: shot 1: two (Nora, Vivian); shot 2: one (Nora); shot 3: two (Nora, Caleb). Nobody is duplicated.\n"

r = kn(fresh("c13a", spec=sp_mod(lambda sp: sp["shots"][2]["in"][1]["person"].update(pose="standing"))))
case("C13 bắt Caleb VAO ở shot 3 nhưng In frame shot 3 đã để anh đứng sẵn", has(r, "C13", "Caleb"), r.stdout)
r = kn(fresh("c13b"))
case("C13 đạt khi Caleb ghi 'outside the frame, enters'", "C13" not in r.stdout, r.stdout)
r = kn(fresh("c13c", spec=sp_mod(lambda sp: sp["shots"][2]["in"][0]["person"].update(lh="holding the needle box"))))
case("C13 bắt NeedleBox CAM ở shot 3 mà In frame đầu shot đã cầm", has(r, "C13", "NeedleBox"), r.stdout)
r = kn(fresh("c13d", spec=sp_mod(lambda sp: sp["shots"][1]["in"][0]["person"].update(pose="sitting on the stool"))))
case("C13 bắt DOI_TU_THE ở shot 2 mà In frame shot 3 vẫn cùng tư thế", has(r, "C13", "tư thế"), r.stdout)

# C15
r = kn(fresh("c15a", prompt=PROMPT.replace("Caleb steps in through the south door;", "Caleb steps in;")))
case("C15 bắt VAO mà đoạn Shot không nhắc cửa", has(r, "C15", "Caleb"), r.stdout)
r = kn(fresh("c15b", spec=sp_mod(lambda sp: sp["shots"][2].update(kind="close-up"))))
case("C15 bắt VAO ở shot cận", has(r, "C15", "shot cận"), r.stdout)
r = kn(fresh("c15c"))
case("C15 đạt khi shot toàn có cửa trong mô tả", "C15" not in r.stdout, r.stdout)

# C16
r = kn(fresh("c16a", prompt=PROMPT + HEAD))
case("C16 đạt khi luật đếm người khớp In frame", "C16" not in r.stdout, r.stdout)
r = kn(fresh("c16b", prompt=PROMPT + HEAD.replace("shot 3: two (Nora, Caleb)", "shot 3: three (Nora, Caleb, Vivian)")))
case("C16 bắt luật đếm người lệch In frame shot 3", has(r, "C16", "shot 3"), r.stdout)
r = kn(fresh("c16c", prompt=PROMPT + "HARD RULES\n2. Exactly three people, never duplicated.\n"))
case("C16 bắt luật 'Exactly N people' cho cả video", has(r, "C16", "Exactly"), r.stdout)

# C17
box = [{"id": "NeedleBox", "bien_the": "", "loai": "DAO_CU", "kw": "needle box", "so_luong": 1, "duy_nhat": "Có", "nguon": "T1-1.A1", "hop": "-3.0,-0.2,-2.7,0.2"}]
r = kn(fresh("c17a", objects=box))
case("C17 bắt Nora với NeedleBox ở xa 1,7 m", has(r, "C17", "NeedleBox"), r.stdout)
r = kn(fresh("c17b", objects=[dict(box[0], hop="-1.5,-0.5,-1.2,0.5")]))
case("C17 đạt khi vật trong tầm với", "C17" not in r.stdout, r.stdout)

# C18
two = lambda sp: [sp["shots"][1]["in"][0]["person"].update(lh="holding the needle box"), sp["shots"][1]["in"].append(person("Vivian", 0, 0, lh="holding the needle box"))]
r = kn(fresh("c18a", spec=sp_mod(two)))
case("C18 bắt vật duy nhất nằm trong tay hai người", has(r, "C18", "NeedleBox"), r.stdout)

# C19
r = kn(fresh("c19a", spec=sp_mod(lambda sp: sp["shots"][0]["in"][0]["person"].update(rh="holding the needle box")), ledger=[l for l in base_ledger() if l["ma"] != "S004"]))
case("C19 bắt vật tự có trong tay không nguồn", has(r, "C19", "NeedleBox"), r.stdout)

# C20
led = base_ledger() + [ev("S005", 3, 9.0, "Nora", "PHAN_UNG", "S003", "turns her head", "steps in")]
r = kn(fresh("c20a", ledger=led))
case("C20 bắt phản ứng cách nguyên nhân 2,5 s", has(r, "C20", "2.5"), r.stdout)

# C21
r = kn(fresh("c21a", spec=sp_mod(lambda sp: sp["shots"][1]["in"][0]["person"].update(eyes="looking at Caleb"))))
case("C21 bắt Nora nhìn Caleb khi Caleb còn ngoài cảnh", has(r, "C21", "Caleb"), r.stdout)
r = kn(fresh("c21b", spec=sp_mod(lambda sp: sp["shots"][1]["in"][0]["person"].update(eyes="looking at Vivian"))))
case("C21 đạt khi nhìn người đang ở trong cảnh", "C21" not in r.stdout, r.stdout)

# C22
r = kn(fresh("c22a", prompt=PROMPT.replace("Nora picks up the needle box.", "Nora picks up the needle box."), spec=sp_mod(lambda sp: sp["shots"][1].update(action="Elaine says quietly: {Done.}")),
             present=[{"canh": "T1-1", "ten": "Nora", "tu_dau": "Có"}, {"canh": "T1-1", "ten": "Vivian", "tu_dau": "Có"}, {"canh": "T1-1", "ten": "Elaine", "tu_dau": "Có"},
                      {"canh": "T1-1", "ten": "Caleb", "tu_dau": "Không", "vao": "T1-1.A2"}]))
case("C22 bắt Elaine nói ngoài khung khi chưa từng có vị trí", has(r, "C22", "Elaine"), r.stdout)

# C14
import shutil
from openpyxl import load_workbook as _lw
p14 = os.path.join(tmp, "c14.xlsx"); build2(p14, False)
wbx = _lw(p14); wsx = wbx["Đặc tả"]
d2 = json.loads(wsx.cell(5, 2).value); d2["shots"][0]["in"][0]["person"]["name"] = "Caleb"; wsx.cell(5, 2).value = json.dumps(d2)
wbx.save(p14)
r = kn(p14)
case("C14 bắt Caleb cuối cảnh 1 rồi có mặt ở cảnh 2 không có ROI", has(r, "C14", "Caleb", "ROI"), r.stdout)
roi = [dict(ev("S001", 1, 2.0, "Caleb", "ROI", "T1-1.A1", "walks out of the hall", "stands", agent="Caleb"), canh="T1-1", clip="T1C01")]
pj = p14 + ".roi.json"; json.dump(roi, open(pj, "w", encoding="utf-8"))
run(os.path.join(S, "so_bo_canh.py"), "add", p14, "--tab", "trang-thai", "--json", pj)
r = kn(p14)
case("C14 bắt thêm thiếu VAO ở cảnh 2 khi đã có ROI", has(r, "C14", "VAO"), r.stdout)

# ---- ver 23 ---------------------------------------------------------------------------------------------------------
def add_stations(path, rec):
    from openpyxl import load_workbook
    wb = load_workbook(path)
    ws = wb["Thông tin cố định"] if "Thông tin cố định" in wb.sheetnames else wb.create_sheet("Thông tin cố định")
    r = ws.max_row + 1
    for nm, v in rec.items():
        ws.cell(r, 1, "Trạm máy Room"); ws.cell(r, 2, nm); ws.cell(r, 3, json.dumps(v)); r += 1
    wb.save(path)


def two_shot_spec(st1, st2, pos2=None):
    sp = base_spec()
    sp["shots"][0]["st"] = st1; sp["shots"][1]["st"] = st2
    sp["shots"][0]["in"] = [person("Nora", -1, 0), person("Vivian", 1, 0)]
    sp["shots"][1]["in"] = [person("Nora", -1, 0), person("Vivian", 1, 0)]
    return sp


ST = {"A": {"cam": [0, -5], "look": [0, 0]}, "B": {"cam": [0, 5], "look": [0, 0]}, "A2": {"cam": [2, -5], "look": [0, 0]}}
p = fresh("c23a", spec=two_shot_spec("A", "B")); add_stations(p, ST)
r = kn(p)
case("C23 bắt hai người đứng yên bị đảo trái phải khi máy nhảy qua trục", has(r, "C23", "Nora", "Vivian"), r.stdout)
p = fresh("c23b", spec=two_shot_spec("A", "A2")); add_stations(p, ST)
r = kn(p)
case("C23 đạt khi máy ở cùng phía đường nối", "C23" not in r.stdout, r.stdout)

BOXT = [{"id": "SigningTable", "bien_the": "", "loai": "CO_DINH", "kw": "signing table", "so_luong": 1, "duy_nhat": "Có", "nguon": "ANH_DA_DUYET", "hop": "0,-0.5,1,0.5"},
        {"id": "NeedleBox", "bien_the": "", "loai": "DAO_CU", "kw": "needle box", "so_luong": 1, "duy_nhat": "Có", "nguon": "T1-1.A1"}]
mv = lambda sp: (sp["shots"][0]["in"][0]["person"].update(xy=[-1, 0]), sp["shots"][1]["in"][0]["person"].update(xy=[3, 0]))
r = kn(fresh("c24a", spec=sp_mod(mv), objects=BOXT))
case("C24 bắt Nora đi thẳng xuyên bàn ký", has(r, "C24", "SigningTable"), r.stdout)
led = base_ledger() + [ev("S006", 2, 4.5, "Nora", "DI_CHUYEN", "T1-1.A1", "walks around the signing table", "walks around")]
r = kn(fresh("c24b", spec=sp_mod(mv), objects=BOXT, ledger=led))
case("C24 đạt khi Cách thức nói đi vòng", "C24" not in r.stdout, r.stdout)

led = base_ledger() + [dict(ev("S005", 3, 7.0, "Nora", "PHAN_UNG", "S003", "turns her head", "steps in"), canh="T1-2")]
r = kn(fresh("c25a", ledger=led))
case("C25 bắt phản ứng có nguyên nhân thuộc cảnh khác", has(r, "C25", "S003"), r.stdout)

led = base_ledger() + [ev("S005", 3, 9.0, "Nora", "PHAN_UNG", "S003", "turns her head", "steps in")]
p = fresh("w1", ledger=led)
r = kn(p, "--waive", "C20:S005:kịch bản cho phép, người dùng duyệt")
case("--waive có lý do: C20 thành NGOẠI LỆ, không còn ERROR C20", has(r, "NGOẠI LỆ") and "[ERROR] C20" not in r.stdout, r.stdout)
r = kn(p, "--waive", "C20:S005:")
case("--waive thiếu lý do bị từ chối", r.returncode == 1 and "thiếu lý do" in r.stdout, r.stdout)

# C12 mốc giây của từ khóa
P2 = PROMPT.replace("Caleb steps in through the south door;", "At 6.6 s Caleb steps in through the south door;")
r = kn(fresh("c12t_ok", prompt=P2))
case("C12 mốc: từ khóa ở 6,6 s khớp sổ 6,5 s thì không báo", "mốc" not in r.stdout, r.stdout)
led = [dict(e, giay=9.0) if e["ma"] == "S003" else e for e in base_ledger()]
r = kn(fresh("c12t_bad", prompt=P2, ledger=led))
case("C12 mốc: từ khóa ở 6,6 s mà sổ ghi 9 s thì báo lệch", has(r, "C12", "mốc"), r.stdout)

led = base_ledger() + [ev("S007", 3, 7.0, "Nora", "PHAN_UNG", "CAN_BO_SUNG", "turns her head", "steps in")]
r = kn(fresh("draftleft", ledger=led))
case("C06 bắt dòng nháp còn CAN_BO_SUNG", has(r, "C06", "CAN_BO_SUNG"), r.stdout)
p = fresh("tatca")
r = run(os.path.join(S, "kiem_tat_ca.py"), "--xlsx", p)
case("kiem_tat_ca in bảng tổng hợp đủ 7 cổng", r.stdout.count("kiem_") + r.stdout.count("so_thoai") >= 7 and "TỔNG HỢP" in r.stdout, r.stdout + r.stderr)
r = run(os.path.join(S, "so_bo_canh.py"), "draft-trang-thai", fresh("draft2"), "--out", os.path.join(tmp, "nhap.json"))
case("draft-trang-thai nháp từ sự kiện moves của Đặc tả", "Đã nháp 1 dòng" in r.stdout, r.stdout + r.stderr)

p = fresh("e26")
bc = os.path.join(tmp, "bc.json"); json.dump([{"ma": "V1", "dia_diem": "Room", "tien_to": "Room", "canh": "T1-1", "lighting": "Lighting: x"}], open(bc, "w", encoding="utf-8"))
run(os.path.join(S, "so_bo_canh.py"), "add", p, "--tab", "bien-the", "--json", bc)
r = run(os.path.join(S, "kiem_prompt.py"), "--xlsx", p)
case("E26 bắt prompt thiếu LAYOUT LOCK khi file có Sổ bối cảnh", "E26" in r.stdout, r.stdout[-500:])

# ---- sửa lỗi sau lần dựng ValoisHeir tập 1 (ver 23, bản vá) ----
sys.path.insert(0, S)
import bo_canh_lib as _L, sinh_prompt as _SP, kiem_nhan_qua as _KN, layout_lock as _LK
_pr = "SPATIAL LOCK\nShot 1 (0.0-3.0 s): wide. In frame: x\n\nTIMELINE\n0-3s | Shot 1, wide. Camera: x.\nAt 1 s she draws out a folded red sheet.\n\nSOUND\nfoo"
case("shots_of nối đoạn TIMELINE vào đoạn Shot (T01 thấy hành động)", "draws out" in _L.shots_of(_pr).get(1, ""), str(_L.shots_of(_pr)))
case("visible_names nhận In frame cận mặt viết là chuỗi", _SP.visible_names("Nora's face three-quarter front, red hair", {"Nora": "x"}) == ["Nora"])
case("headcount_rule đọc số 0 (shot chèn không người)", _KN.headcount_rule("People visible per shot, no more and no fewer: shot 1: 0; shot 2: two (A, B). Nobody is x")[1][0] == 0)
case("lead_names nhận chuỗi", _KN.lead_names("Nora's face", {"Nora"}) == {"Nora"})
_o = [{"bien_the": "", "kw": "rug", "loai": "CO_DINH", "hop": "0,0,1,1", "mat": "N,E,S,W", "duy_nhat": "", "vi_tri_dung": "", "vung": ""}]
_v = [{"ma": "V", "lighting": "", "vung_cam": "[]"}]
case("LAYOUT LOCK bỏ câu rỗng của vật đủ 4 mặt tiếp cận", not (_LK.build_lock(_v, _o, "V") or {"lines": ["x"]})["lines"], str(_LK.build_lock(_v, _o, "V")))

print("\nTẤT CẢ ĐẠT" if not bad else f"\n{bad} ca hỏng")
sys.exit(1 if bad else 0)
