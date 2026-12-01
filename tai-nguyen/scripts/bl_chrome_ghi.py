# -*- coding: utf-8 -*-
"""Kiểm duyệt bình luận QUA CHROME (lớp 2, sếp chốt 28/11/2026) – phần ghi Sheet tab BINH-LUAN cho app.
Claude (làn bl của canh_spy) thao tác Business Suite, script này chỉ đọc/ghi Sheet + mốc quét. KHÔNG token, KHÔNG Graph API.

  python bl_chrome_ghi.py lenh                       # in JSON các dòng Sếp đã bấm trong app (I bắt đầu 'Sếp: ')
  python bl_chrome_ghi.py xong --id <A> --i "<trạng thái>" --k "<ghi chú>"
  python bl_chrome_ghi.py trang                      # page cần quét lượt này + mốc lần trước
  python bl_chrome_ghi.py moc --page <id>            # đặt mốc = bây giờ cho page đã quét xong
  python bl_chrome_ghi.py ghi --tep kq.json          # thêm các bình luận đã xử lý (bỏ trùng theo ID)
Quy trình: tac-vu/kiem-duyet-bl-chrome.md
"""
import argparse, hashlib, io, json, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sheet_api as S  # noqa: E402
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

TAB = "BINH-LUAN"
MOC = r"C:\MERAH\trang-thai-may\bl_chrome_moc.json"
# 12 page MERAH (bỏ Beauty Jobs Makati/Manila – page tuyển dụng). Makati chạy quảng cáo → quét mỗi lượt.
PAGES = {
    "{{ID_FACEBOOK}}": "Merah Beauty Makati", "{{ID_FACEBOOK}}": "Merah Aesthetics", "{{ID_FACEBOOK}}": "Merah Beauty Cagayan de Oro",
    "{{ID_FACEBOOK}}": "Merah Body Beauty", "{{ID_FACEBOOK}}": "Merah Body Sculpt", "{{ID_FACEBOOK}}": "Merah Ultra Lift",
    "{{ID_FACEBOOK}}": "MERAH Body Contour Clinic", "{{ID_FACEBOOK}}": "Merah Luxury Aesthetic Center", "{{ID_FACEBOOK}}": "MERAH Aesthetic Clinic",
    "{{ID_FACEBOOK}}": "Merah Beauty Luxury Center", "{{ID_FACEBOOK}}": "MERAH Aesthetic Center", "{{ID_FACEBOOK}}": "MERAH Center - After Care",
}
CHINH = "{{ID_FACEBOOK}}"
CACH_PHU = 2 * 3600  # page phụ: 2 tiếng/lần
ST = {"xoa": "Đã xoá (AI)", "an": "Đã ẩn (AI)", "cho_sep": "Chờ Sếp", "khieu_nai": "Khiếu nại"}


def doc_moc():
    try:
        return json.load(io.open(MOC, encoding="utf-8"))
    except Exception:
        return {}


def gio(ts):
    return time.strftime("%d/%m %H:%M", time.localtime(ts)) if ts else "chưa quét lần nào (lấy 24 giờ gần nhất)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lenh", choices=["lenh", "xong", "trang", "moc", "ghi"])
    ap.add_argument("--id"); ap.add_argument("--i"); ap.add_argument("--k", default="")
    ap.add_argument("--page"); ap.add_argument("--tep")
    a = ap.parse_args()
    now = time.time()
    if a.lenh == "trang":
        m = doc_moc()
        ds = [{"page_id": pid, "ten": ten, "moc": gio(m.get(pid))} for pid, ten in PAGES.items()
              if pid == CHINH or now - m.get(pid, 0) >= CACH_PHU]
        print(json.dumps(ds, ensure_ascii=False, indent=1))
    elif a.lenh == "moc":
        m = doc_moc(); m[a.page] = now
        os.makedirs(os.path.dirname(MOC), exist_ok=True)
        json.dump(m, io.open(MOC, "w", encoding="utf-8"), ensure_ascii=False)
        print("ok", PAGES.get(a.page, a.page), gio(now))
    elif a.lenh == "lenh":
        rows = S.get(TAB + "!A1:O20000")
        out = [{"id": r[0], "i": r[8], "page": r[2], "link": r[4], "nguoi": r[5], "noi_dung": r[6][:300], "page_id": r[12] if len(r) > 12 else ""}
               for r in (x + [""] * 15 for x in rows[1:]) if r[8].startswith("Sếp: ")]
        print(json.dumps(out, ensure_ascii=False, indent=1))
    elif a.lenh == "xong":
        rows = S.get(TAB + "!A1:K20000")
        k_cu = next(((r + [""] * 11)[10] for r in rows if r and r[0] == a.id), "")
        S.set_key(TAB, "A", a.id, {"I": a.i, "K": (k_cu + " · " if k_cu else "") + time.strftime("%d/%m %H:%M ") + a.k})
        print("ok")
    elif a.lenh == "ghi":
        kq = json.load(io.open(a.tep, encoding="utf-8"))
        co = {r[0] for r in S.get(TAB + "!A1:A20000") if r}
        moi = []
        for x in kq:
            q = str(x.get("quyet", "")).strip()
            if q not in ST:
                continue
            nd = str(x.get("noi_dung", ""))
            cid = "CH" + hashlib.md5((str(x.get("page_id")) + str(x.get("nguoi")) + nd).encode("utf-8")).hexdigest()[:14]
            if cid in co:
                continue
            co.add(cid)
            loi = str(x.get("ket_qua", "ok")).startswith("loi")
            st = ("Lỗi xoá" if q == "xoa" else "Chờ Sếp") if loi else ST[q]
            moi.append([cid, time.strftime("%Y-%m-%d %H:%M"), x.get("page", ""), x.get("loai", ""), x.get("link", ""), x.get("nguoi", ""), nd[:1000],
                        str(x.get("dich", ""))[:500], st, str(x.get("ly_do", ""))[:300],
                        time.strftime("%d/%m %H:%M ") + ("AI (Chrome) " + {"xoa": "xoá", "an": "ẩn"}.get(q, "ghi nhận") + (" – " + str(x.get("ket_qua")) if loi else "")),
                        str(x.get("trich_bai", ""))[:150], "'" + str(x.get("page_id", "")), "", str(x.get("doan", ""))[:300]])
        if moi:
            S.append(TAB, moi)
        print(json.dumps({"them": len(moi)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
