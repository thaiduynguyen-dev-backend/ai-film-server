# -*- coding: utf-8 -*-
"""Cầu nối: đọc và kiểm một tập kịch bản bằng chính các script của skill v9, trả kết quả dạng JSON.

Không sửa logic của skill: chỉ import các hàm có sẵn (kb_tap_reader.parse_tap, kiem_tap.check,
nhap_kich_ban.report) rồi gom kết quả để backend trả cho giao diện.

Dùng:
  python import_tap.py --skills DIR_SKILL_DUNG_PHIM --script TAP.md
  python import_tap.py --skills DIR_SKILL_DUNG_PHIM --xlsx FILE.xlsx [--tap N]

Thoát mã 0 và in JSON ở stdout. Lỗi đọc: in {"error": "..."} và thoát mã 2.
"""
import argparse
import json
import os
import re
import sys
import types


def fail(msg, code=2):
    sys.stdout.write(json.dumps({"error": msg}, ensure_ascii=False))
    sys.exit(code)


def split_blocks(text, KP):
    """Tách prompt đầy đủ thành 12 khối của tool. Phần mở đầu (trước REFERENCES) là khối Materials."""
    lines = text.replace("\r\n", "\n").split("\n")
    sec, _order = KP.split_sections(lines)
    first = None
    for i, ln in enumerate(lines):
        s = ln.strip()
        if any(s == h or s.startswith(h + " (") for h in KP.HEADERS):
            first = i
            break
    blocks = {"Materials": "\n".join(lines[: first if first is not None else len(lines)]).strip()}
    for h in ("REFERENCES", "CAST RULES", "SCENE", "SPATIAL LOCK", "START STATE", "CAMERA", "HARD RULES", "TIMELINE", "SOUND"):
        if h in sec:
            blocks[h] = "\n".join(sec[h]).strip()
    # NEGATIVES + dòng FINAL CHECK (split_sections coi FINAL CHECK là tiêu đề riêng nên lấy lại từ văn bản gốc)
    final_line = next((ln for ln in lines if ln.strip().startswith("FINAL CHECK:")), "")
    parts = [x for x in ("\n".join(sec.get("NEGATIVES", [])).strip(), final_line.strip()) if x]
    if parts:
        blocks["NEGATIVES + FINAL CHECK"] = "\n".join(parts)
    idx = next((i for i, ln in enumerate(lines) if ln.strip().startswith("Lighting:")), None)
    if idx is not None:
        blocks["Lighting"] = "\n".join(lines[idx:]).strip()
    return blocks


def read_prompts(xlsx, tap_no, KP):
    """Đọc tab 'Prompt video T{N}' do skill dựng phim ghi: shot list, prompt, trạng thái đầu/cuối clip..."""
    from openpyxl import load_workbook
    wb = load_workbook(xlsx, data_only=False)
    name = f"Prompt video T{tap_no}"
    if name not in wb.sheetnames:
        return []
    ws = wb[name]
    head = {}
    for c in ws[3]:
        if c.value:
            head[str(c.value).strip()] = c.column - 1

    def col(row, *names):
        for n in names:
            for h, i in head.items():
                if h.startswith(n):
                    v = row[i] if i < len(row) else None
                    return "" if v is None else str(v).strip()
        return ""

    def num(x):
        try:
            return float(str(x).replace(",", "."))
        except Exception:  # noqa: BLE001
            return 0

    def csv(x):
        return [y.strip() for y in x.split(",") if y.strip()]

    out = []
    for row in ws.iter_rows(min_row=4, values_only=True):
        clip = col(row, "Clip")
        if not re.fullmatch(r"T\d+C\d+", clip):
            continue
        prompt = col(row, "Prompt (EN)")
        shots = []
        for ln in col(row, "Shot list").split("\n"):
            parts = [x.strip() for x in ln.split("|")]
            if len(parts) >= 3 and re.fullmatch(r"S\d+", parts[0]):
                shots.append({"id": parts[0], "time": parts[1], "frame": parts[2],
                              "station": parts[3] if len(parts) > 3 else "", "move": parts[4] if len(parts) > 4 else ""})
        first = col(row, "Ảnh đầu")
        out.append({
            "clip": clip, "scene": col(row, "Cảnh"), "seconds": num(col(row, "Thời lượng")), "shotCount": int(num(col(row, "Số shot"))),
            "refs": csv(col(row, "Tham chiếu")), "audio": csv(col(row, "Audio")), "firstFrame": "" if first.lower() in ("không", "khong", "none") else first,
            "shots": shots, "prompt": prompt, "chars": len(prompt), "blocks": split_blocks(prompt, KP) if prompt else {},
            "dialogue": col(row, "Thoại"), "startState": col(row, "Trạng thái đầu"), "endState": col(row, "Trạng thái cuối"),
            "review": col(row, "Phản biện"), "warning": col(row, "Cảnh báo"), "risk": col(row, "Mức rủi ro"), "rule": col(row, "Quy tắc"),
        })
    return out


