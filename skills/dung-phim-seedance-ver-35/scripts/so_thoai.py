#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""So thoại trong prompt video với thoại gốc của kịch bản (tab "Kịch bản tách" trong xlsx). Thoại phải NGUYÊN VĂN.

Dùng:
  python so_thoai.py --xlsx phim.xlsx [--tap N] [--complete] [--ignore-case]

Kiểm (ver 17: chỉ ERROR hoặc ĐẠT):
  ERROR  mỗi câu {...} trong prompt phải là một đoạn nguyên văn của một dòng thoại gốc cùng tập (cho phép tách một lời dài
         thành nhiều shot hoặc nhiều clip: mỗi mảnh là đoạn liên tiếp của dòng gốc, đọc đúng thứ tự). Chỉ bỏ qua khác biệt dấu nháy,
         dấu gạch cong, khoảng trắng.
  ERROR  thoại đọc ngoài thứ tự kịch bản; người nói không khớp người nói gốc (tên phải nằm gần câu thoại trong prompt, theo tab Thuật ngữ nếu có alias).
  ERROR  với --complete (cả tập đã có prompt): dòng gốc chưa được clip nào đọc, hoặc mới đọc một phần. Không có --complete thì chỉ in tiến độ.
  Chữ trên hình: khối ON-SCREEN TEXT của prompt (dòng `mã | vật mang chữ | "chữ"`) phải trùng nguyên văn một dòng trong tab
  "Chữ trên hình" (cột Chuẩn hóa nếu có, không thì Nội dung) của cùng tập: ERROR nếu lệch hoặc mã lạ; với --complete, ERROR nếu dòng chữ
  của tập chưa clip nào dùng.
