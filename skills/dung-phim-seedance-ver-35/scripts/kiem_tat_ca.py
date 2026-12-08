#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""[ver 33: dùng kiem_v33.py cho clip ver 33; file này chỉ còn cho xlsx ver 30/31]
Chạy mọi cổng kiểm của Bước 5 theo thứ tự và in một bảng tổng (ver 23).

Dùng:
  python kiem_tat_ca.py --xlsx phim.xlsx [--tap N] [--complete] [--last-clip T1C09[,T1C10]] [--audit] [--verbose]

Thứ tự: kiem_prompt (từng clip; clip trong --last-clip chạy với --last-clip none), kiem_noi_clip, kiem_nhip, so_thoai,
kiem_bo_canh, kiem_truy_vet, kiem_lean (L01 đến L10, V11 trên prompt lean; các cổng khác kiểm bản đầy đủ dựng từ cùng đặc tả), kiem_mat_bang (ver 25), kiem_vi_tri (P01 đến P06, V01 đến V10), kiem_nhan_qua. Thoát mã 1 nếu có cổng nào còn ERROR. Mặc định chỉ in dòng ERROR và NGOẠI LỆ của từng cổng;
--verbose in toàn bộ. Cổng nào thiếu dữ liệu (chưa có tab) vẫn chạy: script con tự báo.
"""
import argparse, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def run(script, *args):
    r = subprocess.run([sys.executable, os.path.join(HERE, script), *args], capture_output=True, text=True, encoding="utf-8")
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def full_copy(xlsx):
    """ver 26: prompt lean ở cột Prompt (EN); các cổng cũ kiểm bản đầy đủ dựng từ cùng đặc tả (lưu nén trong tab Đặc tả, khóa full_z) trên một bản sao tạm."""
    import base64, tempfile, zlib
    from openpyxl import load_workbook
    import bo_canh_lib as L, kiem_lean as KL
    wb = load_workbook(xlsx)
    sp = L.specs(wb)
    n = 0
    for tn in wb.sheetnames:
        if not tn.startswith("Prompt video"):
            continue
        ws = wb[tn]
        hdr = {ws.cell(3, c).value: c for c in range(1, ws.max_column + 1)}
        for r in range(4, ws.max_row + 1):
            cid, txt = ws.cell(r, hdr["Clip"]).value, ws.cell(r, hdr["Prompt (EN)"]).value
            if cid and txt and KL.is_lean(txt) and sp.get(str(cid), {}).get("full_z"):
                ws.cell(r, hdr["Prompt (EN)"]).value = zlib.decompress(base64.b64decode(sp[str(cid)]["full_z"])).decode("utf-8")
                n += 1
    if not n:
        return xlsx
    tmp = os.path.join(tempfile.mkdtemp(), os.path.basename(xlsx))
    wb.save(tmp)
    return tmp


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--xlsx", required=True)
    ap.add_argument("--tap")
    ap.add_argument("--complete", action="store_true", help="cả tập đã có prompt: so_thoai và kiem_truy_vet kiểm đủ dòng")
    ap.add_argument("--last-clip", default="", help="clip không có đuôi tham chiếu (cuối cảnh đổi địa điểm hoặc cuối phim), cách nhau dấu phẩy")
    ap.add_argument("--audit", action="store_true", help="sau khi chạy video: thêm kiểm Phiếu đối chiếu")
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    from openpyxl import load_workbook
    import bo_canh_lib as L
    real = a.xlsx
    gate_lean = ("kiem_lean (L01-L10, V11)", *run("kiem_lean.py", "--xlsx", real))
    a.xlsx = full_copy(real)   # ver 26: các cổng cũ kiểm bản đầy đủ của cùng đặc tả
    wb = load_workbook(a.xlsx)
    clips = [c["clip"] for c in L.video_clips(wb)]
    nolast = {x.strip() for x in a.last_clip.split(",") if x.strip()}
    results = []

    def gate(name, rc, out):
        results.append((name, rc, out))

    if clips:
        rc_all, out_all = 0, ""
        for cid in clips:
            extra = ["--last-clip", "none"] if cid in nolast else []
            rc, out = run("kiem_prompt.py", "--xlsx", a.xlsx, "--clip", cid, *extra)
            rc_all |= rc
            out_all += out
        gate("kiem_prompt (E01-E26, K00-K19)", rc_all, out_all)
    gate("kiem_noi_clip (nối clip)", *run("kiem_noi_clip.py", "--xlsx", a.xlsx))
    gate("kiem_nhip (N03, N04)", *run("kiem_nhip.py", "--xlsx", a.xlsx))
    st = ["--xlsx", a.xlsx] + (["--tap", a.tap] if a.tap else []) + (["--complete"] if a.complete else [])
    gate("so_thoai (thoại, chữ trên hình)", *run("so_thoai.py", *st))
    gate("kiem_bo_canh (B01-B07)", *run("kiem_bo_canh.py", "--xlsx", a.xlsx))
    gate("kiem_truy_vet (T01-T07)", *run("kiem_truy_vet.py", *st, *(["--audit"] if a.audit else [])))
    results.append(gate_lean)
    gate("kiem_mat_bang (B09-B11)", *run("kiem_mat_bang.py", "--xlsx", a.xlsx))
    gate("kiem_vi_tri (P01-P06, V01-V10)", *run("kiem_vi_tri.py", "--xlsx", a.xlsx))
    gate("kiem_anh (A01-A03)", *run("kiem_anh.py", "--xlsx", real))
    gate("kiem_nhan_qua (C01-C25)", *run("kiem_nhan_qua.py", "--xlsx", a.xlsx, *(["--audit"] if a.audit else [])))

    bad = 0
    print("TỔNG HỢP CÁC CỔNG KIỂM")
    for name, rc, out in results:
        n = sum(1 for ln in out.splitlines() if "[ERROR]" in ln)
        nl = sum(1 for ln in out.splitlines() if "[NGOẠI LỆ]" in ln)
        status = "ĐẠT" if rc == 0 else f"LỖI ({n} dòng ERROR)" if n else "LỖI (thoát mã khác 0, xem --verbose)"
        print(f"  {name:38s} {status}" + (f", {nl} ngoại lệ" if nl else ""))
        bad |= (rc != 0)
        show = out.splitlines() if a.verbose else [ln for ln in out.splitlines() if "[ERROR]" in ln or "[NGOẠI LỆ]" in ln or (rc != 0 and not n and ln.strip())]
        for ln in show:
            print("      " + ln)
    print("=> TẤT CẢ ĐẠT" if not bad else "=> CÒN LỖI: sửa sổ hoặc đặc tả rồi chạy lại (không sửa prompt cho qua kiểm)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