def read_file_meta(xlsx, tap_no):
    """Phiên bản skill đã ghi file và kết quả tự kiểm ghi trong file (để so với bộ kiểm của tool)."""
    from openpyxl import load_workbook
    wb = load_workbook(xlsx, read_only=True, data_only=True)
    ver, chk = "", ""
    try:
        if "Trạng thái kịch bản" in wb.sheetnames:
            for row in wb["Trạng thái kịch bản"].iter_rows(max_row=4, values_only=True):
                m = re.search(r"kich-ban-seedance-ver-(\d+)", " ".join(str(x) for x in row if x))
                if m:
                    ver = m.group(1)
                    break
        if "Chỉ mục kịch bản" in wb.sheetnames:
            hdr = None
            for row in wb["Chỉ mục kịch bản"].iter_rows(values_only=True):
                if row and row[0] == "Tập":
                    hdr = [str(x or "").strip() for x in row]
                    continue
                if hdr and row and str(row[0]).strip() == str(tap_no) and "Kiểm" in hdr:
                    chk = str(row[hdr.index("Kiểm")] or "").strip()
                    break
    finally:
        wb.close()
    return ver, chk


def read_plans(xlsx):
    """Kế hoạch ảnh tham chiếu và giọng từ hai tab của skill."""
    from openpyxl import load_workbook
    wb = load_workbook(xlsx, data_only=True)
    imgs, voices = [], []
    if "Ảnh tham chiếu" in wb.sheetnames:
        hdr = None
        for row in wb["Ảnh tham chiếu"].iter_rows(values_only=True):
            if row and row[0] == "STT":
                hdr = [str(x or "").strip() for x in row]
                continue
            if hdr and row and len(row) > 2 and row[2]:
                d = dict(zip(hdr, row))
                imgs.append({"type": str(d.get("Loại") or ""), "name": str(d.get("Tên asset") or ""), "usedFor": str(d.get("Dùng cho") or ""),
                             "prompt": str(d.get("Prompt ảnh (EN)") or ""), "ratio": str(d.get("Tỉ lệ") or ""), "status": str(d.get("Trạng thái") or "")})
    if "Voice tham chiếu" in wb.sheetnames:
        hdr = None
        for row in wb["Voice tham chiếu"].iter_rows(values_only=True):
            if row and row[0] == "Tên audio":
                hdr = [str(x or "").strip() for x in row]
                continue
            if hdr and row and row[0]:
                d = dict(zip(hdr, row))
                voices.append({"name": str(d.get("Tên audio") or ""), "who": str(d.get("Nhân vật") or ""),
                               "desc": str(d.get("Mô tả giọng (EN, dán vào ElevenLabs)") or ""),
                               "sample": str(d.get("Câu thoại mẫu (EN)") or ""), "state": str(d.get("Trạng thái") or "")})
    return imgs, voices


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skills", required=True, help="thư mục skill dung-phim-seedance-ver-9")
    ap.add_argument("--script")
    ap.add_argument("--xlsx")
    ap.add_argument("--tap", type=int)
    ap.add_argument("--level", choices=["NHE", "VUA"])
    a = ap.parse_args()

    # Skill ver 20 (một skill, không có kb_tap_reader): chuyển sang cầu nối riêng
    if os.path.exists(os.path.join(os.path.abspath(a.skills), "scripts", "doc_kich_ban.py")):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import import_v20
        import_v20.run(a)
        return

    dp = os.path.join(os.path.abspath(a.skills), "scripts")
    kb =os.path.join(os.path.dirname(os.path.abspath(a.skills)), "kich-ban-seedance-ver-9", "scripts")
    for d in (dp, kb):
        if not os.path.isdir(d):
            fail(f"Không thấy thư mục skill: {d}")
        sys.path.insert(0, d)

    try:
        import kb_tap_reader as K      # đọc tệp tập (bản của skill dựng phim)
        import kb_lib as KB            # bản của skill kịch bản, kiem_tap dùng bản này
        import kiem_tap as KT          # kiểm tệp tập: mã E (lỗi) và W (cảnh báo)
        import nhap_kich_ban as N      # báo cáo nhập: gộp beat thành clip, tài sản mới, cần xác nhận
    except Exception as e:  # noqa: BLE001
        fail(f"Không nạp được script của skill: {e}")

    wb, taps_available, source = None, [], None
    if a.script:
        text = K.read_text(a.script)
        source = "kbtap"
    elif a.xlsx:
        from openpyxl import load_workbook
        wb = load_workbook(a.xlsx)
        taps_available = sorted(int(m.group(1)) for m in (re.fullmatch(r"Kịch bản T(\d+)", s) for s in wb.sheetnames) if m)
        if not taps_available:
            fail("File xlsx không có tab nào tên 'Kịch bản T{N}' (ví dụ 'Kịch bản T1'). "
                 "Nhờ skill kich-ban-seedance-ver-9 nhúng tập vào file (state_tool.py add-script). "
                 "Nếu file do skill ver 20 xuất (có tab 'Kịch bản tách'), chọn skill ver 20 ở ô 'Skill dựng phim'.")
        n = a.tap if a.tap in taps_available else taps_available[-1]
        text, wb = N.script_from_xlsx(a.xlsx, n)
        source = "xlsx"
    else:
        fail("Cần --script hoặc --xlsx.")

    tap = K.parse_tap(text)
    if tap.number is None or not tap.beats:
        fail("Không đọc được tập: thiếu tiêu đề '=== TẬP N: Tiêu đề ===' hoặc không có beat nào ([B1], [B2]...). "
             "Kiểm lại đúng định dạng KB-TAP v1.")

    ns = types.SimpleNamespace(level=a.level, xlsx=a.xlsx, tap=tap.number, script=a.script, write=False, json=True, paywall=False)

    # --- 1. Kiểm (E = lỗi phải sửa, W = cảnh báo)
    items = []
    try:
        report_kb, lang, level = KT.check(KB.parse_tap(text), ns, None, None)
        items = [{"level": "E" if x["code"].startswith("E") else "W", "code": x["code"], "where": x["where"], "msg": x["msg"]} for x in report_kb.items]
    except Exception as e:  # noqa: BLE001
        lang, level = "EN", a.level or "NHE"
        items = [{"level": "E", "code": "E00", "where": "kiểm", "msg": f"Không chạy được bộ kiểm: {e}"}]

    # --- 2. Báo cáo nhập: gộp beat, tài sản mới, câu hỏi cần xác nhận
    _, clips, ask, kind = N.report(tap, wb, ns)
    kind_letter = kind[0] if isinstance(kind, (tuple, list)) else kind
    kind_reason = kind[1] if isinstance(kind, (tuple, list)) and len(kind) > 1 else ""
    if not isinstance(kind, (tuple, list)):
        kind_letter, kind_reason = N.end_kind(tap.meta)

    beat_clip = {}
    clip_list = []
    for i, (bs, sec, shots) in enumerate(clips, 1):
        code = f"T{tap.number}C{i:02d}"
        clip_list.append({"clip": code, "beats": [b.id for b in bs], "seconds": sec, "shots": shots})
        for b in bs:
            beat_clip[b.id] = code

    # --- 3. Beat: hành động, thoại, có chạm người không
    beats = []
    for b in tap.beats:
        actions = [it[1] for it in b.items if it[0] == "action"]
        dialogs = [{"speaker": it[1].speaker, "code": it[1].code, "flag": it[1].flag, "quote": it[1].quote or ""} for it in b.items if it[0] == "dialogue"]
        text_all = " ".join(actions)
        contact = False
        for m in re.finditer(KT.CONTACT_CORE, text_all, re.I):
            if not KT.SELF_AFTER.match(text_all[m.end():]):
                contact = True
                break
        beats.append({"id": b.id, "scene": b.scene, "text": text_all, "dialogs": dialogs, "contact": contact,
                      "enter": [x[0] for x in b.vao], "exit": [x[0] for x in b.ra], "clip": beat_clip.get(b.id, "")})

    # --- 4. Tài sản mới / chưa có ảnh: khai trong META và các dòng 'chưa có trong file' của báo cáo
    assets, seen = [], set()
    for nm in N.names_in(tap.meta.get("tai_san_moi", "")):
        if nm not in seen:
            seen.add(nm)
            assets.append({"name": nm, "type": "Khai trong META"})
    for line in ask:
        m = re.match(r"(Nhân vật|Đạo cụ|Địa điểm)\s+([A-Z][A-Za-z0-9]*)\s+chưa có", line)
        if m and m.group(2) not in seen:
            seen.add(m.group(2))
            assets.append({"name": m.group(2), "type": m.group(1)})

    est = {}
    try:
        est = K.estimate(tap)
    except Exception:  # noqa: BLE001
        pass

    out = {
        "source": source,
        "tap": tap.number,
        "title": tap.title,
        "taps": taps_available,
        "language": lang,
        "level": level,
        "meta": tap.meta,
        "characters": [c for c in tap.init.keys() if c != "chung"],
        "init": {c: {k: str(v) for k, v in kv.items()} for c, kv in tap.init.items()},
        "scenes": [sc["id"] for sc in tap.scenes],
        "kieu_ket": kind_letter,
        "kieu_ket_ly_do": kind_reason,
        "beats": beats,
        "clips": clip_list,
        "assets": assets,
        "questions": [{"id": i + 1, "q": q} for i, q in enumerate(ask)],
        "check": {
            "errors": sum(1 for x in items if x["level"] == "E"),
            "warnings": sum(1 for x in items if x["level"] == "W"),
            "items": items,
        },
        "estimate": est,
        "toolSkill": (re.search(r"ver-(\d+)", os.path.basename(os.path.dirname(kb + os.sep))) or re.search(r"ver-(\d+)", kb) or [None, ""])[1],
    }
    # --- 5. Tab 'Prompt video T{N}', kế hoạch ảnh và giọng (chỉ có khi nhập từ xlsx)
    if a.xlsx:
        try:
            import kiem_prompt as KP
            out["prompts"] = read_prompts(a.xlsx, tap.number, KP)
            out["imagePlans"], out["voicePlans"] = read_plans(a.xlsx)
            fv, fc = read_file_meta(a.xlsx, tap.number)
            out["fileSkill"], out["fileCheck"] = fv, fc
        except Exception as e:  # noqa: BLE001
            out["prompts"], out["imagePlans"], out["voicePlans"] = [], [], []
            out["promptsError"] = str(e)
    sys.stdout.write(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:  # noqa: BLE001
        pass
    main()
