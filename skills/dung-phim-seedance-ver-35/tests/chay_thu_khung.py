# -*- coding: utf-8 -*-
"""Thử các kiểm khung hình, vị trí, đuôi, nhịp (ver 17): python tests/chay_thu_khung.py (thoát mã 1 nếu có ca hỏng)."""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import kiem_khung as KF
import kiem_nhip as NH
import kiem_prompt as KP
import kiem_noi_clip as NC

REFS = ("REFERENCES\n@Nora: her face, hairstyle and clothing exactly as in the image.\n@Damian: his face, hairstyle and clothing exactly as in the image.\n"
        "@Baker: his face, hairstyle and clothing exactly as in the image.\n")


def prompt(shots, timeline, start="Nora standing.", end="Nora standing.", neg="No additional people, no one else in any shot.", extra_refs=None):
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
TL1 = "0-3s | Shot 1, wide two-shot. Camera: steady push-in.\nAt 0.5 s Nora lifts her chin; at 2.0 s Damian tilts his head.\nEnd state (in motion): Nora standing."
bad = 0


def case(name, cond, info=""):
    global bad
    print(("OK  " if cond else "HỎNG"), name, "" if cond else info)
    bad += (not cond)



def errs(p):
    return [c for c in codes(p) if c[0] == "ERROR"]


def has(p, code):
    return ("ERROR", code) in codes(p)


p = prompt([OK_WIDE], [TL1])
case("shot wide đủ tay trái phải và screen: không lỗi", not errs(p), str(errs(p)))
case("mọi mức báo cáo đều là ERROR (không còn WARN/INFO)", all(c[0] == "ERROR" for c in codes(prompt([OK_WIDE], [TL1], neg="No blood."))))
case("K03 wide thiếu LEFT/RIGHT hand", has(prompt([OK_WIDE.replace("; LEFT hand: empty, hanging; RIGHT hand: empty, hanging", "")], [TL1]), "K03"))
case("K02 người trong wide không theo mẫu", has(prompt([OK_WIDE.replace("Nora (screen-left, mid-ground, standing; LEFT hand: empty, hanging; RIGHT hand: empty, hanging; bare feet)", "Nora standing with bare feet")], [TL1]), "K02"))
cu = "Shot 1 (0.0-3.0 s): close-up of Damian, three-quarter front, with the location image SanhChinhTrai as the far background. In frame: Damian's face and black collar; the fire glowing far behind him."
case("cận mặt không tay: không lỗi", not errs(prompt([cu], [TL1])))
case("K03 cận mặt có găng vào khung mà không nêu trái phải", has(prompt([cu.replace("black collar;", "black collar; a black glove entering from the lower left edge;")], [TL1]), "K03"))
case("K01 còn NOT in this shot", has(prompt([cu + " NOT in this shot: Baker."], [TL1]), "K01"))
case("K07 NEGATIVES thiếu câu chung là ERROR", has(prompt([cu], [TL1], neg="No blood."), "K07"))
cu5 = cu.replace("0.0-3.0", "0.0-5.0")
case("K06 shot 5 s không có mốc sự kiện", has(prompt([cu5], ["0-5s | Shot 1, close-up. Camera: steady push-in.\nDamian looks at Nora and does not move.\nEnd state (in motion): x"]), "K06"))
case("K05 thời gian chết giữa hai sự kiện", has(prompt([cu5], ["0-5s | Shot 1, close-up. Camera: steady push-in.\nAt 0.5 s Damian's eyes narrow. At 4.9 s his mouth lifts.\nEnd state (in motion): x"]), "K05"))
case("K08 ảnh đính kèm thừa so với trạm dùng", has(prompt([OK_WIDE], [TL1], extra_refs=["SanhChinhGoc", "SanhChinhTrai"]), "K08"))
case("K09 ghi hướng nhìn la bàn", has(prompt([OK_WIDE.replace("wide two-shot in profile", "wide two-shot looking north")], [TL1]), "K09"))

