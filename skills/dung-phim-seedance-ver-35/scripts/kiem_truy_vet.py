#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm truy vết kịch bản (ver 18, chỉ ERROR hoặc ĐẠT): kịch bản đến sổ đến prompt đến video.

Dùng:
  python kiem_truy_vet.py --xlsx phim.xlsx [--tab "Prompt video T1"] [--clip T1C01] [--tap N] [--complete] [--audit]
  python kiem_truy_vet.py --xlsx phim.xlsx --pre --scene T1-1,T1-2     # cổng trước khi viết prompt: điểm mơ hồ đã trả lời chưa

Mã:
  T01  beat hành động (Sổ hành động): thiếu Clip/Shot (chỉ khi --complete, dùng sau khi viết xong prompt cả tập); clip không đúng cảnh; shot đã gán thiếu một nhóm từ khóa của beat;
       thứ tự beat bị đảo so với thứ tự shot.
  T02  vật trong Sổ đồ vật không có Nguồn, hoặc nguồn DE-XUAT chưa "Đã duyệt"; người "cầm/nắm" một vật không có trong Sổ đồ vật (Đặc tả, tay trái phải).
  T03  con số trong kịch bản (tab Số liệu): mẫu EN không khớp trong prompt của clip bắt buộc.
  T04  người xuất hiện mà chưa khai ở tab Hiện diện; xuất hiện trước dòng "Vào ở dòng" (hoặc dòng đó chưa có beat gán clip); xuất hiện sau dòng "Ra ở dòng".
  T05  trang phục bắt buộc của người trong cảnh không có trong prompt; từ khóa CẤM (Sổ nhân vật cảnh) xuất hiện trong câu nhắc người đó.
  T06  Điểm mơ hồ chưa "Đã trả lời" mà cảnh đã có prompt video (hoặc cảnh nằm trong --scene khi dùng --pre).
  T07  Phiếu đối chiếu: kết quả ngoài Khớp/Lệch/Thiếu/Thừa; thiếu bằng chứng; Lệch/Thiếu/Thừa không có phân loại lỗi hoặc cách sửa;
       với --audit --tap N (chỉ sau khi chạy video): dòng kịch bản (Hành động, Thoại, Chữ trong cảnh, Thẻ thời gian) của tập chưa có dòng đối chiếu.
