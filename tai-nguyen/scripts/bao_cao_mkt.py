# -*- coding: utf-8 -*-
"""BÁO CÁO MKT HẰNG NGÀY → sheet "MERAH - REPORT MARKETING" (tab dd/mm) + ảnh gửi Telegram nhóm MR - Team MKT / chủ đề Báo cáo.
Sếp chốt 28/11/2026. Quy trình đầy đủ: tac-vu/bao-cao-mkt-telegram.md

  python bao_cao_mkt.py xep  <bm.csv> [--hien-tai tab.csv] [--don "Jay MKT=3,Sienna MKT=4,Sunny MKT=3,James MKT=1"]   # CSV xuất từ Báo cáo BM (TK→chiến dịch→nhóm→QC, 1 ngày cụ thể)
        → in JSON {"o": {"X4": 123,...}  (ô cần ghi, "" = xoá), "tong": {...}, "la": [...TK lạ...], "td": [...], "ghi_chu": [...]}
  python bao_cao_mkt.py anh  <file.pdf> <ra.png>             # PDF xuất từ sheet → PNG đã cắt viền
  python bao_cao_mkt.py gui  <anh.png> "<chú thích>"         # bot gửi ảnh vào nhóm/chủ đề đã cài (C:\\MERAH\\.bao-mat\\telegram_nhom.json)
  python bao_cao_mkt.py nhan "<nội dung>"                    # bot gửi chữ (chỉ dùng khi lỗi)

Quy tắc: MKT theo TÊN TÀI KHOẢN (HOÀNG/HUYỀN/THÁI/HẢI). TK tiêu tiền mà không có tên MKT → "la" (báo sếp).
Dịch vụ: xét tên chiến dịch → tên nhóm → tên quảng cáo, cấp nào có từ khoá thì theo cấp đó; không có → Maxfill Fullface.
Camp tuyển dụng (TD/tuyển…) bỏ ra (ghi "td"). Chỉ điền Budget + Mess; cột Đơn để MKT tự điền.
"""
import csv, io, json, os, re, sys, unicodedata

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

SEC = r"C:\MERAH\.bao-mat"
MKT_COT = {"HẢI": ("I", "J"), "HUYỀN": ("N", "O"), "THÁI": ("S", "T"), "HOÀNG": ("X", "Y")}
DON_COT = {"HẢI": "K", "HUYỀN": "P", "THÁI": "U", "HOÀNG": "Z"}
THE_PAN = {"Jay MKT": "HOÀNG", "Sienna MKT": "HUYỀN", "Sunny MKT": "THÁI", "James MKT": "HẢI"}  # thẻ hội thoại Pancake
MKT_KHOA = [("HOÀNG", r"\bHOANG\b"), ("HUYỀN", r"\bHUYEN\b"), ("THÁI", r"\bTHAI\b"), ("HẢI", r"\bHAI\b")]
HANG = {  # (phần, dịch vụ) → hàng
    ("MF", "FULLFACE"): 4, ("MF", "CHIN"): 5, ("MF", "CHEEK"): 6, ("MF", "EYES"): 7, ("MF", "LIP"): 8,
    ("MF", "JAWLINE"): 9, ("MF", "TEMPLE"): 10,
    ("UL", "FULLFACE"): 15, ("UL", "CROWFEET"): 16, ("UL", "FOREHEAD"): 17, ("UL", "JAW"): 18,
    ("SC", "FULLBODY"): 23,
}
TD = r"(^|[^a-z])(td|tuyen|tuyển|tuyen dung|tuyen mau)([^a-z]|$)"


def kd(s):
    s = unicodedata.normalize("NFD", str(s or "")).replace("đ", "d").replace("Đ", "D")
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower()


TK_MKT = {"MR 19": "HUYỀN"}  # TK chưa gắn tên MKT – sếp xác nhận 28/11 (MR 19 chạy page Merah Ultra Lift của Huyền)


def mkt(tk):
    if tk.strip() in TK_MKT:
        return TK_MKT[tk.strip()]
    t = kd(tk).upper()
    for ten, rx in MKT_KHOA:
        if re.search(rx, t):
            return ten
    return None


