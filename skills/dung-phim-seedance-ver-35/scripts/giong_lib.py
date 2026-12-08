# -*- coding: utf-8 -*-
"""Đệm giọng trước đuôi (ver 24). Dùng chung cho sinh_prompt (khối SOUND), kiem_nhip (N04) và do_giong.py (D02).
Câu thoại cuối phải kết thúc trước đuôi tham chiếu ít nhất `dem_truoc_duoi_s` giây theo thời gian nói THẬN TRỌNG
(2,8 từ/giây, cộng 0,4 s cho mỗi chỗ ngắt: dấu chấm than, hỏi, ba chấm, hay chấm giữa câu), vì mô hình hay bắt đầu sớm và kéo dài câu cảm xúc."""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))


def load(path=None):
    path = path or os.path.join(HERE, "..", "assets", "nguong.json")
    with open(path, encoding="utf-8") as f:
        return json.load(f).get("giong", {})


def lines_of(text):
    """[(giây bắt đầu, lời)] từ các đoạn "Dialogue at X s {lời}" (khối SOUND)."""
    return [(float(m.group(1)), m.group(2).strip()) for m in re.finditer(r"Dialogue at (\d+(?:\.\d+)?) s \{([^}]*)\}", text)]


def breaks(line):
    body = line.strip()
    n = len(re.findall(r"\.\.\.|…", body))
    body = re.sub(r"\.\.\.|…", " ", body)
    n += len(re.findall(r"[.!?]\s+\S", body))     # dấu ngắt giữa câu
    n += 1 if re.search(r"[!?]$", body) else 0       # câu kết bằng ! hoặc ? kéo dài thêm
    return n


def planned_end(t0, line, g=None):
    g = g or load()
    words = len(line.split())
    return t0 + words / g.get("tu_moi_giay", 2.8) + g.get("ngat_them_s", 0.4) * breaks(line)


def last_end(text, g=None):
    ls = lines_of(text)
    if not ls:
        return None
    return max(planned_end(t, l, g) for t, l in ls)
