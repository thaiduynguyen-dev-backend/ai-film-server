#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dựng prompt video theo MẪU VÀNG (ver 31) từ một đặc tả JSON nhỏ.

Dùng:  python sinh_prompt_v31.py --spec clip.json [--out prompt.txt]

Mẫu vàng = prompt clip 1 (xem assets/mau_vang_clip1.txt). Sáu khối: Generation Goal, Reference Asset Roles,
Subjects and Relationships, Event Script, Sound, Maintain Consistency. Không có shot cuối (đuôi), không End state.
Đặc tả JSON (xem assets/mau_vang_spec.json):
  place, summary                       -> Generation Goal
  people [{name, pron: her|his}]       -> dòng "X maps to @X", câu "Exactly N people", "Only X speaks in shot n"
  props  [{name, label, owner?}]       -> dòng "<label> maps to @Name; ... it belongs to <owner>."
  location {label, views[], kind}      -> dòng bối cảnh (kind: closed = 3 ảnh, open = 1 ảnh Trên)
  storyboard {name, text?}             -> dòng storyboard (tùy chọn; text = lời vai trò riêng, ví dụ storyboard khối hộp)
  voices [names]                       -> "@NameVoice is Name's voice."
  speakers {"1": "Julian", ...}        -> ai nói ở shot nào (mỗi shot tối đa một người nói)
  subject_note                         -> thêm câu vào Subjects (ví dụ "Elena wears no gloves.")
  shots [{n, dur, size, view, view_mode: background|in, view_text?, camera, lead?, beats[{t, text}]}]
       t là mốc giây TUYỆT ĐỐI trong clip (đúng như mẫu vàng: "At 6.2 s ...")
  sound {effects[{text, t}], room_tone?}   -> hiệu ứng <...> at X s; room_tone thay câu 'Faint room tone under each line.'
  text_on_screen [..]                  -> nếu có: "No text, logos or music, except the printed words ..."
"""
import argparse, json, sys

NUM = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight"}


def fnum(x):
    return ("%g" % float(x))


def join_and(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def shots_phrase(ns):
    ns = list(ns)
    return ("shot " + str(ns[0])) if len(ns) == 1 else ("shots " + join_and([str(n) for n in ns]))


def build(sp):
    people = sp["people"]
    names = [p["name"] for p in people]
    out = []
    out.append("【Generation Goal】")
    out.append("Generate a continuous live-action scene in the %s: %s. Hard cuts on the action, real-time speed." % (sp["place"], sp["summary"].rstrip(".")))
    out.append("")
    out.append("【Reference Asset Roles】")
    for p in people:
        pr = p.get("pron", "her")
        out.append("%s maps to @%s; use only %s face, hairstyle and clothing; do not use the image background." % (p["name"], p["name"], pr))
    for pr in sp.get("props", []):
        own = ("; it belongs to %s" % pr["owner"]) if pr.get("owner") else ""
        out.append("%s maps to @%s; use only its structure, material and colour%s." % (pr["label"], pr["name"], own))
    loc = sp["location"]
    vs = ["@" + v for v in loc["views"]]
    if loc.get("kind") == "open" or len(vs) == 1:
        out.append("%s maps to %s, the top view of the whole place; use only the layout, materials and lighting; every shot is set in this place." % (loc["label"], vs[0]))
    else:
        out.append("%s maps to %s, %s views of the same room; use only the space, materials and lighting; each shot uses the view named in it." % (loc["label"], join_and(vs), NUM.get(len(vs), str(len(vs)))))
    if sp.get("storyboard"):
        sb = sp["storyboard"]
        if sb.get("text"):  # biến thể khối hộp (previz): lời vai trò tự viết, bắt đầu sau "@Tên is "
            out.append("@%s is %s" % (sb["name"], sb["text"]))
        else:
            out.append("@%s is a simplified black-outline storyboard sheet; use it only as a reference for each shot's camera angle and the characters' relative positions; do not copy its outline style, panel borders or numbers into the video." % sb["name"])
    if sp.get("voices"):
        out.append(" ".join("@%sVoice is %s's voice." % (v, v) for v in sp["voices"]))
    out.append("")
    out.append("【Subjects and Relationships】")
    by = {}
    for n, who in sorted(sp.get("speakers", {}).items(), key=lambda kv: int(kv[0])):
        by.setdefault(who, []).append(int(n))
    parts = []
    for i, (who, ns) in enumerate(by.items()):
        parts.append(("Only %s speaks in %s" if i == 0 else "only %s speaks in %s") % (who, shots_phrase(ns)))
    spk = ("; ".join(parts) + ". ") if parts else "No one speaks. "
    note = (sp.get("subject_note", "").strip() + " ") if sp.get("subject_note") else ""
    out.append("Exactly %s people: %s. Do not swap their faces, hairstyles, clothing, actions, positions or dialogue. %s%sEach person and each prop remains one continuous instance, never duplicated or split." % (NUM.get(len(names), str(len(names))), join_and(names), spk, note))
    out.append("")
    out.append("【Event Script】")
    for s in sp["shots"]:
        vt = s.get("view_text") or ("the room view " + s["view"])
        vp = ("background: " + vt) if s.get("view_mode", "background") == "background" else ("in " + vt)
        line = "Shot %d, %s s: %s, %s. %s" % (s["n"], fnum(s["dur"]), s["size"], vp, s["camera"].rstrip(".") + ".")
        if s.get("lead"):
            line += " " + s["lead"].rstrip(".") + "."
        for b in s["beats"]:
            line += " At %s s %s" % (fnum(b["t"]), b["text"].strip())
        out.append(line)
    out.append("")
    out.append("【Sound】")
    sound = sp.get("sound", {})
    eff = " ".join("<%s> at %s s." % (e["text"], fnum(e["t"])) for e in sound.get("effects", []))
    total = sum(float(s["dur"]) for s in sp["shots"])
    end_speech = 0.0
    t0 = 0.0
    for s in sp["shots"]:
        t0 += float(s["dur"])
        if str(s["n"]) in sp.get("speakers", {}):
            end_speech = t0
    if end_speech == 0:
        tail = "No one speaks."
    elif end_speech >= total:
        tail = "Speak only the words in braces, each in its own shot, in English, in the speaker's own voice. All speech is finished by the end of the last shot."
    else:
        tail = ("Speak only the words in braces, each in its own shot, in English, in the speaker's own voice. All speech is finished before %s s; from %s s to the end, no voice, no breath, only room tone." % (fnum(end_speech), fnum(end_speech)))
    out.append(("(No music) " + sound.get("room_tone", "Faint room tone under each line.") + " " + (eff + " " if eff else "") + tail + " No subtitles.").replace("  ", " "))
    out.append("")
    out.append("【Maintain Consistency】")
    if sp.get("text_on_screen"):
        extra = "No text, logos or music, except the printed words: %s." % "; ".join(sp["text_on_screen"])
    else:
        extra = "No text, logos or music."
    out.append("Keep the %s people's identities and clothing, the number and ownership of props, and the room layout stable throughout. %s" % (NUM.get(len(names), str(len(names))), extra))
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out")
    a = ap.parse_args()
    sp = json.load(open(a.spec, encoding="utf-8"))
    txt = build(sp)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(txt)
        print("Đã ghi %s (%d ký tự)" % (a.out, len(txt)))
    else:
        sys.stdout.write(txt)


if __name__ == "__main__":
    main()
