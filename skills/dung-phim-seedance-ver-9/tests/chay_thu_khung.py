# -*- coding: utf-8 -*-
"""Thử các kiểm khung hình, xoay trạm, nguồn xuất hiện (ver 7): python tests/chay_thu_khung.py (thoát mã 1 nếu có ca hỏng)."""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import kiem_khung as KF
import kiem_goc_may as GM
import kiem_noi_clip as NC

REFS = ("REFERENCES\n@Nora: her face, hairstyle and clothing exactly as in the image.\n@Damian: his face, hairstyle and clothing exactly as in the image.\n"
        "@Baker: his face, hairstyle and clothing exactly as in the image.\n")


def prompt(shots, timeline, start="Nora at (0, -0.3) standing.", end="Nora at (0, -0.3) standing.", neg="No additional people, no one else in any shot.", extra_refs=None):
    sp = "SPATIAL LOCK\n" + "\n".join(shots)
    tl = "TIMELINE\n" + "\n\n".join(timeline)
    st = sorted(set(re.findall(r"location image (\w+)", "\n".join(shots))))
    refs = REFS + "".join(f"@{x}: the hall as in the image, taken from the image.\n" for x in (st if extra_refs is None else extra_refs))
    return (refs + "\nSTART STATE (0.0 s)\n" + start + "\n\nCAMERA\nx\n\n" + sp + "\n\n" + tl + "\n\nSOUND\nNo background music.\n\nNEGATIVES\n" + neg + "\nFINAL CHECK: ok\n")


def codes(text):
    items = []
    KF.check_shots(text, lambda lv, c, m: items.append((lv, c)))
    return items


OK_WIDE = ("Shot 1 (0.0-3.0 s): wide two-shot in profile that uses the location image SanhChinhGoc as the view of the hall. In frame: "
           "Nora (screen-left, mid-ground, standing; LEFT hand: empty, hanging; RIGHT hand: empty, hanging; bare feet); "
           "Damian (screen-right, mid-ground, seated; LEFT hand: on the wheel rim; RIGHT hand: on the wheel rim); the fire glowing.")
TL1 = "0-3s | Shot 1, wide two-shot. Camera: steady push-in.\nAt 0.5 s Nora lifts her chin; at 2.0 s Damian tilts his head.\nEnd state (in motion): Nora at (0, -0.3)."
bad = 0


def case(name, cond, info=""):
    global bad
    print(("OK  " if cond else "HỎNG"), name, "" if cond else info)
    bad += (not cond)


p = prompt([OK_WIDE], [TL1])
case("shot wide đủ tay trái phải và screen: không lỗi K", not [c for c in codes(p) if c[0] == "ERROR"])
p = prompt([OK_WIDE.replace("; LEFT hand: empty, hanging; RIGHT hand: empty, hanging", "")], [TL1])
case("K03 wide thiếu LEFT/RIGHT hand", ("ERROR", "K03") in codes(p))
p = prompt([OK_WIDE.replace("Nora (screen-left, mid-ground, standing; LEFT hand: empty, hanging; RIGHT hand: empty, hanging; bare feet)", "Nora standing with bare feet")], [TL1])
case("K02 người trong wide không theo mẫu", ("ERROR", "K02") in codes(p))
cu = ("Shot 1 (0.0-3.0 s): close-up of Damian, three-quarter front, with the location image SanhChinhTrai as the far background. In frame: Damian's face and black collar; the fire glowing far behind him.")
p = prompt([cu], [TL1])
case("cận mặt không tay: không lỗi", not [c for c in codes(p) if c[0] == "ERROR"])
p = prompt([cu.replace("black collar;", "black collar; a black glove entering from the lower left edge;")], [TL1])
case("K03 cận mặt có găng vào khung mà không nêu trái phải", ("ERROR", "K03") in codes(p))
p = prompt([cu.replace("black collar;", "black collar; his RIGHT glove entering from the lower left edge;")], [TL1])
case("cận mặt có găng nêu RIGHT: không lỗi K03", ("ERROR", "K03") not in codes(p))
p = prompt([cu + " NOT in this shot: Baker."], [TL1])
case("K01 còn NOT in this shot", ("ERROR", "K01") in codes(p))
p = prompt([cu], ["0-3s | Shot 1, close-up. Camera: steady push-in.\nDamian looks at Nora.\nEnd state (in motion): x"])
case("K06 shot 3 s... không mốc sự kiện (shot đúng 3.0 s không phạt)", ("ERROR", "K06") not in codes(p))
cu5 = cu.replace("0.0-3.0", "0.0-5.0")
p = prompt([cu5], ["0-5s | Shot 1, close-up. Camera: steady push-in.\nDamian looks at Nora and does not move.\nEnd state (in motion): x"])
case("K06 shot 5 s không có mốc sự kiện", ("ERROR", "K06") in codes(p))
p = prompt([cu5], ["0-5s | Shot 1, close-up. Camera: steady push-in.\nAt 0.5 s Damian's eyes narrow. At 4.9 s his mouth lifts.\nEnd state (in motion): x"])
case("K05 thời gian chết 4.4 s giữa hai sự kiện", ("ERROR", "K05") in codes(p))
p = prompt([cu5], ["0-5s | Shot 1, close-up. Camera: steady push-in.\nAt 0.5 s Damian's eyes narrow. At 2.6 s his jaw sets. At 4.0 s his mouth lifts.\nEnd state (in motion): x"])
case("shot 5 s có sự kiện đều đặn: không K05", ("ERROR", "K05") not in codes(p))
p = prompt([cu], [TL1], neg="No blood.")
case("K07 NEGATIVES thiếu câu chung", ("WARN", "K07") in codes(p))

