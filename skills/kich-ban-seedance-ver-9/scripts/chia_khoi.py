# -*- coding: utf-8 -*-
"""Chia N tập thành 5 khối theo công thức đã chốt (làm tròn nửa lên trên mốc cộng dồn).
  python chia_khoi.py N [--json]        in bảng; --json in danh sách khối để nạp vào trạng thái
  python chia_khoi.py --test            chạy ca thử với bảng chuẩn
Công thức (nguồn: hướng dẫn gốc 'Blueprint theo paywall' cho 20 đến 80 tập; các dải khác do mình quy đổi, [BẠN QUY ĐỔI]):
  N dưới 20: 10/30/20/20/20 (N = 10 ra 1-3-2-2-2) khi N <= 10; 20/25/20/20/15 khi 11 <= N <= 19
  20 <= N <= 80: 12.5/25/25/25/12.5, mỗi khối tối thiểu 2 tập
  N > 80: 10/20/20/20/30
"""
import json, math, sys

PCT = {"mini": [10, 30, 20, 20, 20], "ngan": [20, 25, 20, 20, 15], "chuan": [12.5, 25, 25, 25, 12.5], "dai": [10, 20, 20, 20, 30]}


def round_half_up(x):
    return int(math.floor(x + 0.5))


def chia(n):
    if n <= 10:
        key = "mini"
    elif n < 20:
        key = "ngan"
    elif n <= 80:
        key = "chuan"
    else:
        key = "dai"
    cum, acc = [], 0.0
    for p in PCT[key]:
        acc += p
        cum.append(round_half_up(n * acc / 100.0))
    cum[-1] = n
    sizes = [cum[0]] + [cum[i] - cum[i - 1] for i in range(1, 5)]
    if n >= 20:
        # mỗi khối tối thiểu 2 tập: lấy từ khối lớn nhất
        for i in range(5):
            while sizes[i] < 2:
                j = max(range(5), key=lambda k: sizes[k])
                sizes[j] -= 1
                sizes[i] += 1
    blocks, start = [], 1
    for i, s in enumerate(sizes, 1):
        blocks.append({"id": i, "from": start, "to": start + s - 1, "size": s})
        start += s
    return key, blocks


STANDARD = {20: [3, 5, 5, 5, 2], 30: [4, 7, 8, 7, 4], 40: [5, 10, 10, 10, 5], 50: [6, 13, 12, 13, 6],
            60: [8, 15, 15, 15, 7], 80: [10, 20, 20, 20, 10], 100: [10, 20, 20, 20, 30], 10: [1, 3, 2, 2, 2]}


def test():
    bad = 0
    for n, want in STANDARD.items():
        got = [b["size"] for b in chia(n)[1]]
        ok = got == want
        bad += (not ok)
        print(("OK  " if ok else "HỎNG"), n, got, "" if ok else f"(chuẩn {want})")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    if "--test" in sys.argv:
        test()
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    n = int(sys.argv[1])
    key, blocks = chia(n)
    if "--json" in sys.argv:
        print(json.dumps({"n": n, "dai": key, "blocks": blocks, "paywall": [b["to"] for b in blocks[:-1]]}, ensure_ascii=False))
    else:
        print(f"N = {n} tập (dải {key})")
        for b in blocks:
            tag = "  <- ngưỡng paywall: câu treo mở, KHÔNG giải quyết" if b["id"] < 5 else ""
            print(f"  Khối {b['id']}: tập {b['from']} đến {b['to']} ({b['size']} tập){tag}")