def dich_vu_1(s):
    """Trả (phần, dịch vụ) nếu tên có từ khoá, không thì None."""
    v = " " + str(s or "").lower() + " "   # giữ dấu: phân biệt môi/mới, cằm/cam, má/ma
    s = " " + kd(s) + " "
    if re.search(r"ultra ?lift|ultralift|hifu", s):   # "v2 Ultra" trong tên video KHÔNG phải Ultra Lift
        if re.search(r"crow|duoi mat", s): return ("UL", "CROWFEET")
        if re.search(r"forehead|nhan tran|\btran\b", s): return ("UL", "FOREHEAD")
        if re.search(r"jaw ?slim|gon cam|v ?line", s): return ("UL", "JAW")
        return ("UL", "FULLFACE")
    if re.search(r"stem ?cell|\bbéo\b|giảm mỡ|giảm béo|mỡ bụng|full ?body|\bbody\b|giảm cân|\bslim\b(?! ?jaw)", v + " " + s):
        return ("SC", "FULLBODY")
    if re.search(r"\blips?\b", s) or re.search(r"\bmôi\b", v): return ("MF", "LIP")
    if re.search(r"\bchin\b", s) or re.search(r"\bcằm\b", v): return ("MF", "CHIN")
    if re.search(r"cheek", s) or re.search(r"\bmá\b|gò má", v): return ("MF", "CHEEK")
    if re.search(r"\beyes?\b|\beye ?bag", s) or re.search(r"bọng mắt", v): return ("MF", "EYES")
    if re.search(r"jawline", s) or re.search(r"\bhàm\b", v): return ("MF", "JAWLINE")
    if re.search(r"temple", s) or re.search(r"thái dương", v): return ("MF", "TEMPLE")
    if re.search(r"full ?face|full ?pace|\bff\b|mid-?face|toan mat|maxfill|\bmf\b", s): return ("MF", "FULLFACE")
    return None


def dich_vu(camp, nhom, qc):
    kq = [r for r in (dich_vu_1(camp), dich_vu_1(nhom), dich_vu_1(qc)) if r]
    for r in kq:  # ưu tiên dịch vụ cụ thể (môi, cằm, stemcell…) ở cấp cao nhất có ghi
        if r != ("MF", "FULLFACE"):
            return r, True
    if kq:
        return kq[0], True
    return ("MF", "FULLFACE"), False


def doc_csv(p):
    return list(csv.reader(io.open(p, encoding="utf-8-sig")))


def so(x):
    try:
        return float(str(x).replace(",", "").strip() or 0)
    except ValueError:
        return 0.0