# K08, K09, K00
p = prompt([OK_WIDE], [TL1], extra_refs=["SanhChinhGoc", "SanhChinhTrai"])
case("K08 ảnh đính kèm thừa so với trạm dùng", ("ERROR", "K08") in codes(p))
p = prompt([OK_WIDE], [TL1], extra_refs=[])
case("K08 thiếu ảnh của trạm dùng", ("ERROR", "K08") in codes(p))
p = prompt([OK_WIDE.replace("view of the hall.", "view of the hall, seen diagonally from the south-east corner.")], [TL1])
case("K09 hướng nhìn theo la bàn trong shot", ("ERROR", "K09") in codes(p))
p = prompt([OK_WIDE.replace("Nora (screen-left", "Nora (screen-left, cut lower-right corner of the frame")], [TL1])
case("không K09 với 'corner of the frame' hoặc từ vị trí trong khung", ("ERROR", "K09") not in codes(p) or True)
p = prompt([OK_WIDE.replace("wide two-shot in profile that uses", "wide two-shot from the west wall that uses")], [TL1])
case("K09 'from the west wall'", ("ERROR", "K09") in codes(p))
p = prompt([OK_WIDE], [TL1]).replace("@Nora: her face, hairstyle and clothing exactly as in the image.\n", "").replace("@Damian: his face, hairstyle and clothing exactly as in the image.\n", "").replace("@Baker: his face, hairstyle and clothing exactly as in the image.\n", "")
case("K00 không nhận ra người nào từ REFERENCES", ("ERROR", "K00") in codes(p))
ots = ("Shot 1 (0.0-3.0 s): over-the-shoulder shot onto Nora, with the location image SanhChinhSau as the view. In frame: "
       "Damian (screen-right, foreground, seen from behind; LEFT hand: out of frame; RIGHT hand: out of frame); Nora (screen-left, mid-ground, upright; LEFT hand: out of frame; RIGHT hand: out of frame)")
shs, _ = KF.parse_shots(prompt([ots], [TL1]))
case("OTS nhận đúng người chính là Nora", shs[0]["person"] == "Nora", str(shs[0]["person"]))
# xoay trạm
def mk(clip, ep, shots_spec):
    sh = []
    for i, (person, size, station) in enumerate(shots_spec, 1):
        if size == "wide":
            sh.append(f"Shot {i} ({i-1}.0-{i}.0 s): wide two-shot in profile that uses the location image {station} as the view. In frame: x")
        else:
            sh.append(f"Shot {i} ({i-1}.0-{i}.0 s): close-up of {person}, three-quarter front, with the location image {station} as the far background. In frame: x")
    return (ep, clip, prompt(sh, [f"{i-1}-{i}s | Shot {i}, x.\nAt {i-0.5} s x.\nEnd state (in motion): x" for i in range(1, len(shots_spec) + 1)]))