# --- ver 17: vị trí bám kịch bản ---
SAME = OK_WIDE.replace("Damian (screen-right,", "Damian (screen-left,")
case("K17 hai người cùng ô (screen, tầng) không có quan hệ", has(prompt([SAME], [TL1]), "K17"))
REL_OK = SAME.replace("RIGHT hand: on the wheel rim)", "RIGHT hand: on the wheel rim; beside Nora)")
case("K17 hết lỗi khi có câu quan hệ 'beside Nora'", not has(prompt([REL_OK], [TL1]), "K17"))
case("K19 còn cặp tọa độ trong prompt", has(prompt([OK_WIDE], [TL1.replace("Nora standing.", "Nora at (0, -0.3).")]), "K19"))
case("K19 không tính tọa độ trong đoạn bản đồ SPATIAL LOCK", not has(prompt([OK_WIDE], [TL1]).replace("SPATIAL LOCK\n", "SPATIAL LOCK\nThe door at (0, -7.5).\n"), "K19"))
TAIL_OK = ("Shot 2 (3.0-4.0 s): reference tail wide shot that uses the location image SanhChinhGoc as the view of the hall; it only holds the final positions for 1.0 second and carries no story event. In frame: "
           "Nora (screen-left, mid-ground, standing; LEFT hand: empty, hanging; RIGHT hand: empty, hanging; bare feet); "
           "Damian (screen-right, mid-ground, seated; LEFT hand: on the wheel rim; RIGHT hand: on the wheel rim); "
           "Baker (screen-center, far background, standing; LEFT hand: clasped; RIGHT hand: clasped); the fire glowing.")
TL2 = TL1 + "\n\n3-4s | Hard cut at 3 s to Shot 2, reference tail wide shot. Camera: static hold, no story event.\nThe camera holds. No story event: only breathing and small natural body motion.\nEnd state (in motion): Nora standing; Damian seated"
p = prompt([OK_WIDE, TAIL_OK], [TL2])
case("đuôi 1 s đủ người: không lỗi", not errs(p), str(errs(p)))
case("K07/K15 đuôi dài 3 s là ERROR", any(c[0] == "ERROR" and c[1] in ("K07", "K15") for c in codes(prompt([OK_WIDE, TAIL_OK.replace("(3.0-4.0 s)", "(3.0-6.0 s)")], [TL2.replace("3-4s", "3-6s")]))))
case("K15 đuôi thiếu người là ERROR", has(prompt([OK_WIDE, TAIL_OK.replace("Damian (screen-right, mid-ground, seated; LEFT hand: on the wheel rim; RIGHT hand: on the wheel rim); ", "")], [TL2]), "K15"))

# --- ca thật: clip T1C01 của bản v11 (shot 6: Nora và Vivian cùng ô; còn tọa độ) ---
real = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "T1C01_v11.txt"), encoding="utf-8").read()
rc = [c[1] for c in codes(real) if c[0] == "ERROR"]
case("ca thật T1C01 (v11): K17 bắt hai người cùng ô ở shot 6", "K17" in rc, str(rc))
case("ca thật T1C01 (v11): K19 bắt tọa độ", "K19" in rc, str(rc))
ng = NH.load_nguong()
dd, w, ln, es = NH.check_clip("T1C01", real, ng)
case("ver 21: không còn ngưỡng nhịp (N01, N02, N04 không phát sinh), ca thật T1C01 chỉ bị chặn lỗi vật lý", all(e[0] == "N03" for e in es), str(es))
r = KP.check(real, space="closed", at_rule="references")
case("kiem_prompt chỉ có mức ERROR", all(x[0] == "ERROR" for x in r.items) if hasattr(r, "items") and isinstance(r.items, list) else True)

# --- kiem_noi_clip theo đặc tả ---
sp = {"T9C01": {"shots": [], "tail": {}}}
case("kiem_noi_clip có hàm so vị trí theo đặc tả", hasattr(NC, "spec_position_check"))
print("\nHỎNG:" if bad else "\nTất cả ca đạt.", bad if bad else "")
sys.exit(1 if bad else 0)
