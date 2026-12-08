#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Sinh prompt hỏi Jenova tập N từ gói ngữ cảnh (ver 34). Kiểm gói ngữ cảnh trước (kiem_goi_ngu_canh), rồi lắp mẫu assets/prompt_jenova_mau.md.
Dùng: python sinh_prompt_jenova.py GOI_NGU_CANH.md --tap 5 --out prompt_t5.txt
"""
import argparse, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import spec_lib as L
import kiem_goi_ngu_canh as C

ROOT = os.path.dirname(HERE)


def md_table(rows, cols=None):
    if not rows:
        return "(none)"
    cols = cols or list(rows[0].keys())
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        out.append("| " + " | ".join("" if r.get(c) is None else str(r.get(c)).replace("|", "/") for c in cols) + " |")
    return "\n".join(out)


def section(name, spec):
    return "### %s\n%s" % (name, md_table(spec.get(name, [])))


def build(spec, n):
    tpl = open(os.path.join(ROOT, "assets", "prompt_jenova_mau.md"), encoding="utf-8").read()
    sr = {str(r["muc"]): r["noi_dung"] for r in spec["SERIES"]}
    series = "\n\n".join([
        "### SERIES\n" + "\n".join("- %s: %s" % (k, v) for k, v in sr.items()),
        section("CAU_TRUC", spec), section("NV_PROFILE", spec), section("NV_BIBLE", spec), section("DIADIEM", spec),
        section("DAOCU", spec), section("BIMAT_SERIES", spec), section("LUAT_THE_GIOI", spec), section("QUY_UOC_QUAY", spec)])
    done = [r for r in spec["TAP_TOMTAT"] if int(r["tap"]) < n]
    cur = [r for r in spec["TAP_TOMTAT"] if int(r["tap"]) == n]
    fut = [r for r in spec["TAP_TOMTAT"] if int(r["tap"]) > n]
    prev = [r for r in spec["TRANGTHAI_CUOI_TAP_TRUOC"] if int(r["tap"]) == n - 1]
    rep = {
        "{TEN_PHIM}": sr["ten_phim"], "{N_MINUS_1}": str(n - 1), "{N}": str(n),
        "{SERIES_TEXT}": series,
        "{TAP_TRUOC_TEXT}": "Episodes already made (the video of each was generated and reviewed; 'ghi_chu_video' says where the real video differs from the script):\n" + md_table(done),
        "{TRANGTHAI_TEXT}": md_table(prev),
        "{TAP_N_TEXT}": md_table(cur) + "\nLater episodes (do not reveal their secrets early, but plant what they need):\n" + md_table(fut, ["tap", "ten", "dien_bien", "bi_mat_moi", "cau_treo"]),
        "{YEU_CAU_TEXT}": "\n".join("- " + r["yeu_cau"] for r in spec["YEU_CAU_RIENG_TAP"] if int(r["tap"]) == n),
        "{MAU_THUAN_TEXT}": md_table(spec["MAU_THUAN_CAN_GIAI_QUYET"]),
        "{LOI_TEXT}": md_table(spec["LOI_JENOVA"]),
    }
    for k in sorted(rep, key=len, reverse=True):
        tpl = tpl.replace(k, rep[k])
    return tpl


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("goi"); ap.add_argument("--tap", type=int, required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    spec = L.parse_tables(open(a.goi, encoding="utf-8").read())
    errs = C.run(spec, a.tap)
    if errs:
        L.report(errs, "")
        sys.exit("Gói ngữ cảnh chưa đạt: sửa rồi chạy lại")
    txt = build(spec, a.tap)
    open(a.out, "w", encoding="utf-8").write(txt)
    print("Đã ghi %s (%d ký tự, %d từ)" % (a.out, len(txt), len(txt.split())))


if __name__ == "__main__":
    main()
