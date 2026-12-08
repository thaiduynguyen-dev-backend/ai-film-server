#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm prompt video theo MẪU VÀNG ver 31 (chỉ ERROR hoặc ĐẠT). Kiểm văn bản prompt, không kiểm video.

Dùng:  python kiem_mau_vang.py PROMPT.txt [--lines thoai.json] [--max-chars 4000] [--total 9] [--no-storyboard]

  M01 đủ sáu khối đúng thứ tự: Generation Goal, Reference Asset Roles, Subjects and Relationships, Event Script, Sound, Maintain Consistency.
  M02 Reference Asset Roles: mọi tham chiếu có dạng "<mô tả> maps to @Tên;" hoặc "@Tên is ..."; không dùng [Tên]; @ chỉ nằm trong khối này.
  M03 Event Script: "Shot n, D s:" đánh số liên tục, D là số; không có shot cuối kiểu đuôi ("final shot", "final frame", "hold the position and state").
  M04 mốc "At X s" nằm trong khoảng giây của shot và tăng dần.
  M05 --lines: mỗi câu thoại {...} nằm nguyên văn, đúng thứ tự, không có câu thừa.
  M06 Sound: bắt đầu "(No music)", hiệu ứng "<...> at X s" trong clip, "All speech is finished before X s" khớp shot nói cuối, im lặng sau đó.
  M07 ảnh có dùng: mỗi nhân vật có tên trong Event Script; mỗi ảnh bối cảnh được một shot gọi tên; mỗi đạo cụ có danh từ cuối của mô tả xuất hiện ngoài khối tham chiếu.
  M08 độ dài: tối đa --max-chars (mặc định 4000; mẫu vàng khoảng 3.400).
  M09 từ cấm: "End state", "starting frame", "first frame", "START STATE", "FINAL CHECK", "[Tên]" dạng ngoặc vuông cho asset.
  M10 shot có thoại: "says in English", có đích nhìn (eyes, gaze, stares, looks) và ít nhất một chi tiết mặt hoặc thân (jaw, brow, fingers, hand, shoulders, chin, breath, chest, lips, grip, ...).
  M11 shot có người di chuyển (walks, strides, crosses, runs, hurries, steps, drags, storms, paces...) phải dùng follow shot và có "ending on" hoặc điểm kết.
  M12 mỗi shot gọi tên một ảnh bối cảnh có dòng @ trong khối tham chiếu.
  M13 shot toàn cảnh có nhiều người không dùng "hold still" (dùng vi chuyển động).
  M14 không có từ la bàn (north, south, east, west).
  M15 không 'Static camera' (trừ khi 'held static because ...'); M19 mỗi shot có chuyển động máy.
  M16 push-in, pull-out, dolly có 'ending on <điểm kết>'.
  M17 mỗi @XVoice đính kèm phải ứng với người X nói trong clip, và mỗi người nói có giọng.
  M18 clip từ 4 đến 15 s.
