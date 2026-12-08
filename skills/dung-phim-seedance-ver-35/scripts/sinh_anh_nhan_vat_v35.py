#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sinh prompt ảnh tham chiếu NHÂN VẬT theo bố cục ver 35 (3 ô: cận mặt 3/4 | toàn thân chính diện KHÔNG đầu | toàn thân sau lưng CÓ đầu).
Nguồn: bảng NV_MOI (gói Jenova hoặc assets/mau_nv_moi.md) hoặc NV_PROFILE + NV_BIBLE của gói ngữ cảnh.
Dùng: python sinh_anh_nhan_vat_v35.py --nguon FILE.md --nhan-vat Marcus [--bo TÊN_BỘ] --out prompt.txt [--json ảnh.json]
Chỉ dùng cho nhân vật MỚI từ tập 6; ảnh đã tạo (tập 1-5) giữ nguyên bố cục cũ.
"""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec_lib as L

TEMPLATE = """Create a cinematic character reference sheet for a new character, on a plain flat mid-grey seamless background. Lay out THREE panels in a single horizontal row, separated by thin light-grey vertical borders, with consistent even lighting and even spacing. The face panel is the WIDEST, taking about half of the sheet; the two full-body panels are NARROWER (about a quarter each). The face close-up is the priority and must dominate the sheet.
* PANEL 1 (widest): close-up of the face and shoulders, the head turned 45 degrees from the camera (three-quarter view), gaze lifted slightly, calm neutral expression, real skin texture; the face fills most of the frame, the whole head is inside the panel, the collar and the tops of the shoulders are visible.
* PANEL 2 (narrow): full-body FRONT view, relaxed pose, arms at the sides, both hands and both shoes visible. Head, neck, hair and face NOT visible: HEAD AND NECK ARE ABSENT, obscured with blank background, as if photographed with no head at all; the collar stands open on empty background.
* PANEL 3 (narrow): full-body BACK view of the same person, the back of the head and hair visible: HEAD INCLUDED, seen from behind.
Only Panel 2 is missing the head; the other panels show the head normally. Panel 2 and Panel 3 have the same scale, height and floor line; no figure touches or runs off its panel.
THE PERSON: {name}, a real person of {heritage}, {age}, {build}, {marks}.
COSTUME "{bo}": {outfit}.
{fixed}Nothing else is worn or held: no ring, no earring, no necklace, no watch, no hat, no bag, no weapon, no phone, no gloves{noglasses}.
Photorealistic, shot on Kodak Vision3 250D, natural skin pores, fabric creases following the pose, lighting: {light}, natural muted colors, clean panel separation, thin borders. No text, no labels, no props.
"""


def fields(spec, nv, bo):
    rows = [r for r in spec.get("NV_MOI", []) if str(r["nhan_vat"]) == nv]
    if rows:
        r = rows[0]
        bo = bo or r["bo_trang_phuc"]
        return dict(name=nv, asset=r.get("ten_asset") or nv, heritage=r["goc_net_mat"], age=r["tuoi_nhom"], build=r["chieu_cao_build"], marks=r.get("dau_hieu") or "no other fixed marks",
                    outfit=r["mo_ta_en"], bo=bo, fixed=("Glasses are part of this person's fixed look and are worn in all three views. " if str(r.get("kinh_mat")) == "fixed" else ""),
                    noglasses=("" if str(r.get("kinh_mat")) == "fixed" else ", no glasses"), light=r.get("anh_sang") or "soft even studio light from the front-left and a gentle fill from the right")
    pr = [r for r in spec.get("NV_PROFILE", []) if str(r["nhan_vat"]) == nv]
    bb = [r for r in spec.get("NV_BIBLE", []) if str(r["nhan_vat"]) == nv and (not bo or str(r["bo"]) == bo)]
    if not pr or not bb or "no profile" in str(pr[0].get("goc_net_mat")).lower() or "not yet defined" in str(bb[0].get("mo_ta_en")).lower() or not pr[0].get("goc_net_mat"):
        sys.exit("Hồ sơ %s chưa đủ: cần bảng NV_MOI (heritage, tuổi, dáng, dấu hiệu, kính, trang phục) từ Jenova hoặc người dùng" % nv)
    p, b = pr[0], bb[0]
    return dict(name=nv, asset=nv, heritage=p["goc_net_mat"], age=p["tuoi_nhom"], build=p.get("ngoai_hinh_co_dinh") or "average build", marks=b.get("dau_hieu") or "no other fixed marks",
                outfit=b["mo_ta_en"], bo=b["bo"], fixed="", noglasses=", no glasses", light="soft even studio light from the front-left and a gentle fill from the right")


def build(spec, nv, bo=None):
    f = fields(spec, nv, bo)
    return TEMPLATE.format(**f), f


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--nguon", required=True); ap.add_argument("--nhan-vat", required=True); ap.add_argument("--bo")
    ap.add_argument("--out", required=True); ap.add_argument("--json")
    a = ap.parse_args()
    spec = L.parse_tables(open(a.nguon, encoding="utf-8").read())
    txt, f = build(spec, a.nhan_vat, a.bo)
    open(a.out, "w", encoding="utf-8").write(txt)
    if a.json:
        json.dump([{"loai": "Character", "ten": f["asset"], "dinh_kem": "", "prompt": txt, "ty_le": "16:9", "trang_thai": "Not created",
                    "ghi_chu": "ver 35 layout: 3 panels (3/4 face close-up | headless front full body | back full body with head)"}], open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("Đã ghi %s (%d ký tự)" % (a.out, len(txt)))


if __name__ == "__main__":
    main()
