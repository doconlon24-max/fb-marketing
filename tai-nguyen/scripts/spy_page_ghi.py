# -*- coding: utf-8 -*-
"""Ghi kết quả SPY bằng PAGE lên tab SPY-PAGE (app QUẢN TRỊ MERAH mục "SPY bằng PAGE").

  python spy_page_ghi.py --ma SPP-20261120101500 --tep kq.json     # kq.json = {"img":[...], "vid":[...]}
  python spy_page_ghi.py --ma SPP-... --loi "Page riêng tư / bắt đăng nhập"

Mỗi mục: {"u": link bài/ảnh/reel gốc, "t": link ảnh xem trước (CDN gốc, sống vài giờ), "d": "dd/mm" (nếu có), "c": chữ ngắn}.
KHÔNG tải gì, KHÔNG lưu Drive (sếp chốt 20/11: chỉ hiện để xem, bấm Tải mới tải).
"""
import argparse, io, json, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sheet_api  # noqa: E402
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

TAB = "SPY-PAGE"
TOI_DA = 30          # mỗi luồng tối đa 30 mục
O_TOI_DA = 45000     # ô Google Sheet tối đa 50.000 ký tự


def gon(ds):
    out, thay = [], set()
    for x in ds or []:
        u = str(x.get("u") or "").strip()
        if not u.startswith("http") or u in thay:
            continue
        thay.add(u)
        out.append({"u": u, "t": str(x.get("t") or "").strip(), "d": str(x.get("d") or "")[:10], "c": str(x.get("c") or "").replace("\n", " ")[:60]})
        if len(out) >= TOI_DA:
            break
    s = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
    while len(s) > O_TOI_DA and out:  # link CDN dài → bớt dần cho vừa ô
        out.pop()
        s = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
    return s, len(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ma", required=True)
    ap.add_argument("--tep")
    ap.add_argument("--loi")
    a = ap.parse_args()
    gio = time.strftime("%d/%m %H:%M")
    if a.loi:
        sheet_api.set_key(TAB, "A", a.ma, {"F": f"Lỗi quét {gio}", "I": a.loi[:300]})
        print(json.dumps({"ok": False, "loi": a.loi}, ensure_ascii=False))
        return
    kq = json.load(io.open(a.tep, encoding="utf-8"))
    g, ni = gon(kq.get("img"))
    h, nv = gon(kq.get("vid"))
    sheet_api.set_key(TAB, "A", a.ma, {"F": f"Đã quét {gio}", "G": g, "H": h, "I": f"{nv} video · {ni} ảnh"})
    print(json.dumps({"ok": True, "video": nv, "anh": ni}, ensure_ascii=False))


if __name__ == "__main__":
    main()
