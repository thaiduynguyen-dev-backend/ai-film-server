#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm prompt ảnh nhân vật bố cục ver 35. Chỉ ERROR hoặc ĐẠT.
I01 thiếu ba ô (THREE panels, PANEL 1/2/3) · I02 ô 2 không ghi vắng đầu và cổ (HEAD AND NECK ARE ABSENT) · I03 ô 3 không ghi có đầu từ phía sau (HEAD INCLUDED)
I04 ô 1 không phải cận mặt 3/4 · I05 thiếu nền xám phẳng hoặc 'no text' · I06 đồ tháo được (từ khóa đạo cụ) nằm trong dòng COSTUME/THE PERSON · I07 có chữ không phải tiếng Anh
I08 thiếu dòng 'Nothing else is worn or held' · I09 kính: chỉ được có khi khai 'fixed' (câu Glasses are part of...), nếu không phải ghi 'no glasses'
Dùng: python kiem_anh_nhan_vat_v35.py PROMPT.txt [--goi goi_ngu_canh.md]   (--goi: lấy từ khóa đạo cụ từ bảng DAOCU)
"""
import argparse, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spec_lib as L

VI = re.compile(r"[àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ]", re.I)


def run(txt, props=()):
    E = []
    for k in ("THREE panels", "PANEL 1", "PANEL 2", "PANEL 3"):
        if k not in txt:
            E.append("I01 thiếu '%s'" % k)
    p2 = txt.split("PANEL 2")[-1].split("PANEL 3")[0] if "PANEL 2" in txt else ""
    p3 = txt.split("PANEL 3")[-1].split("Only Panel 2")[0] if "PANEL 3" in txt else ""
    p1 = txt.split("PANEL 1")[-1].split("PANEL 2")[0] if "PANEL 1" in txt else ""
    if "HEAD AND NECK ARE ABSENT" not in p2 or "FRONT" not in p2:
        E.append("I02 ô 2 phải là toàn thân chính diện và ghi 'HEAD AND NECK ARE ABSENT'")
    if "HEAD INCLUDED" not in p3 or "BACK" not in p3:
        E.append("I03 ô 3 phải là toàn thân sau lưng và ghi 'HEAD INCLUDED'")
    if "three-quarter" not in p1 or "close-up" not in p1 or "WIDEST" not in txt:
        E.append("I04 ô 1 phải là cận mặt three-quarter")
    if "mid-grey" not in txt or "No text" not in txt:
        E.append("I05 thiếu nền 'mid-grey' hoặc 'no text'")
    person = txt.split("THE PERSON")[-1].split("Nothing else")[0] if "THE PERSON" in txt else ""
    for pk in props:
        if re.search(r"\b%s\b" % re.escape(pk), person, re.I):
            E.append("I06 đồ tháo được '%s' nằm trong mô tả nhân vật/trang phục (phải là đạo cụ riêng)" % pk)
    if VI.search(txt):
        E.append("I07 prompt có chữ tiếng Việt")
    if "Nothing else is worn or held" not in txt:
        E.append("I08 thiếu 'Nothing else is worn or held'")
    glasses_fixed = "Glasses are part of" in txt
    if re.search(r"\bglasses\b", person, re.I) and not glasses_fixed and "no glasses" not in txt:
        E.append("I09 có kính nhưng không khai là cố định")
    if not glasses_fixed and "no glasses" not in txt:
        E.append("I09 phải ghi 'no glasses' khi kính không cố định")
    return E


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prompt"); ap.add_argument("--goi")
    a = ap.parse_args()
    props = []
    if a.goi:
        t = L.parse_tables(open(a.goi, encoding="utf-8").read())
        for r in t.get("DAOCU", []):
            for k in str(r.get("tu_khoa") or "").split("|"):
                if k.strip():
                    props.append(k.strip())
    sys.exit(L.report(run(open(a.prompt, encoding="utf-8").read(), props), "prompt ảnh nhân vật ver 35 ĐẠT"))


if __name__ == "__main__":
    main()