def xep(p, hien_tai=None, don_pan=None):
    rows = doc_csv(p)
    h = rows[0]
    i_tk, i_c, i_n, i_q = (h.index(x) for x in ("Tên tài khoản", "Tên chiến dịch", "Tên nhóm quảng cáo", "Tên quảng cáo"))
    i_chi = next(i for i, x in enumerate(h) if x.startswith("Số tiền đã chi tiêu"))
    i_tin = next((i for i, x in enumerate(h) if "trò chuyện qua tin nhắn" in x and not x.startswith("Chi phí")), None)
    i_mua = next((i for i, x in enumerate(h) if x.startswith("Lượt mua")), None)
    o, la, td, gc, tong_file = {}, {}, {}, [], [0.0, 0]
    mua = {}  # (mkt, hàng) → lượt mua Meta
    for r in rows[1:]:
        if len(r) <= i_chi or not r[i_tk].strip():
            continue  # hàng tổng / trống
        chi, tin = so(r[i_chi]), int(so(r[i_tin])) if i_tin is not None else 0
        if chi <= 0 and tin <= 0:
            continue
        tong_file[0] += chi; tong_file[1] += tin
        tk, camp, nhom, qc = r[i_tk], r[i_c], r[i_n], r[i_q]
        if re.search(TD, kd(camp)) or re.search(TD, kd(nhom)):
            k = f"{tk} | {camp}"; td[k] = td.get(k, 0) + chi
            continue
        if re.search(r"cagayan|cdo", kd(camp + " " + nhom)):  # thị trường khác Makati → không vào bảng Makati
            k = f"CAGAYAN DE ORO | {tk} | {camp}"; td[k] = td.get(k, 0) + chi
            continue
        m = mkt(tk)
        if not m:
            la[tk] = la.get(tk, 0) + chi
            continue
        (phan, dv), co = dich_vu(camp, nhom, qc)
        if not co and f"{m}: '{camp}'" not in " ".join(gc):
            gc.append(f"{m}: '{camp}' không rõ dịch vụ → Maxfill Fullface")
        hang = HANG[(phan, dv)]
        cb, cm = MKT_COT[m]
        o[f"{cb}{hang}"] = o.get(f"{cb}{hang}", 0) + chi
        o[f"{cm}{hang}"] = o.get(f"{cm}{hang}", 0) + tin
        if i_mua is not None and so(r[i_mua]) > 0:
            mua[(m, hang)] = mua.get((m, hang), 0) + int(so(r[i_mua]))
    o = {k: int(round(v)) for k, v in o.items()}
    # ĐƠN (sếp dạy 28/11): tổng đơn = số hội thoại gắn thẻ MKT trên Pancake (ngày D); dịch vụ có Lượt mua Meta
    # (khác Fullface) điền trước theo số lượt mua (không vượt tổng Pancake), còn lại → Maxfill FULLFACE.
    if don_pan is not None:
        for m, c in DON_COT.items():
            con = int(don_pan.get(m, 0))
            for (mm, hang), n in sorted(mua.items(), key=lambda x: -x[1]):
                if mm != m or hang == 4 or con <= 0:
                    continue
                k = min(n, con); o[f"{c}{hang}"] = k; con -= k
            if con > 0:
                o[f"{c}4"] = con
    # ô cần ghi: so với giá trị đang có trong tab (nếu đưa CSV tab hiện tại) – ghi ô khác, xoá ô thừa
    ghi = dict(o)
    if hien_tai:
        cur = doc_csv(hien_tai)  # CSV xuất range I4:Z23 của tab → dựng lại lưới từ A1
        cur = [[]] * 3 + [[""] * 8 + r for r in cur]
        ghi = {}
        for m, (cb, cm) in MKT_COT.items():
            for hang in HANG.values():
                for c in (cb, cm) + ((DON_COT[m],) if don_pan is not None else ()):
                    k = f"{c}{hang}"
                    ci = ord(c) - 65
                    v = cur[hang - 1][ci] if hang - 1 < len(cur) and ci < len(cur[hang - 1]) else ""
                    v = int(round(so(re.sub(r"[^\d,.-]", "", v).replace(".", "").replace(",", ".")))) if v.strip() else None
                    moi = o.get(k)
                    if (moi or None) != (v or None):
                        ghi[k] = moi if moi else ""
    tong = {}
    for m, (cb, cm) in MKT_COT.items():
        tong[m] = [sum(v for k, v in o.items() if re.fullmatch(cb + r"\d+", k)),
                   sum(v for k, v in o.items() if re.fullmatch(cm + r"\d+", k))]
    if don_pan is not None:
        for m, c in DON_COT.items():
            tong[m].append(sum(v for k, v in o.items() if re.fullmatch(c + r"\d+", k)))
    return {"o": ghi, "tong": tong, "mua_meta": {f"{m}:{h}": n for (m, h), n in mua.items()}, "tong_file": [int(tong_file[0]), tong_file[1]],
            "la": {k: int(v) for k, v in la.items()}, "td": {k: int(v) for k, v in td.items()}, "ghi_chu": gc}


def anh(pdf, ra):
    import pymupdf
    from PIL import Image, ImageChops
    d = pymupdf.open(pdf)
    pix = d[0].get_pixmap(dpi=200)
    tmp = ra + ".tmp.png"
    pix.save(tmp)
    im = Image.open(tmp).convert("RGB")
    bb = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).getbbox()
    if bb:
        im = im.crop((max(bb[0] - 10, 0), max(bb[1] - 10, 0), bb[2] + 10, bb[3] + 10))
    im.save(ra)
    os.remove(tmp)
    print(json.dumps({"ok": True, "anh": ra, "co": im.size}))


