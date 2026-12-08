# -*- coding: utf-8 -*-
"""Thử ver 26 và 27: kiem_lean (L01 đến L07, V11) trên prompt lean của ValoisHeir (tests/fixtures/lean_v8.json) và các biến thể sai cố ý.
Chạy: python tests/chay_thu_ver27.py (thoát mã 1 nếu có ca hỏng)."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import kiem_lean as KL
fx = json.load(open(os.path.join(HERE, "fixtures", "lean_v8.json"), encoding="utf-8"))
ST = {k: {kk: tuple(vv) for kk, vv in v.items()} for k, v in fx["stations"].items()}
OB = fx["objs"]
bad = 0


def case(name, cond, info=""):
    global bad
    print(("OK  " if cond else "HỎNG"), name, "" if cond else str(info)[-400:])
    bad += (not cond)


def codes(clip, text=None, mut=None):
    c = fx["clips"][clip]
    spec = json.loads(json.dumps(c["spec"]))
    t = text if text is not None else c["prompt"]
    if mut:
        mut(spec)
    return [x[0] for x in KL.check_lean(t, spec, ST, OB)]


for cid in ("T1C03", "T1C06", "T1C07"):
    r = KL.check_lean(fx["clips"][cid]["prompt"], fx["clips"][cid]["spec"], ST, OB)
    case(f"{cid} lean đạt", r == [], r)
p3 = fx["clips"]["T1C03"]["prompt"]
# V11: lỗi thật ở clip 3 (Julian đã bước ra nhưng khung cuối ghi sát bàn)
bad_final = p3.replace("Julian, a short distance in front of Elena and away from the table, chest square to her, arms at his sides", "Julian in the middle at the table's south edge, arms at his sides")
case("V11 bắt Julian bước ra nhưng khung cuối ghi sát bàn", "V11" in codes("T1C03", bad_final))
case("V11 bắt 'behind the table'", "V11" in codes("T1C03", p3.replace("nobody behind it or between it", "nobody behind the table or between it")))
case("V11 bắt máy sai phía", "V11" in codes("T1C03", p3.replace("on the east side of the room looking west", "on the west side of the room looking east")))
case("V11 bắt thứ tự trái-phải sai", "V11" in codes("T1C03", p3.replace("From left to right in the frame: Elena,", "From left to right in the frame: Chloe, Julian, Elena;").replace("Julian, a short", "Julian x, a short")))
case("V11 bắt thiếu 'nobody behind'", "V11" in codes("T1C03", p3.replace("nobody behind it or between it and the north wall", "")))
case("L03 bắt thời lượng lẻ", "L03" in codes("T1C03", p3.replace("Shot 3, 3 s:", "Shot 3, 2.6 s:")))
case("L03 bắt tiêu đề kiểu từ-đến", "L03" in codes("T1C03", p3.replace("Shot 5, 3 s:", "Shot 5 (7-10 s):")))
case("L02 bắt prompt quá dài", "L02" in codes("T1C03", p3 + " x" * 800))
case("L01 bắt khối cũ START STATE", "L01" in codes("T1C03", p3.replace("AUDIO", "START STATE\nx\n\nAUDIO", 1)))
case("L04 bắt thoại bị sửa", "L04" in codes("T1C03", p3.replace("Your family name is stolen", "Your family name is gone")))
case("L05 bắt thiếu dòng khung cuối", "L05" in codes("T1C03", p3.replace("reference for the positions and state of the characters", "last frame")))
case("L06 bắt thiếu câu im lặng", "L06" in codes("T1C03", p3.replace("All speech is finished before 13.2 s", "x")))
case("L06 bắt X muộn hơn đuôi", "L06" in codes("T1C03", p3.replace("13.2", "14").replace("13.2", "14")))
case("L07 bắt @ trong SHOTS", "L07" in codes("T1C03", p3.replace("background: the location image PhongkySau", "background @PhongkySau", 1)))
case("L07 bắt ảnh dùng trong shot mà REFERENCES không có", "L07" in codes("T1C03", p3.replace("the location image PhongkyMaster", "the location image PhongkyXyz")))
case("L09 bắt dòng mở đầu còn 9:16 và số giây", "L09" in codes("T1C03", p3.replace("Live-action film look, 6 hard cuts", "Live-action film look, vertical 9:16, 15 seconds, 6 hard cuts", 1)))
case("L09 bắt thiếu câu tóm tắt trong spec", "L09" in codes("T1C03", mut=lambda sp: sp["lean"].pop("summary")))
case("L09 bắt câu tóm tắt không có trong prompt", "L09" in codes("T1C03", mut=lambda sp: sp["lean"].__setitem__("summary", "Something else entirely.")))
case("dòng nhân vật giữ 'ignore the background'", "clothing exactly as in the image; ignore the background." in p3)
case("clip cuối không đuôi không cần V11/L06", codes("T1C07") == [])
print("\n" + (" TẤT CẢ ĐẠT" if not bad else f" {bad} CA HỎNG"))
sys.exit(1 if bad else 0)