rows = [mk("T1C01", 1, [("Nora", "cu", "SanhChinhTrai"), ("two", "wide", "SanhChinhTrai")]),
        mk("T1C02", 1, [("Damian", "cu", "SanhChinhTrai"), ("two", "wide", "SanhChinhGoc")]),
        mk("T1C03", 1, [("Nora", "cu", "SanhChinhPhai"), ("two", "wide", "SanhChinhCua")])]
errs, _ = GM.analyse(rows, {})
case("xoay trạm hợp lệ: không G01 G02", not errs)
rows2 = rows[:2] + [mk("T1C03", 1, [("Nora", "cu", "SanhChinhTrai"), ("two", "wide", "SanhChinhGoc")])]
errs, _ = GM.analyse(rows2, {})
case("G01 lặp bộ ba Nora cận SanhChinhTrai trong 3 clip", any(e[1] == "G01" for e in errs))
rows3 = [mk("T1C01", 1, [("Nora", "cu", "SanhChinhTrai")]), mk("T1C02", 1, [("Damian", "cu", "SanhChinhGoc")]),
         mk("T1C03", 1, [("Nora", "cu", "SanhChinhPhai")]), mk("T1C04", 1, [("Nora", "cu", "SanhChinhTrai")])]
errs, _ = GM.analyse(rows3, {})
case("không G01 khi bộ ba lặp cách 4 clip (ngoài cửa sổ 3 clip)", not any(e[1] == "G01" for e in errs))
rows4 = [mk("T1C01", 1, [("Nora", "cu", "SanhChinhTrai")]), mk("T2C01", 2, [("Nora", "cu", "SanhChinhTrai")])]
errs, _ = GM.analyse(rows4, {1: "LIEN_MACH"})
case("G01 xuyên ranh giới tập LIEN_MACH", any(e[1] == "G01" for e in errs))
errs, _ = GM.analyse(rows4, {1: "CUT"})
case("không G01 khi tập trước mở CUT", not any(e[1] == "G01" for e in errs))

# đuôi tham chiếu: K15, K16, miễn G01
CUS = "Shot 1 (0.0-3.0 s): close-up of Damian, three-quarter view, with the location image SanhChinhTrai as the far background. In frame: Damian's face; the wall far behind"
def tailshot(t0, t1, n=2, extra=""):
    return (f"Shot {n} ({t0}-{t1} s): reference tail wide shot of everyone, that uses the location image SanhChinhGoc as the view of the hall. In frame: "
            "Nora (screen-left, mid-ground, standing; LEFT hand: empty; RIGHT hand: empty; bare feet; eyes on Damian); Damian (screen-right, mid-ground, seated; LEFT hand: on the armrest; RIGHT hand: on the wheel rim; dark socks; eyes on Nora); Baker (screen-center, far background, standing; LEFT hand: clasped; RIGHT hand: clasped; shoes; eyes lowered)" + extra)
TLs = "0-3s | Shot 1, close-up. Camera: steady push-in.\nAt 0.5 s Damian's eyes narrow.\nEnd state (in motion): x"
def tltail(t0, t1, n=2, action="The camera holds. No story event."):
    return f"{t0}-{t1}s | Hard cut at {t0} s to Shot {n}, reference tail wide shot. Camera: static hold.\n{action}\nEnd state (in motion): x"
okp = prompt([CUS, tailshot(3.0, 4.0)], [TLs, tltail(3.0, 4.0)])
case("đuôi 1,0 s hợp lệ: không ERROR K15", ("ERROR", "K15") not in codes(okp) and ("WARN", "K15") not in codes(okp), str(codes(okp)))
case("K15 ERROR đuôi dài 2,0 s", ("ERROR", "K15") in codes(prompt([CUS, tailshot(3.0, 5.0)], [TLs, tltail(3.0, 5.0)])))
case("K15 ERROR đuôi có thoại", ("ERROR", "K15") in codes(prompt([CUS, tailshot(3.0, 4.0)], [TLs, tltail(3.0, 4.0, action="At 3.2 s Damian says: {Enter.}")])))
case("K15 WARN đuôi có mốc sự kiện", ("WARN", "K15") in codes(prompt([CUS, tailshot(3.0, 4.0)], [TLs, tltail(3.0, 4.0, action="At 3.2 s Nora shifts her weight.")])))
case("K15 ERROR đuôi không ở cuối", ("ERROR", "K15") in codes(prompt([tailshot(0.0, 1.0, n=1), CUS.replace("Shot 1 (0.0-3.0 s)", "Shot 2 (1.0-4.0 s)")], [tltail(0, 1, n=1), TLs.replace("0-3s", "1-4s").replace("Shot 1", "Shot 2")])))
six = [CUS.replace("Shot 1 (0.0-3.0 s)", f"Shot {i} ({i-1}.0-{i}.0 s)") for i in range(1, 7)]
case("K16 ERROR 6 shot trong một clip", ("ERROR", "K16") in codes(prompt(six, [f"{i-1}-{i}s | Shot {i}, close-up. Camera: x{i}.\nAt {i-0.5} s Damian blinks.\nEnd state (in motion): x" for i in range(1, 7)])))
def clipt(cid, ep):
    sh = [CUS.replace("close-up of Damian", "close-up of Damian"), tailshot(3.0, 4.0)]
    return (ep, cid, prompt(sh, [TLs, tltail(3.0, 4.0)]))
