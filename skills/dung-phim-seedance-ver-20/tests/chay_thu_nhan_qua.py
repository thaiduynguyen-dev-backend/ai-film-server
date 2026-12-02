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
    s3 = shot(3, 6.0, 9.0, "wide shot of the room", [person("Nora", -1, 0, pose="sitting on the stool"), person("Caleb", 1.5, -2)])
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
r = kn(fresh("c05c", objects=obj, ledger=base_ledger() + [ev("S006", 3, 6.5, "SouthDoor", "DOI_TRANG_THAI", "S003", "swings open", "steps in", agent="Caleb")]))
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

print("\nTẤT CẢ ĐẠT" if not bad else f"\n{bad} ca hỏng")
sys.exit(1 if bad else 0)