"""
import argparse, json, re, sys

BLOCKS = ["Generation Goal", "Reference Asset Roles", "Subjects and Relationships", "Event Script", "Sound", "Maintain Consistency"]
MOVE = r"\b(walks?|walking|strides?|striding|crosses|crossing|runs?|running|hurries|hurrying|steps|stepping|drags?|dragging|storms?|paces?|rushes|stumbles?|staggers?)\b"
BODY = ["jaw", "brow", "brows", "fingers", "finger", "hand", "hands", "knuckles", "shoulders", "chin", "breath", "chest", "lips", "grip", "gripping", "gripped", "eyes narrow", "nostrils", "throat", "tears", "posture", "arms", "wrist", "head", "gaze"]
GAZE = ["eyes", "gaze", "stares", "staring", "looks", "glance"]


def split_blocks(t):
    pos = []
    for b in BLOCKS:
        i = t.find("【" + b + "】")
        pos.append(i)
    d = {}
    for k, b in enumerate(BLOCKS):
        if pos[k] < 0:
            continue
        end = len(t)
        for j in range(k + 1, len(BLOCKS)):
            if pos[j] >= 0:
                end = pos[j]
                break
        d[b] = t[pos[k] + len(b) + 2:end].strip("\n")
    return pos, d


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prompt")
    ap.add_argument("--lines", help="JSON: danh sách câu thoại nguyên văn theo thứ tự")
    ap.add_argument("--max-chars", type=int, default=4000)
    ap.add_argument("--total", type=float, help="tổng số giây của clip (nếu biết)")
    ap.add_argument("--no-storyboard", action="store_true", help="clip không dùng storyboard")
    ap.add_argument("--cho-phep-tinh", action="store_true", help="bỏ M15 và M19 (cho prompt cũ có camera tĩnh, ví dụ mẫu vàng T4C01)")
    a = ap.parse_args()
    t = open(a.prompt, encoding="utf-8").read()
    E = []

    def err(code, msg):
        E.append("[ERROR] %s %s" % (code, msg))

    pos, B = split_blocks(t)
    if any(p < 0 for p in pos) or pos != sorted(pos):
        err("M01", "thiếu hoặc sai thứ tự khối; cần: " + ", ".join(BLOCKS))
    refs = B.get("Reference Asset Roles", "")
    ev = B.get("Event Script", "")
    snd = B.get("Sound", "")
    sub = B.get("Subjects and Relationships", "")
    # M02
    ref_lines = [l for l in refs.split("\n") if l.strip()]
    assets = []
    for l in ref_lines:
        names = re.findall(r"@([A-Za-z0-9_]+)", l)
        if not names:
            err("M02", "dòng tham chiếu không có @Tên: " + l[:60])
            continue
        assets += names
        if ("maps to @" not in l) and not re.match(r"^@\w+ (is|are) ", l):
            err("M02", "dòng tham chiếu phải có 'maps to @Tên' hoặc '@Tên is ...': " + l[:60])
        if re.search(r"\[[A-Za-z]", l):
            err("M02", "không dùng [Tên] cho asset, dùng @Tên: " + l[:60])
    rest = "\n".join(B.get(b, "") for b in BLOCKS if b != "Reference Asset Roles")
    if "@" in rest:
        err("M02", "@ chỉ được nằm trong khối Reference Asset Roles")
    sb = [x for x in assets if x.lower().startswith("storyboard")]
    if not a.no_storyboard and not sb and "Storyboard" not in refs:
        pass  # storyboard là tùy chọn; không báo
    # M03, M04
    shots = []
    for ln in ev.split("\n"):
        m = re.match(r"^Shot (\d+), ([\d.]+) s(, [^:]*)?: (.*)$", ln)
        if m:
            shots.append((int(m.group(1)), float(m.group(2)), m.group(3) or "", m.group(4), ln))
    if not shots:
        err("M03", "không thấy dòng 'Shot n, D s:'")
    for i, s in enumerate(shots):
        if s[0] != i + 1:
            err("M03", "đánh số shot không liên tục tại shot %d" % s[0])
        if re.search(r"final (shot|frame)", s[2] + s[4], re.I) or "Hold the position and state" in s[4] or "static wide shot" in s[3][:40].lower() and "no story event" in s[4].lower():
            err("M03", "shot %d là shot cuối kiểu đuôi: ver 31 không dùng đuôi" % s[0])
    t0 = 0.0
    for s in shots:
        t1 = t0 + s[1]
        last = t0
        for m in re.finditer(r"At ([\d.]+) s\b", s[4]):
            x = float(m.group(1))
            if x < t0 - 1e-6 or x > t1 + 1e-6:
                err("M04", "shot %d: mốc %s s ngoài khoảng %g-%g s" % (s[0], m.group(1), t0, t1))
            if x < last - 1e-6:
                err("M04", "shot %d: mốc giây không tăng dần" % s[0])
            last = x
        t0 = t1
    total = t0
    if a.total and abs(total - a.total) > 0.01:
        err("M03", "tổng thời lượng các shot %g s khác --total %g s" % (total, a.total))
    # M05
    got = re.findall(r"\{([^{}]*)\}", ev)
    if a.lines:
        exp = json.load(open(a.lines, encoding="utf-8"))
        if got != exp:
            err("M05", "câu thoại không khớp nguyên văn/thứ tự. Có: %s | Cần: %s" % (got, exp))
    # M06
    if not snd.startswith("(No music)"):
        err("M06", "Sound phải bắt đầu bằng '(No music)'")
    for m in re.finditer(r"<([^<>]+)> at ([\d.]+) s", snd):
        if float(m.group(2)) > total + 1e-6:
            err("M06", "hiệu ứng ngoài clip: " + m.group(0))
    last_speech_end = 0.0
    t0 = 0.0
    for s in shots:
        t0 += s[1]
        if "{" in s[4]:
            last_speech_end = t0
    mm = re.search(r"All speech is finished before ([\d.]+) s", snd)
    if last_speech_end and last_speech_end < total - 1e-6:
        if not mm:
            err("M06", "thiếu câu 'All speech is finished before X s' (X = %g)" % last_speech_end)
        elif abs(float(mm.group(1)) - last_speech_end) > 0.01:
            err("M06", "X trong 'All speech is finished before X s' phải là %g (hết shot nói cuối), đang là %s" % (last_speech_end, mm.group(1)))
    # M07, M12
    people = [n for n in re.findall(r"^(\w+) maps to @\1;", refs, re.M)]
    for p in people:
        if p not in ev:
            err("M07", "nhân vật %s có ảnh nhưng không xuất hiện trong Event Script" % p)
    views = [x for x in assets if re.match(r"Phongky|Bo?i?canh|Loc", x) or x.endswith(("Master", "Sau", "Tren"))]
    for v in views:
        if v not in ev:
            err("M07", "ảnh bối cảnh %s không được shot nào gọi tên" % v)
    for l in ref_lines:
        m = re.match(r"^(?:The |A |An )?(.*?) maps to @(\w+);", l)
        if m and m.group(2) not in people and m.group(2) not in views and "views of the same room" not in l and "top view" not in l:
            noun = m.group(1).split()[-1].lower()
            if noun not in (ev + " " + sub).lower():
                err("M07", "đạo cụ @%s ('%s') không xuất hiện trong Event Script hoặc Subjects" % (m.group(2), noun))
    for s in shots:
        if views and not any(v in s[4] for v in views):
            err("M12", "shot %d không gọi tên ảnh bối cảnh nào" % s[0])
    # M08
    if len(t) > a.max_chars:
        err("M08", "dài %d ký tự, tối đa %d" % (len(t), a.max_chars))
    # M09
    for w in ["End state", "starting frame", "first frame", "START STATE", "FINAL CHECK", "SPATIAL LOCK"]:
        if w.lower() in t.lower():
            err("M09", "từ cấm: " + w)
    # M10, M11, M13
    for s in shots:
        body = s[4]
        for seg in re.split(r"(?=At [\d.]+ s )", body):
            if "{" in seg:
                low = seg.lower()
                if "says in english" not in low and "says in" not in low:
                    err("M10", "shot %d: nhịp có thoại phải có 'says in English'" % s[0])
                if not any(g in low for g in GAZE):
                    err("M10", "shot %d: nhịp có thoại thiếu đích nhìn (eyes/gaze)" % s[0])
                if not any(re.search(r"\b" + re.escape(b) + r"\b", low) for b in BODY):
                    err("M10", "shot %d: nhịp có thoại thiếu chi tiết mặt hoặc thân (jaw, brow, fingers, shoulders, breath...)" % s[0])
        head = body.split("At ")[0]
        beats = body[len(head):]
        if re.search(MOVE, beats, re.I) and "follow" not in head.lower():
            err("M11", "shot %d có người di chuyển nhưng camera không phải follow shot" % s[0])
        if "follow" in head.lower() and "ending on" not in head.lower():
            err("M11", "shot %d: follow shot cần 'ending on <điểm kết>'" % s[0])
        if re.search(r"hold still|holds still|all three hold", body, re.I) and re.search(r"\bwide shot\b|three people", s[3][:60].lower()):
            err("M13", "shot %d: toàn cảnh nhiều người không dùng 'hold still'; dùng vi chuyển động" % s[0])
    # ---- ver 33 ----
    cm = re.search(r"\b(north|south|east|west)\b", t, re.I)
    if cm:
        err("M14", "có từ la bàn '%s'; dùng vật mốc (door wall, window wall, fireplace wall...)" % cm.group(1))
    if not a.cho_phep_tinh:
        for s in shots:
            body = s[4]
            if re.search(r"static camera", body, re.I) and "held static because" not in body.lower():
                err("M15", "shot %d: 'Static camera'; dùng chuyển động máy (slow push-in ending on ...) hoặc ghi 'held static because ...'" % s[0])
            if not re.search(r"push-in|pull-out|dolly|handheld|tracking|follow shot|\bpan\b|\btilt|truck|slide|orbit|crane|held static because", body, re.I):
                err("M19", "shot %d: không có chuyển động máy" % s[0])
    for s in shots:
        if re.search(r"push-in|pull-out|dolly in|dolly out", s[4], re.I) and "ending on" not in s[4].lower():
            err("M16", "shot %d: push-in/pull-out cần 'ending on <điểm kết>'" % s[0])
    ref = B.get("Reference Asset Roles", "")
    voices = re.findall(r"@([A-Za-z0-9]+)Voice\b", ref)
    speakers = set()
    names = set(re.findall(r"^([A-Z][a-z]+) maps to @", ref, re.M)) | set(voices)
    for s in shots:
        for m in re.finditer(r"says in", s[4]):
            before = s[4][:m.start()]
            ats = list(re.finditer(r"At [\d.]+ s\b", before))
            seg = before[ats[-1].end():] if ats else before
            first = None
            for nm in names:
                i = seg.find(nm)
                if i >= 0 and (first is None or i < first[0]):
                    first = (i, nm)
            if first:
                speakers.add(first[1])
    for v in voices:
        if v not in speakers:
            err("M17", "@%sVoice đính kèm nhưng %s không nói trong clip (bỏ giọng này khỏi đính kèm, tránh gán nhầm giọng)" % (v, v))
    for sp_ in speakers:
        if voices and sp_ not in voices and ("@" + sp_ + "Voice") not in ref:
            err("M17", "%s nói trong clip nhưng thiếu @%sVoice trong khối tham chiếu" % (sp_, sp_))
    if total < 4 or total > 15:
        err("M18", "clip %g s; phải từ 4 đến 15 s" % total)
    if E:
        print("\n".join(E))
        print("=> CÒN %d LỖI" % len(E))
        sys.exit(1)
    print("ĐẠT (%d shot, %g s, %d ký tự)" % (len(shots), total, len(t)))


if __name__ == "__main__":
    main()