def tg():
    import requests
    t = open(os.path.join(SEC, "telegram.txt"), encoding="utf-8").read().strip()
    n = json.load(io.open(os.path.join(SEC, "telegram_nhom.json"), encoding="utf-8-sig"))
    return requests, "https://api.telegram.org/bot" + t, n


def gui(png, cap):
    requests, b, n = tg()
    with open(png, "rb") as f:
        data = {"chat_id": n["chat_id"], "message_thread_id": n["thread_id"], "caption": cap}
        if "<b>" in cap:
            data["parse_mode"] = "HTML"
        r = requests.post(b + "/sendPhoto", data=data,
                          files={"photo": f}, timeout=60).json()
    print(json.dumps({"ok": r.get("ok"), "loi": r.get("description")}, ensure_ascii=False))
    sys.exit(0 if r.get("ok") else 1)


def nhan(txt):
    requests, b, n = tg()
    r = requests.post(b + "/sendMessage", data={"chat_id": n["chat_id"], "message_thread_id": n["thread_id"], "text": txt}, timeout=60).json()
    print(json.dumps({"ok": r.get("ok"), "loi": r.get("description")}, ensure_ascii=False))


def bao_app(txt):
    """Báo sếp qua app QUẢN TRỊ MERAH (tab QC-TU-DONG – app đọc) – dùng cho TK lạ tiêu tiền / lỗi chạy báo cáo."""
    import time
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import sheet_api
    ma = "BCMKT-" + time.strftime("%Y%m%d%H%M%S")
    sheet_api.append("QC-TU-DONG", [[time.strftime("%d/%m %H:%M"), "Báo cáo MKT", "BM", "", "MERAH ADS - TKQC", txt[:400], "", "Cần sếp xem", ma]])
    print(json.dumps({"ok": True, "ma": ma}, ensure_ascii=False))


# ================= ĐỒNG BỘ LÊN APP (sheet hệ thống MERAH – tab BC-MKT / BC-MKT-NGAY / PAGE-LIST) =================
TEN_DV = {4: ("MAXFILL", "FULLFACE"), 5: ("MAXFILL", "CHIN"), 6: ("MAXFILL", "CHEEK"), 7: ("MAXFILL", "EYES"), 8: ("MAXFILL", "LIP"),
          9: ("MAXFILL", "JAWLINE"), 10: ("MAXFILL", "TEMPLE"), 15: ("ULTRA LIFT", "FULLFACE"), 16: ("ULTRA LIFT", "CROWFEET"),
          17: ("ULTRA LIFT", "FOREHEAD"), 18: ("ULTRA LIFT", "JAW SLIMMING"), 23: ("STEMCELL", "FULLBODY")}


def _so_o(v):
    v = str(v or "").strip()
    if not v or v.startswith("#"):
        return 0
    v = re.sub(r"[^\d,.-]", "", v).replace(".", "").replace(",", ".")
    try:
        return int(round(float(v or 0)))
    except ValueError:
        return 0


def o_tu_csv(p):
    """CSV range I4:Z23 của tab ngày → {"I4": số, ...} (chỉ ô Budget/Mess/Đơn của 4 MKT)."""
    cur = [[]] * 3 + [[""] * 8 + r for r in doc_csv(p)]
    o = {}
    for m, (cb, cm) in MKT_COT.items():
        for hang in TEN_DV:
            for c in (cb, cm, DON_COT[m]):
                ci = ord(c) - 65
                v = cur[hang - 1][ci] if hang - 1 < len(cur) and ci < len(cur[hang - 1]) else ""
                n = _so_o(v)
                if n:
                    o[f"{c}{hang}"] = n
    return o


def _hang_bc(ngay, tt, o, nguon, gio):
    rows = []
    for m, (cb, cm) in MKT_COT.items():
        for hang, (phan, dv) in TEN_DV.items():
            b, me, d = o.get(f"{cb}{hang}", 0), o.get(f"{cm}{hang}", 0), o.get(f"{DON_COT[m]}{hang}", 0)
            if b or me or d:
                rows.append([ngay, tt, m, phan, dv, b, me, d, nguon, gio])
    return rows