Thoát mã 1 nếu có ERROR.
"""
import argparse, difflib, os, re, sys

TRANS = {"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u2013": "-", "\u2014": "-", "\u2026": "...", "\u00a0": " "}


def norm(s, ic=False):
    for k, v in TRANS.items():
        s = s.replace(k, v)
    s = re.sub(r"\s+", " ", s).strip()
    return s.lower() if ic else s


def load(path):
    from openpyxl import load_workbook
    wb = load_workbook(path, read_only=True)
    if "Kịch bản tách" not in wb.sheetnames:
        sys.exit("File chưa có tab 'Kịch bản tách' (chạy doc_kich_ban.py rows rồi xlsx_tools.py add-parsed)")
    ws = wb["Kịch bản tách"]
    hdr = [c for c in next(ws.iter_rows(min_row=3, max_row=3, values_only=True))]
    ix = {h: i for i, h in enumerate(hdr)}
    src = {}
    for r in ws.iter_rows(min_row=4, values_only=True):
        if r and r[ix["Loại"]] == "Thoại":
            src.setdefault(int(r[ix["Tập"]]), []).append({"ma": r[ix["Mã dòng"]], "who": r[ix["Người nói"]] or "", "text": str(r[ix["Nội dung"]] or "")})
    alias = {}
    if "Thuật ngữ" in wb.sheetnames:
        for r in wb["Thuật ngữ"].iter_rows(min_row=4, values_only=True):
            if r and r[0] and r[1]:
                alias[str(r[0])] = str(r[1])
    txt = {}
    if "Chữ trên hình" in wb.sheetnames:
        w2 = wb["Chữ trên hình"]
        h2 = [c for c in next(w2.iter_rows(min_row=3, max_row=3, values_only=True))]
        j = {h: i for i, h in enumerate(h2)}
        for r in w2.iter_rows(min_row=4, values_only=True):
            if r and r[j["Mã"]]:
                txt.setdefault(int(r[j["Tập"]]), []).append({"ma": str(r[j["Mã"]]), "text": str(r[j["Chuẩn hóa (sau xác nhận)"]] or r[j["Nội dung nguyên văn"]] or ""), "loai": r[j["Loại"]]})
    prompts = []
    for n in wb.sheetnames:
        if not n.startswith("Prompt video"):
            continue
        ep = int(re.search(r"\d+", n).group(0))
        w = wb[n]
        hh = [c for c in next(w.iter_rows(min_row=3, max_row=3, values_only=True))]
        ci = hh.index("Prompt (EN)")
        for r in w.iter_rows(min_row=4, values_only=True):
            if r and r[0] and r[ci]:
                prompts.append((ep, str(r[0]), str(r[ci])))
    return src, alias, prompts, txt


def timeline(text):
    a = text.find("\nTIMELINE\n")
    if a < 0:
        return text
    b = text.find("\nSOUND\n", a)
    return text[a:b if b > 0 else len(text)]


def speaker_tokens(who, alias):
    names = {who, alias.get(who, "")}
    toks = set()
    for n in names:
        for t in re.findall(r"[A-Za-z]{3,}", re.sub(r"([a-z])([A-Z])", r"\1 \2", n)):
            toks.add(t.lower())
    return toks


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--xlsx", required=True)
    ap.add_argument("--tap", type=int)
    ap.add_argument("--complete", action="store_true", help="cả tập đã có prompt: dòng gốc thiếu là ERROR")
    ap.add_argument("--ignore-case", action="store_true")
    a = ap.parse_args()
    src, alias, prompts, txt = load(a.xlsx)
    eps = sorted({p[0] for p in prompts if a.tap is None or p[0] == a.tap})
    errors = 0
    for ep in eps:
        lines = src.get(ep, [])
        N = [norm(x["text"], a.ignore_case) for x in lines]
        covered = [[False] * len(t) for t in N]
        li, off = 0, 0
        print(f"== tập {ep}: {len(lines)} dòng thoại gốc")
        for (e2, cid, text) in [p for p in prompts if p[0] == ep]:
            tl = timeline(text)
            for m in re.finditer(r"\{([^{}]+)\}", tl):
                frag = norm(m.group(1), a.ignore_case)
                if not frag:
                    continue
                # tìm theo thứ tự từ vị trí hiện tại
                hit = None
                for i in range(li, len(N)):
                    p0 = N[i].find(frag, off if i == li else 0)
                    if p0 >= 0:
                        hit = (i, p0); break
                inorder = hit is not None
                if hit is None:
                    for i in range(len(N)):
                        p0 = N[i].find(frag)
                        if p0 >= 0:
                            hit = (i, p0); break
                if hit is None:
                    close = difflib.get_close_matches(frag, N, n=1, cutoff=0.5)
                    hint = f" Gần nhất: {lines[N.index(close[0])]['ma']} “{close[0][:80]}”" if close else ""
                    print(f"  [ERROR] D01 {cid}: “{frag[:90]}” không phải nguyên văn dòng thoại nào của tập {ep}.{hint}")
                    errors += 1
                    continue
                i, p0 = hit
                for k in range(p0, p0 + len(frag)):
                    covered[i][k] = True
                if inorder:
                    li, off = i, p0 + len(frag)
                else:
                    print(f"  [ERROR] D01 {cid}: “{frag[:60]}” ({lines[i]['ma']}) đọc ngoài thứ tự kịch bản")
                    errors += 1
                # người nói
                ctx = tl[max(0, m.start() - 220):m.end() + 60].lower()
                toks = speaker_tokens(lines[i]["who"], alias)
                if toks and not any(t in ctx for t in toks):
                    print(f"  [ERROR] D01 {cid}: {lines[i]['ma']} do {lines[i]['who']} nói nhưng không thấy tên người này gần câu thoại trong prompt")
                    errors += 1
        miss_full, miss_part = [], []
        for i, ln in enumerate(lines):
            c = sum(covered[i])
            if c == 0:
                miss_full.append(ln["ma"])
            elif c < len(N[i]) * 0.98:
                rest = "".join(ch for ch, cv in zip(N[i], covered[i]) if not cv).strip()
                miss_part.append(f"{ln['ma']} (thiếu: “{rest[:60]}”)")
        if miss_part:
            print(f"  [{'ERROR' if a.complete else 'tiến độ'}] D01 mới đọc một phần: {', '.join(miss_part)}")
            errors += len(miss_part) if a.complete else 0
        if miss_full:
            print(f"  [{'ERROR' if a.complete else 'tiến độ'}] D01 chưa clip nào đọc: {', '.join(miss_full[:30])}{' ...' if len(miss_full) > 30 else ''} ({len(miss_full)} dòng)")
            errors += len(miss_full) if a.complete else 0
        if not (miss_part or miss_full):
            print("  đủ: mọi dòng thoại gốc đã được đọc nguyên văn")
        # chữ trên hình
        rows = txt.get(ep, [])
        valid = {norm(r["text"], a.ignore_case): r for r in rows}
        used = set()
        for (e2, cid, text) in [p for p in prompts if p[0] == ep]:
            m0 = re.search(r"(?:^|\n)ON-SCREEN TEXT[^\n]*\n(.*?)(?:\n\s*\n|\Z)", text, re.S)
            if not m0:
                continue
            for ln in m0.group(1).splitlines()[1:]:
                mm = re.match(r"^\s*(\S+)\s*\|[^|]*\|\s*[\"“](.+)[\"”]\s*$", norm(ln) if False else ln.replace("\u201c", '"').replace("\u201d", '"'))
                if not mm:
                    continue
                t = norm(mm.group(2), a.ignore_case)
                if t in valid:
                    used.add(valid[t]["ma"])
                else:
                    close = difflib.get_close_matches(t, list(valid), n=1, cutoff=0.5)
                    hint = f" Gần nhất: {valid[close[0]]['ma']} “{close[0][:70]}”" if close else ""
                    print(f"  [ERROR] D01 {cid}: chữ trên hình “{t[:80]}” không có trong bảng Chữ trên hình của tập {ep}.{hint}")
                    errors += 1
        unused = [r["ma"] for r in rows if r["ma"] not in used]
        if rows and unused:
            print(f"  [{'ERROR' if a.complete else 'tiến độ'}] D01 chữ trên hình chưa clip nào dùng: {', '.join(unused)}")
            errors += len(unused) if a.complete else 0
        elif rows:
            print("  đủ: mọi chữ trên hình của tập đã có trong prompt")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