Công cụ chỉ kiểm tính đầy đủ và nhất quán của sổ với prompt, KHÔNG xem video: kết quả Khớp/Lệch thật sự do người xem video ghi (xem-video.md).
Thoát mã 1 nếu có ERROR.
"""
import argparse, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from openpyxl import load_workbook
import bo_canh_lib as L

HOLD = re.compile(r"(?i)\b(?:holding|holds|gripping|grips|clutching|clutches|carrying|carries)\s+(?:an?|the|her|his|their|one)?\s*([a-z][a-z\-]*(?:\s+[a-z][a-z\-]*){0,2})")
STOP = {"it", "them", "onto", "on", "up", "down", "out", "back", "her", "his", "tight", "tightly", "loosely", "still", "steady", "firmly", "the", "a", "an"}
AUDIT_TYPES = ("Hành động", "Thoại", "Chữ trong cảnh", "Thẻ thời gian")


def persons_in(c, sp):
    names = []
    if sp:
        for sh in sp.get("shots", []):
            if isinstance(sh.get("in"), list):
                for it in sh["in"]:
                    if isinstance(it, dict) and "person" in it and it["person"]["name"] not in names:
                        names.append(it["person"]["name"])
    return names or list(c["refs"])


def check(wb, tab=None, only=None, tap=None, complete=False, audit=False):
    errs = []
    clips = L.video_clips(wb)
    spec = L.specs(wb)
    scoped = [c for c in clips if (not tab or c["tab"] == tab) and (not only or c["clip"] == only)]
    by_clip = {c["clip"]: c for c in clips}
    beats = L.sheet_rows(wb, "Sổ hành động") or []
    objects = L.sheet_rows(wb, "Sổ đồ vật") or []
    scenes_with_clips = {c["canh"] for c in scoped}
    scene_tap = {}
    for ln in L.script_lines(wb):
        scene_tap.setdefault(ln["canh"], ln["tap"])

    # T01
    last = {}
    for b in beats:
        if b["canh"] not in scenes_with_clips and not (complete and tap and str(scene_tap.get(b["canh"])) == str(tap)):
            continue
        if not b["clip"]:
            if complete:
                errs.append(f"T01 {b['ma']} ({b['dong']}): beat chưa gán Clip/Shot")
            continue
        c = by_clip.get(b["clip"])
        if not c:
            errs.append(f"T01 {b['ma']}: clip {b['clip']} không có trong các tab Prompt video")
            continue
        if c["canh"] != b["canh"]:
            errs.append(f"T01 {b['ma']}: beat thuộc cảnh {b['canh']} nhưng clip {b['clip']} thuộc cảnh {c['canh']}")
        text = c["prompt"]
        if b["shot"]:
            parts = L.shots_of(c["prompt"])
            try:
                n = int(b["shot"])
            except ValueError:
                n = None
            if n is not None and n in parts:
                text = parts[n]
            elif parts:
                errs.append(f"T01 {b['ma']}: shot {b['shot']} không có trong prompt {b['clip']}")
                continue
        for g in L.beat_groups(b["kw"]):
            if not L.has_kw(text, g):
                errs.append(f"T01 {b['ma']} ({b['dong']}): {b['clip']} shot {b['shot'] or '?'} thiếu nhóm từ khóa {g} của beat \"{b['hanh_dong']}\"")
        key = (L.clip_order(b["clip"]), int(b["shot"]) if b["shot"].isdigit() else 0)
        if b["canh"] in last and key < last[b["canh"]][0]:
            errs.append(f"T01 {b['ma']}: thứ tự bị đảo, {b['ma']} ở {b['clip']} shot {b['shot']} nhưng beat trước ({last[b['canh']][1]}) ở sau nó")
        if b["canh"] not in last or key >= last[b["canh"]][0]:
            last[b["canh"]] = (key, b["ma"])

    # T02
    for o in objects:
        if not o["nguon"]:
            errs.append(f"T02 {o['id']}: vật chưa có Nguồn (mã dòng kịch bản, HO_SO, ANH_DA_DUYET hoặc DE-XUAT)")
        elif o["nguon"].upper().startswith("DE-XUAT") and o["duyet"] != "Đã duyệt":
            errs.append(f"T02 {o['id']}: vật là đề xuất của Claude chưa được người dùng duyệt (cột Duyệt đề xuất)")
    allkw = [k for o in objects for k in L.split_kw(o["kw"])]
    if objects:
        for c in scoped:
            sp = spec.get(c["clip"])
            if not sp:
                continue
            for sh in sp.get("shots", []):
                if not isinstance(sh.get("in"), list):
                    continue
                for it in sh["in"]:
                    p = it.get("person") if isinstance(it, dict) else None
                    if not p:
                        continue
                    for hand in ("lh", "rh"):
                        for m in HOLD.finditer(str(p.get(hand, ""))):
                            noun = m.group(1).strip().lower()
                            words = [w for w in noun.split() if w not in STOP]
                            if words and not L.has_kw(noun, allkw):
                                errs.append(f"{c['clip']} T02 shot {sh.get('n')}: {p['name']} {hand.upper()} cầm \"{noun}\" mà vật này không có trong Sổ đồ vật (nguồn?)")

    # T03
    for r in L.sheet_rows(wb, "Số liệu") or []:
        try:
            rx = re.compile(r["mau"])
        except re.error as e:
            errs.append(f"T03 {r['ma']}: regex lỗi ({e})")
            continue
        want = [x.strip() for x in r["clip"].split(",") if x.strip()] or [c["clip"] for c in clips if c["canh"] == r["canh"]]
        for cid in want:
            c = by_clip.get(cid)
            if c and c in scoped and not rx.search(c["prompt"]):
                errs.append(f"{cid} T03 {r['ma']}: số liệu \"{r['noi_dung']}\" ({r['so']}) không khớp mẫu trong prompt")

    # T04, T05
    pres = L.sheet_rows(wb, "Hiện diện") or []
    states = L.sheet_rows(wb, "Sổ nhân vật cảnh") or []
    beat_clip = {}
    for b in beats:
        if b["clip"]:
            k = L.clip_order(b["clip"])
            beat_clip[b["dong"]] = min(beat_clip.get(b["dong"], k), k)
    chars = {p["ten"] for p in pres} | {s["ten"] for s in states}
    for c in scoped:
        names = persons_in(c, spec.get(c["clip"]))
        k = L.clip_order(c["clip"])
        for nm in [n for n in names if n in chars]:
            row = next((p for p in pres if p["canh"] == c["canh"] and p["ten"] == nm), None)
            if not row:
                if pres:
                    errs.append(f"{c['clip']} T04 {nm} xuất hiện nhưng chưa khai ở tab Hiện diện cho cảnh {c['canh']}")
                continue
            if row["tu_dau"] not in ("Có", "Co", "Yes") and row["vao"]:
                if row["vao"] not in beat_clip:
                    errs.append(f"{c['clip']} T04 {nm} vào ở {row['vao']} nhưng chưa beat nào mã dòng đó được gán clip")
                elif k < beat_clip[row["vao"]]:
                    errs.append(f"{c['clip']} T04 {nm} xuất hiện trước khi vào (dòng {row['vao']} ở clip sau)")
            if row["ra"] and row["ra"] in beat_clip and k > beat_clip[row["ra"]]:
                errs.append(f"{c['clip']} T04 {nm} đã ra ở {row['ra']} nhưng vẫn xuất hiện")
        for s in states:
            if s["canh"] != c["canh"] or s["ten"] not in names:
                continue
            tp = L.split_kw(s["trang_phuc"])
            if tp and not L.has_kw(c["prompt"], tp):
                errs.append(f"{c['clip']} T05 {s['ten']}: prompt không có trang phục bắt buộc {tp}")
            cam = L.split_kw(s["cam"])
            for sen in [x for x in re.split(r"(?<=[.;\n])\s+", c["prompt"]) if s["ten"] in x and not x.strip().lower().startswith("no ")]:
                hit = [w for w in cam if re.search(r"(?<![A-Za-z])" + re.escape(w) + r"(?![A-Za-z])", sen, re.I)]  # ver 23: theo từ nguyên, không khớp "hat" trong "that"
                if hit:
                    errs.append(f"{c['clip']} T05 {s['ten']}: từ khóa CẤM {hit} trong \"{L.norm_ws(sen)[:100]}...\"")
                    break

    # T06
    scenes = scenes_with_clips
    for r in L.sheet_rows(wb, "Điểm mơ hồ") or []:
        if r["canh"] in scenes and r["trang_thai"] != "Đã trả lời":
            errs.append(f"T06 {r['ma']} ({r['dong']}): điểm mơ hồ chưa 'Đã trả lời' mà cảnh {r['canh']} đã có prompt: {r['mo_ho'][:80]}")

    # T07
    audit_rows = L.sheet_rows(wb, "Phiếu đối chiếu")
    audit_on = audit
    for r in audit_rows or []:
        if r["ket_qua"] not in L.RESULTS:
            errs.append(f"T07 {r['dong']}: kết quả '{r['ket_qua']}' không thuộc {L.RESULTS}")
            continue
        if not r["bang_chung"]:
            errs.append(f"T07 {r['dong']}: thiếu bằng chứng (khung hình, mốc giây)")
        if r["ket_qua"] != "Khớp":
            if r["phan_loai"] not in L.CLASSES:
                errs.append(f"T07 {r['dong']}: {r['ket_qua']} phải có phân loại lỗi thuộc {L.CLASSES}")
            if not r["cach_sua"]:
                errs.append(f"T07 {r['dong']}: {r['ket_qua']} phải có cách sửa")
    if audit_on and tap:
        have = {r["dong"] for r in (audit_rows or [])}
        for ln in L.script_lines(wb):
            if str(ln["tap"]) == str(tap) and ln["loai"] in AUDIT_TYPES and ln["ma"] not in have:
                errs.append(f"T07 {ln['ma']}: dòng kịch bản ({ln['loai']}) chưa có dòng trong Phiếu đối chiếu")
    return errs, len(scoped)


def pre_gate(wb, scene_list):
    errs = []
    rows = L.sheet_rows(wb, "Điểm mơ hồ") or []
    for r in rows:
        if r["canh"] in scene_list and r["trang_thai"] != "Đã trả lời":
            errs.append(f"T06 {r['ma']} ({r['dong']}): chưa 'Đã trả lời': {r['mo_ho'][:90]}")
    return errs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--xlsx", required=True)
    ap.add_argument("--tab")
    ap.add_argument("--clip")
    ap.add_argument("--tap")
    ap.add_argument("--complete", action="store_true", help="T01: beat chưa gán Clip/Shot là ERROR")
    ap.add_argument("--audit", action="store_true", help="T07: với --tap N, dòng kịch bản chưa có dòng trong Phiếu đối chiếu là ERROR (chỉ dùng sau khi chạy video)")
    ap.add_argument("--pre", action="store_true")
    ap.add_argument("--scene")
    a = ap.parse_args()
    wb = load_workbook(a.xlsx)
    if a.pre:
        errs = pre_gate(wb, {s.strip() for s in (a.scene or "").split(",") if s.strip()})
        n = None
    else:
        errs, n = check(wb, a.tab, a.clip, a.tap, a.complete, a.audit)
    for e in errs:
        print("ERROR", e)
    print("Kiểm truy vết: " + (f"{n} clip, " if n is not None else "cổng trước prompt, ") + (f"{len(errs)} ERROR" if errs else "ĐẠT"))
    sys.exit(1 if errs else 0)


if __name__ == "__main__":
    main()