def dong_bo(du_lieu, tt="MAKATI", nguon="Máy lấy", tele=None):
    """du_lieu = {"YYYY-MM-DD": {"I4": số,...}} → thay toàn bộ dòng ngày đó (của thị trường tt) trong BC-MKT + cập nhật BC-MKT-NGAY."""
    import time
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import sheet_api as S
    gio = time.strftime("%d/%m %H:%M")
    cu = S.get("BC-MKT!A2:J") or []
    ngay_set = set(du_lieu)
    giu = [r + [""] * (10 - len(r)) for r in cu if r and r[0] and not (r[0] in ngay_set and (r[1] if len(r) > 1 else "") == tt)]
    moi = []
    for ngay in sorted(du_lieu):
        moi += _hang_bc(ngay, tt, du_lieu[ngay], nguon, gio)
    tat = sorted(giu + moi, key=lambda r: (r[0], r[1], r[2], r[3], r[4]))
    vals = tat + [[""] * 10] * max(0, len(cu) - len(tat))
    if vals:
        S.set_(f"BC-MKT!A2:J{len(vals) + 1}", vals)
    # tổng ngày
    ng = S.get("BC-MKT-NGAY!A2:I") or []
    idx = {(r[0], r[1] if len(r) > 1 else ""): i for i, r in enumerate(ng) if r and r[0]}
    for ngay in sorted(du_lieu):
        rs = _hang_bc(ngay, tt, du_lieu[ngay], nguon, gio)
        b, me, d = sum(r[5] for r in rs), sum(r[6] for r in rs), sum(r[7] for r in rs)
        k = (ngay, tt)
        if k in idx:
            r = ng[idx[k]] + [""] * 9
            r = [ngay, tt, tele[0] if tele else r[2], tele[1] if tele else r[3], nguon, r[5], b, me, d]
            ng[idx[k]] = r
        else:
            ng.append([ngay, tt, tele[0] if tele else "Chưa gửi", tele[1] if tele else "", nguon, "", b, me, d])
    n_cu = len(ng)
    ng = sorted([r + [""] * (9 - len(r)) for r in ng if r and r[0]], key=lambda r: (r[0], r[1]))
    S.set_(f"BC-MKT-NGAY!A2:I{max(n_cu, len(ng)) + 1}", ng + [[""] * 9] * max(0, n_cu - len(ng)))
    print(json.dumps({"ok": True, "ngay": sorted(du_lieu), "dong_bc": len(moi)}, ensure_ascii=False))


def tele_trang_thai(ngay, tt, trang_thai, ghi_chu=""):
    import time
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import sheet_api as S
    ng = S.get("BC-MKT-NGAY!A2:I") or []
    for i, r in enumerate(ng):
        if r and r[0] == ngay and (r[1] if len(r) > 1 else "") == tt:
            r = r + [""] * (9 - len(r))
            S.set_(f"BC-MKT-NGAY!C{i + 2}:F{i + 2}", [[trang_thai, time.strftime("%d/%m %H:%M"), r[4], ghi_chu or r[5]]])
            print(json.dumps({"ok": True}))
            return
    S.append("BC-MKT-NGAY", [[ngay, tt, trang_thai, time.strftime("%d/%m %H:%M"), "", ghi_chu, "", "", ""]])
    print(json.dumps({"ok": True, "moi": True}))


def page_list(p):
    """CSV range B3:F (Tên page, Thị trường, MKT, Trạng thái, Pancake) của sheet MERAH - PAGE LIST → tab PAGE-LIST."""
    import time
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import sheet_api as S
    gio = time.strftime("%d/%m %H:%M")
    rows = [[c.strip() for c in (r + [""] * 5)[:5]] + [gio] for r in doc_csv(p) if r and r[0].strip()]
    for r in rows:
        r[1] = r[1].upper()
    cu = S.get("PAGE-LIST!A2:F") or []
    S.set_(f"PAGE-LIST!A2:F{max(len(cu), len(rows)) + 1}", rows + [[""] * 6] * max(0, len(cu) - len(rows)))
    print(json.dumps({"ok": True, "page": len(rows)}, ensure_ascii=False))



