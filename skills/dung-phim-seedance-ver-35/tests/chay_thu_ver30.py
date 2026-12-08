# -*- coding: utf-8 -*-
"""Thử ver 30: lean có khối ON-SCREEN TEXT (L10), hiệu ứng < >, "(No music)", dialogue_language, summary. Chạy: python tests/chay_thu_ver30.py"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import sinh_prompt as SP, kiem_lean as KL
bad = 0


def case(name, cond, info=""):
    global bad
    print(("OK  " if cond else "HỎNG"), name, "" if cond else str(info)[-300:])
    bad += (not cond)


world = {"ids": {"Nora": "@Nora: her face, hairstyle and clothing exactly as in the image; ignore the background."}, "lean_style": "Fully enclosed room, no sky."}
shots = [{"n": 1, "t0": 0, "t1": 3, "kind": "close-up", "desc": "close-up of Nora", "action": "Nora looks up.", "cam": "slow push-in", "st": "X"}]


def build(mut=None):
    c = {"clip": "T1C01", "dur": 3, "refs": ["Nora"], "sound": "Effects: <a door creaks> at 0.5 s, <a bell rings> at 2 s. Natural English.",
         "lean": {"summary": "Nora looks up in the hall.", "cont": "Exactly one person."},
         "text_on_screen": [{"code": "TXT-01", "where": "the paper note", "text": "PAYDAY: NEXT FRIDAY"}]}
    if mut:
        mut(c)
    errs = []
    return SP.lean_text(c, world, shots, [], errs), errs


t, e = build()
case("lean_text không lỗi", e == [], e)
case("không còn 9:16 hay số giây ở dòng mở đầu", not re.search(r"9:16|\d+ seconds", t.split("\n")[0]), t.split("\n")[0])
case("có câu tóm tắt ngay sau dòng mở đầu", "Nora looks up in the hall." in t.split("\n")[0])
case("dòng nhân vật giữ ignore the background", "ignore the background" in t)
case("khối ON-SCREEN TEXT nằm giữa SHOTS và AUDIO", t.index("SHOTS") < t.index("ON-SCREEN TEXT") < t.index("AUDIO"))
m0 = re.search(r"(?:^|\n)ON-SCREEN TEXT[^\n]*\n(.*?)(?:\n\s*\n|\Z)", t, re.S)   # cùng regex với so_thoai.py
case("so_thoai đọc được dòng chữ trên hình của lean", m0 and re.match(r'^\s*(\S+)\s*\|[^|]*\|\s*"(.+)"\s*$', m0.group(1).splitlines()[1]), m0 and m0.group(1))
case("mỗi hiệu ứng một cặp < >", "Effects: <a door creaks at 0.5 s>, <a bell rings at 2 s>." in t, t[t.index("AUDIO"):])
case("nhạc ghi (No music)", "(No music)" in t)
t2, _ = build(lambda c: c.pop("text_on_screen"))
case("không có chữ thì không có khối", "ON-SCREEN TEXT" not in t2)
t3, _ = build(lambda c: c["lean"].__setitem__("dialogue_language", "American English"))
case("dialogue_language ghi vào AUDIO", "Dialogue language: American English." in t3 and "in English" not in t3.split("AUDIO")[1])
_, e4 = build(lambda c: c["lean"].pop("summary"))
case("thiếu summary báo lỗi", any("summary" in x for x in e4), e4)
fx = json.load(open(os.path.join(HERE, "fixtures", "lean_v8.json"), encoding="utf-8"))
ST = {k: {kk: tuple(vv) for kk, vv in v.items()} for k, v in fx["stations"].items()}
c3 = fx["clips"]["T1C03"]
def codes(text, mut=None):
    sp = json.loads(json.dumps(c3["spec"]))
    if mut: mut(sp)
    return [x[0] for x in KL.check_lean(text, sp, ST, fx["objs"])]
case("fixture T1C03 đạt kể cả L10", codes(c3["prompt"]) == [], codes(c3["prompt"]))
blk = 'ON-SCREEN TEXT\nRender each text below exactly as written, letter by letter, in clean legible print, on the named object; no other text appears anywhere in the video.\nTXT-01 | the red asset freeze order sheet | "ASSET FREEZE ORDER: VALOIS TRUST"\n\n'
case("L10 bắt thiếu khối", "L10" in codes(c3["prompt"].replace(blk, "")))
case("L10 bắt sai chữ", "L10" in codes(c3["prompt"].replace("VALOIS TRUST\"\n", "VALOIS TRUSTS\"\n")))
case("L10 bắt khối thừa khi spec không có chữ", "L10" in codes(c3["prompt"], lambda sp: sp.pop("text_on_screen")))
case("L10 bắt khối sai chỗ (sau AUDIO)", "L10" in codes(c3["prompt"].replace(blk, "") + "\n\n" + blk))
print("\n" + (" TẤT CẢ ĐẠT" if not bad else f" {bad} CA HỎNG"))
sys.exit(1 if bad else 0)