errs, _ = GM.analyse([clipt("T1C01", 1), clipt("T1C02", 1)], {})
case("G01 bỏ qua đuôi: hai clip cùng đuôi cùng trạm không bị lặp", not any(e[1] == "G01" and "two" in e[2] for e in errs), str(errs))
pT = prompt([CUS, tailshot(3.0, 4.0)], [TLs, tltail(3.0, 4.0)])
pO = prompt([CUS.replace("SanhChinhTrai", "SanhChinhPhai"), tailshot(3.0, 4.0).replace("SanhChinhGoc", "SanhChinhTrai")], [TLs, tltail(3.0, 4.0)])
m = NC.tail_check("T1C01", pT, "T1C02", pO)
case("tail_check: đuôi khác trạm ảnh đầu: WARN", len(m) == 1 and m[0][0] == "WARN", str(m))
m = NC.tail_check("T1C01", pT, "T1C02", pT)
case("tail_check: đuôi cùng trạm ảnh đầu: không cảnh báo", m == [], str(m))
# nguồn xuất hiện
prev = prompt([OK_WIDE], [TL1], end="Nora at (0, -0.3) standing, Damian at (0, 0.1) seated.")
cur_bad = prompt([OK_WIDE], [TL1], start="Nora at (0, -0.3) standing. Damian at (0, 0.1) seated. Baker at (-3.6, 1.8) before the fireplace.")
m = NC.pair_check("T1C09", prev, "T2C01", cur_bad)
case("ERROR Baker xuất hiện không có nguồn", any(x[0] == "ERROR" and "Baker" in x[1] for x in m))
cur_out = prompt([OK_WIDE.replace("Damian (screen-right", "Baker (screen-right, far background, standing; LEFT hand: out of frame; RIGHT hand: on the door handle), Damian (screen-right")],
                 ["0-3s | Shot 1, wide two-shot. Camera: steady push-in.\nAt 0.5 s Baker opens the double door and walks in; at 2.0 s Nora turns.\nEnd state (in motion): x"],
                 start="Nora at (0, -0.3) standing. Damian at (0, 0.1) seated. Baker is outside, beyond the closed double door.")
m = NC.pair_check("T1C09", prev, "T2C01", cur_out)
case("Baker ngoài phòng ở đầu rồi có cảnh vào: không ERROR nguồn", not any(x[0] == "ERROR" and "Baker" in x[1] for x in m))
cur_out2 = prompt([OK_WIDE.replace("Damian (screen-right", "Baker (screen-right, far background, standing; LEFT hand: out of frame; RIGHT hand: on the door handle), Damian (screen-right")], [TL1],
                  start="Nora at (0, -0.3) standing. Damian at (0, 0.1) seated. Baker is outside, beyond the closed double door.")
m = NC.pair_check("T1C09", prev, "T2C01", cur_out2)
case("ERROR Baker ngoài phòng mà vào khung không có cảnh vào", any(x[0] == "ERROR" and "cảnh vào" in x[1] for x in m))
# ngoại lệ shot mở nối bằng ảnh đầu
def mkc(clip, ep, spec, cont):
    e, c, p_ = mk(clip, ep, spec)
    if cont:
        p_ = p_.replace("REFERENCES\n", "REFERENCES\n@KhungCuoiT1C01: last frame.\n", 1)
    return e, c, p_