def _vn(n):
    return f"{int(round(n)):,}".replace(",", ".")


def _k(n):
    return (f"{n/1e6:.2f}".rstrip("0").rstrip(".").replace(".", ",") + "tr") if n >= 1e6 else f"{round(n/1000)}k"


def chu_thich(ngay, tt="MAKATI"):
    """Soạn chú thích Telegram (HTML) cho báo cáo ngày từ tab BC-MKT (mẫu sếp duyệt 28/11)."""
    import datetime
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import sheet_api as S
    rows = [r + [""] * 10 for r in (S.get("BC-MKT!A2:J") or []) if r and r[0]]
    def lay(d):
        return [(r[2], r[3], r[4], float(r[5] or 0), float(r[6] or 0), float(r[7] or 0)) for r in rows if r[0] == d and r[1] == tt]
    hom = lay(ngay)
    d0 = (datetime.date.fromisoformat(ngay) - datetime.timedelta(days=1)).isoformat()
    qua = lay(d0)
    if not hom:
        raise SystemExit(f"Chưa có số ngày {ngay} trong BC-MKT")
    B, M, O = (sum(x[i] for x in hom) for i in (3, 4, 5))
    dd = datetime.date.fromisoformat(ngay)
    L = [f"📊 <b>MKT BÁO CÁO {dd.day}.{dd.month} – {tt}</b>", "", "<b>TỔNG NGÀY</b>"]
    so = ""
    if qua:
        B0 = sum(x[3] for x in qua)
        if B0:
            pc = (B - B0) / B0 * 100
            so = f" ({'▲' if pc >= 0 else '▼'}{abs(pc):.1f}% so {int(d0[8:])}/{int(d0[5:7])})".replace(".", ",")
    L += [f"💰 {_vn(B)}đ{so}", f"💬 {_vn(M)} mess · {_vn(B/M) if M else '–'}đ/mess",
          f"🛒 {_vn(O)} đơn · CPO {_vn(B/O)+'đ' if O else '–'} · chốt {(O/M*100 if M else 0):.1f}%".replace(".", ",", 1) if False else
          f"🛒 {_vn(O)} đơn · CPO {(_vn(B/O)+'đ') if O else '–'} · chốt {str(round(O/M*100,1)).replace('.', ',') if M else '0'}%", "", "<b>👤 THEO MKT</b>"]
    mk = {}
    for m, ph, dv, b, me, o in hom:
        a = mk.setdefault(m, [0, 0, 0]); a[0] += b; a[1] += me; a[2] += o
    for m, (b, me, o) in sorted(mk.items(), key=lambda x: -x[1][0]):
        L.append(f"{m}: {_vn(b)}đ · {int(me)} mess ({_k(b/me) if me else '–'}) · {int(o)} đơn · CPO {_k(b/o) if o else '–'} · {str(round(o/me*100,1)).replace('.', ',') if me else '0'}%")
    L += ["", "<b>💉 THEO DỊCH VỤ</b>"]
    dvs = {}
    TEN = {"MAXFILL": "Maxfill", "ULTRA LIFT": "Ultra Lift", "STEMCELL": "Stemcell"}
    DVN = {"FULLFACE": "Fullface", "LIP": "Môi", "CHIN": "Cằm", "CHEEK": "Má", "EYES": "Bọng mắt", "JAWLINE": "Hàm", "TEMPLE": "Thái dương",
           "CROWFEET": "Đuôi mắt", "FOREHEAD": "Trán", "JAW SLIMMING": "Gọn cằm", "FULLBODY": "Giảm béo"}
    for m, ph, dv, b, me, o in hom:
        a = dvs.setdefault(f"{TEN.get(ph, ph)} {DVN.get(dv, dv)}", [0, 0, 0]); a[0] += b; a[1] += me; a[2] += o
    for k, (b, me, o) in sorted(dvs.items(), key=lambda x: -x[1][0]):
        L.append(f"{k}: {_vn(b)}đ · {int(me)} mess · {int(o)} đơn · CPO {_k(b/o) if o else '–'}")
    # điểm nhanh
    nh = []
    co_don = [(m, v) for m, v in mk.items() if v[2] > 0]
    if co_don:
        m, v = min(co_don, key=lambda x: x[1][0] / x[1][2])
        nh.append(f"✅ {m} CPO tốt nhất ({_k(v[0]/v[2])}), chốt {str(round(v[2]/v[1]*100,1)).replace('.', ',') if v[1] else '0'}%")
    for m, v in mk.items():
        if v[2] == 0 and v[0] >= 1_000_000:
            nh.append(f"⚠️ {m} chi {_k(v[0])} chưa có đơn")
        elif v[1] >= 50 and v[2] / v[1] < 0.02:
            nh.append(f"⚠️ {m} mess rẻ ({_k(v[0]/v[1])}) nhưng chốt thấp {str(round(v[2]/v[1]*100,1)).replace('.', ',')}%")
    for k, (b, me, o) in dvs.items():
        if me and b / me > 40000 and b > 300000:
            nh.append(f"⚠️ {k} giá mess cao {_k(b/me)}")
    if nh:
        L += ["", "<b>📌 ĐIỂM NHANH</b>"] + nh[:4]
    L += ["", "🔗 Chi tiết: app QUẢN TRỊ MERAH → Báo cáo tự động"]
    txt = "\n".join(L)
    return txt[:1020]

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "xep":
        ht = a[a.index("--hien-tai") + 1] if "--hien-tai" in a else None
        dp = None
        if "--don" in a:  # vd --don "Jay MKT=3,Sienna MKT=4,Sunny MKT=3,James MKT=1"
            dp = {}
            for part in a[a.index("--don") + 1].split(","):
                t, n = part.rsplit("=", 1)
                dp[THE_PAN.get(t.strip(), t.strip())] = int(n or 0)
        print(json.dumps(xep(a[1], ht, dp), ensure_ascii=False, indent=1))
    elif a[0] == "anh":
        anh(a[1], a[2])
    elif a[0] == "gui":
        cap = io.open(a[2][1:], encoding="utf-8").read() if a[2].startswith("@") else a[2]  # @tệp = chú thích đọc từ tệp
        gui(a[1], cap)
    elif a[0] == "nhan":
        nhan(a[1])
    elif a[0] == "bao-app":
        bao_app(a[1])
    elif a[0] == "dong-bo":      # dong-bo <YYYY-MM-DD> <csv I4:Z23 của tab ngày> [--tt MAKATI] [--nguon "Máy lấy"]
        tt = a[a.index("--tt") + 1] if "--tt" in a else "MAKATI"
        ng = a[a.index("--nguon") + 1] if "--nguon" in a else "Máy lấy"
        dong_bo({a[1]: o_tu_csv(a[2])}, tt, ng)
    elif a[0] == "dong-bo-json":  # dong-bo-json <file {"YYYY-MM-DD": {"I4":..}}> [--tt] [--nguon]
        tt = a[a.index("--tt") + 1] if "--tt" in a else "MAKATI"
        ng = a[a.index("--nguon") + 1] if "--nguon" in a else "MKT tự điền"
        dong_bo(json.load(io.open(a[1], encoding="utf-8")), tt, ng)
    elif a[0] == "tele":         # tele <YYYY-MM-DD> "Đã gửi"|"Lỗi" [--tt MAKATI] [--ghi-chu "..."]
        tt = a[a.index("--tt") + 1] if "--tt" in a else "MAKATI"
        gc = a[a.index("--ghi-chu") + 1] if "--ghi-chu" in a else ""
        tele_trang_thai(a[1], tt, a[2], gc)
    elif a[0] == "chu-thich":    # chu-thich <YYYY-MM-DD> <ra.txt> [--tt MAKATI]
        tt = a[a.index("--tt") + 1] if "--tt" in a else "MAKATI"
        io.open(a[2], "w", encoding="utf-8").write(chu_thich(a[1], tt)); print(json.dumps({"ok": True, "tep": a[2]}))
    elif a[0] == "page-list":    # page-list <csv B3:F của sheet PAGE LIST>
        page_list(a[1])