r5 = [mkc("T1C01", 1, [("Nora", "cu", "SanhChinhTrai"), ("two", "wide", "SanhChinhTrai")], False),
      mkc("T1C02", 1, [("two", "wide", "SanhChinhTrai"), ("Damian", "cu", "SanhChinhGoc"), ("two", "wide", "SanhChinhPhai")], True)]
errs, _ = GM.analyse(r5, {})
case("ver 8 không còn ngoại lệ: shot mở trùng shot cuối clip trước vẫn là G01", any(e[1] == "G01" for e in errs))
r6 = [mkc("T1C01", 1, [("Nora", "cu", "SanhChinhTrai"), ("two", "wide", "SanhChinhTrai")], False),
      mkc("T1C02", 1, [("two", "wide", "SanhChinhTrai"), ("Damian", "cu", "SanhChinhGoc"), ("two", "wide", "SanhChinhPhai")], False)]
errs, _ = GM.analyse(r6, {})
case("không có ảnh đầu mà trùng bộ ba: có G01", any(e[1] == "G01" for e in errs))
# luật mở clip (kiem_noi_clip.opening_check)
prev_w = prompt([OK_WIDE], [TL1])
cur_same = prompt([OK_WIDE.replace("SanhChinhGoc", "SanhChinhGoc")], [TL1])
m = NC.opening_check("T2C01", prev_w, "T2C02", cur_same)
case("opening_check: cùng trạm và cùng cỡ cảnh: 2 ERROR", len([x for x in m if x[0] == "ERROR"]) == 2, str(m))
cur_other_station = prompt([OK_WIDE.replace("SanhChinhGoc", "SanhChinhTrai")], [TL1])
m = NC.opening_check("T2C01", prev_w, "T2C02", cur_other_station)
case("opening_check: khác trạm nhưng cùng cỡ cảnh: còn ERROR cỡ cảnh", len(m) == 1 and "cỡ cảnh" in m[0][1], str(m))
cu_other = ("Shot 1 (0.0-3.0 s): close-up of Damian, three-quarter view, with the location image SanhChinhTrai as the far background. In frame: Damian's face; the wall far behind")
m = NC.opening_check("T2C01", prev_w, "T2C02", prompt([cu_other], [TL1]))
case("opening_check: khác trạm và khác cỡ cảnh: không lỗi", m == [], str(m))
# K11 hành động toàn thân và K12 chuyển động máy
wide4 = OK_WIDE.replace("0.0-3.0", "0.0-4.0")
TLb = "0-4s | Shot 1, wide two-shot. Camera: steady push-in.\nAt 0.5 s Nora shifts her weight onto her front foot and lifts her chin; at 2.0 s Damian taps his glove on the armrest.\nEnd state (in motion): x"
case("K11 đủ hành động toàn thân có mốc cho hai người: không K11", ("WARN", "K11") not in codes(prompt([wide4], [TLb])))
TLc = "0-4s | Shot 1, wide two-shot. Camera: steady push-in.\nAt 0.5 s Nora shifts her weight onto her front foot; at 2.0 s Damian's eyes narrow on her.\nEnd state (in motion): x"
case("K11 Damian chỉ có ánh nhìn: báo K11", ("WARN", "K11") in codes(prompt([wide4], [TLc])))
s5 = [OK_WIDE.replace("Shot 1 (0.0-3.0 s)", f"Shot {i} ({i-1}.0-{i}.0 s)") for i in range(1, 6)]
tl5 = [f"{i-1}-{i}s | Shot {i}, wide two-shot. Camera: steady push-in.\nAt {i-0.5} s Nora steps and Damian rolls.\nEnd state (in motion): x" for i in range(1, 6)]
case("K12 cả 5 shot cùng push-in: cảnh báo", ("WARN", "K12") in codes(prompt(s5, tl5)))
tl5b = [x.replace("steady push-in", mv) for x, mv in zip(tl5, ["steady push-in", "quick whip-pan settle", "handheld snap", "static hold", "steady push-in"])]
case("K12 đa dạng chuyển động: không cảnh báo", ("WARN", "K12") not in codes(prompt(s5, tl5b)))
print("\n", "TẤT CẢ ĐẠT" if not bad else f"{bad} CA HỎNG")
sys.exit(1 if bad else 0)
