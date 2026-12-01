# -*- coding: utf-8 -*-
"""BOT TELEGRAM CANH TKQC CẦN THANH TOÁN (sếp chốt 29/11/2026) – bot @merah_canh_tkqc_bot.

List tài khoản = Sheet "LIST TÀI KHOẢN CHẠY" ({{ID_DRIVE}}, tab Trang tính1):
  A Tình trạng | B ID TKQC | C Thẻ đang add (đuôi thẻ) | D Tình trạng thẻ | E Tên tài khoản | F MKT dùng | G Note
TÊN TK + MKT + ĐUÔI THẺ luôn lấy theo SHEET (MKT quên đổi tên trên Ads thì vẫn theo Sheet).

Lịch Claude "merah-canh-tat-qc-30p" (30 phút/lần) làm:
  1. đọc Sheet (get_values) → lưu ds.json  (mảng các dòng, giữ nguyên như API trả)
  2. ads_get_ad_accounts (2 trang) → lưu tt.json  [{"id": "...", "st": "UNSETTLED"}, ...]
  3. python canh_tkqc.py kiem --ds ds.json --tt tt.json
     → in {"can_tien": [ids]} nếu có TK MỚI nợ mà chưa có số tiền
  4. có can_tien → mở Chrome trang thanh toán đúng TK, đọc "số tiền cần trả" → tien.json {"id": "1.250.000 đ"}
     → chạy lại: python canh_tkqc.py kiem --ds ds.json --tt tt.json --tien tien.json
Báo: TK mới nợ (tag cả nhóm) · nhắc lại mỗi 3 tiếng nếu chưa trả · ✅ khi hết nợ.

BILL NẠP TIỀN (sếp chốt 30/11): người nạp gửi ảnh bill vào chủ đề (reply tin báo nợ) →
  5. python canh_tkqc.py bill-cho --ds ds.json  → in [{msg, anh, tk, no}] → Claude xem ảnh, đọc số tiền
  6. GOM TỔNG: Claude đọc mọi bill, mở lại trang thanh toán từng TK đang nợ đọc DƯ NỢ HIỆN TẠI, ghi bill_doc.json rồi:
     python canh_tkqc.py bill-tong --ds ds.json --doc bill_doc.json
     → nhóm 1 tin: "ĐÃ NHẬN n BILL – tổng … / Dư nợ update từng TK / Tổng dư nợ / đủ – có thể không đủ vì chưa có VAT 1,1% – không đủ"
     → nhắn RIÊNG sếp (đủ: mỗi TK 1 dòng "THANH TOÁN TKQC | id | tên | dư nợ")
     (bill-ket-qua = cách cũ từng bill, giữ để dự phòng)
  7. Sếp tự dán dòng đó vào Claude → Claude thanh toán trên Chrome máy trực (tac-vu/thanh-toan-tkqc.md) →
     python canh_tkqc.py da-thanh-toan --ds ds.json --tk <id> --tien "<số đã trả>"  → nhóm: ĐÃ THANH TOÁN … (chưa bao gồm VAT)
  Máy KHÔNG BAO GIỜ tự thanh toán theo bill/bot – chỉ khi sếp gửi yêu cầu trong Claude.

Cài đặt:
  python canh_tkqc.py nhom              # thu tin nhắn mới, in các nhóm bot đã thấy
  python canh_tkqc.py chon-nhom <id> [--topic <thread_id>]   # chọn nhóm (+ chủ đề) nhận báo
  python canh_tkqc.py thu               # gửi tin thử (có tag) vào nhóm
Token: C:\\MERAH\\.bao-mat\\telegram_tkqc.txt (sếp dán: luu_khoa.ps1 -Ten telegram_tkqc). Không in token.
Bot đã tắt privacy (BotFather /setprivacy Disable) để thấy tin trong nhóm → biết thành viên để tag.
"""
import argparse, html, io, json, os, re, sys, tempfile, time

import requests

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

SEC = r"C:\MERAH\.bao-mat"
TOKEN = os.path.join(SEC, "telegram_tkqc.txt")
NHOM = os.path.join(SEC, "telegram_tkqc_nhom.json")
TMP = os.path.join(tempfile.gettempdir(), "merah-canh-tkqc")
STATE = os.path.join(TMP, "trang_thai.json")
LOG = os.path.join(TMP, "nhat_ky.txt")
NO = {"UNSETTLED": "CẦN THANH TOÁN", "IN_GRACE_PERIOD": "SẮP PHẢI THANH TOÁN"}
NHAC_LAI = 3 * 3600
BILL = os.path.join(TMP, "bill_cho.json")        # ảnh bill nạp tiền chờ đọc
VAT = 0.011                                        # phí VAT FB cộng thêm khi thanh toán (sếp chốt 30/11)
VAT_TXT = f"{VAT*100:.1f}%".replace(".", ",")
SEP_MAC_DINH = "7743646499"                       # Jay Meta – sếp (nhận tin riêng yêu cầu thanh toán)


def log(s):
    os.makedirs(TMP, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + s + "\n")


def doc_json(p, mac_dinh):
    try:
        return json.load(io.open(p, encoding="utf-8"))
    except Exception:
        return mac_dinh


def ghi_json(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tam = p + ".tmp"
    with io.open(tam, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(tam, p)


def api(phuong_thuc, **tham_so):
    tk = io.open(TOKEN, encoding="utf-8").read().strip()
    r = requests.post(f"https://api.telegram.org/bot{tk}/{phuong_thuc}", json=tham_so, timeout=40)
    d = r.json()
    if not d.get("ok"):
        raise RuntimeError(f"Telegram {phuong_thuc}: {d.get('description')}")
    return d["result"]


def thu_tin():
    """Đọc getUpdates: ghi nhớ nhóm + thành viên (người nhắn/được thêm vào), bỏ thành viên đã rời."""
    cfg = doc_json(NHOM, {})
    off = cfg.get("offset", 0)
    ups = api("getUpdates", offset=off, timeout=0, allowed_updates=["message", "my_chat_member", "chat_member"])
    nhom_thay = cfg.setdefault("nhom_thay", {})
    tv_all = cfg.setdefault("thanh_vien", {})
    for u in ups:
        off = u["update_id"] + 1
        m = u.get("message") or {}
        c = m.get("chat") or (u.get("my_chat_member") or {}).get("chat") or {}
        if c.get("type") == "private" and str((m.get("from") or {}).get("id")) == str(cfg.get("sep_id", SEP_MAC_DINH)):
            cfg["sep_da_start"] = True
            continue
        if not c or c.get("type") not in ("group", "supergroup"):
            continue
        cid = str(c["id"])
        doc = m.get("document") or {}
        anh = (m.get("photo") or [None])[-1] or (doc if str(doc.get("mime_type", "")).startswith("image/") else None)
        dang_no = any(isinstance(v, dict) and v.get("st") in NO for v in doc_json(STATE, {}).values())
        if anh and dang_no and cid == str(cfg.get("chat_id")) and not (m.get("from") or {}).get("is_bot"):
            # chỉ thu ảnh khi có TK đang nợ; ảnh không phải bill thì Claude bỏ qua im lặng (khong-phai-bill)
            bl = doc_json(BILL, [])
            f = m.get("from") or {}
            rt = (m.get("reply_to_message") or {}).get("message_id")
            if rt and rt == m.get("message_thread_id"):  # nhóm chủ đề: mọi tin đều "trả lời" tin gốc chủ đề → không phải reply thật
                rt = None
            bl.append({"msg": m["message_id"], "file_id": anh["file_id"], "luc": m.get("date"),
                       "tra_loi": rt, "album": m.get("media_group_id"),
                       "nguoi": " ".join(filter(None, [f.get("first_name"), f.get("last_name")])) or f.get("username", ""),
                       "nguoi_id": f.get("id"), "xong": False})
            ghi_json(BILL, bl)
        nhom_thay[cid] = c.get("title", "")
        tv = tv_all.setdefault(cid, {})
        ds = [m.get("from")] + list(m.get("new_chat_members") or [])
        for x in ds:
            if x and not x.get("is_bot"):
                tv[str(x["id"])] = {"ten": " ".join(filter(None, [x.get("first_name"), x.get("last_name")])), "user": x.get("username", "")}
        if m.get("is_topic_message") and m.get("message_thread_id"):  # nhóm có chủ đề (topic)
            rt = (m.get("reply_to_message") or {}).get("forum_topic_created") or m.get("forum_topic_created") or {}
            cd = cfg.setdefault("chu_de", {}).setdefault(cid, {})
            cd[str(m["message_thread_id"])] = rt.get("name") or cd.get(str(m["message_thread_id"]), "") or (m.get("text") or "")[:40]
        txt = (m.get("text") or m.get("caption") or "")
        if cid == str(cfg.get("chat_id")) and "@merah_canh_tkqc_bot" in txt.lower() and not (m.get("from") or {}).get("is_bot"):
            cfg["tag_cho"] = {"msg": m["message_id"], "luc": m.get("date")}  # có người tag bot → canh ngay (lệnh canh-tag)
        roi = m.get("left_chat_member")
        if roi:
            tv.pop(str(roi["id"]), None)
    cfg["offset"] = off
    ghi_json(NHOM, cfg)
    return cfg


def tag_ca_nhom(cfg):
    cid = str(cfg.get("chat_id", ""))
    tv = dict(cfg.get("thanh_vien", {}).get(cid, {}))
    try:  # quản trị viên luôn được tag, kể cả chưa nhắn gì
        for a in api("getChatAdministrators", chat_id=int(cid)):
            x = a["user"]
            if not x.get("is_bot"):
                tv.setdefault(str(x["id"]), {"ten": x.get("first_name", ""), "user": x.get("username", "")})
    except Exception as e:
        log(f"getChatAdministrators lỗi: {e}")
    return " ".join(f'<a href="tg://user?id={i}">{html.escape(v.get("ten") or v.get("user") or "bạn")}</a>' for i, v in tv.items())


def gui(cfg, noi_dung, tag=True, tra_loi=None, chat=None):
    if not cfg.get("chat_id"):
        raise RuntimeError("chưa chọn nhóm (python canh_tkqc.py chon-nhom <id>)")
    if tag:
        t = tag_ca_nhom(cfg)
        if t:
            noi_dung += "\n\n" + t
    ts = dict(chat_id=int(chat or cfg["chat_id"]), text=noi_dung, parse_mode="HTML", disable_web_page_preview=True)
    if cfg.get("thread_id") and not chat:
        ts["message_thread_id"] = int(cfg["thread_id"])
    if tra_loi:
        ts["reply_parameters"] = {"message_id": int(tra_loi), "allow_sending_without_reply": True}
    r = api("sendMessage", **ts)
    log(f"gửi tin id={r.get('message_id')} chat={ts['chat_id']}: {re.sub(r'<[^>]+>', '', noi_dung)[:60]!r}")  # để xoá đúng tin khi cần
    return r


def doc_ds(p):
    """Sheet → {id: {ten, mkt, the}} (bỏ dòng tiêu đề, dòng không có ID)."""
    d = doc_json(p, {})
    rows = d.get("values", d) if isinstance(d, dict) else d
    kq = {}
    for r in rows or []:
        r = list(r) + [""] * 7
        i = re.sub(r"\D", "", str(r[1]))
        if len(i) < 8:
            continue
        the = " · ".join(x.strip() for x in str(r[2]).splitlines() if x.strip()) or "chưa add thẻ"
        kq[i] = {"ten": str(r[4]).strip() or i, "mkt": str(r[5]).strip() or "chưa ghi", "the": the}
    return kq


def e(s):
    return html.escape(str(s))


def tin_tong(cfg, dot, nhan="", tag=True):
    """dot = [(tên TK, id, loại nợ, số tiền)] → 1 tin cộng tổng tiền của đợt."""
    tong, dong, chua = 0, [], []
    for ten, i, loai, so_tien in dot:
        n = so(so_tien)
        if n is None:
            chua.append(ten)
        else:
            tong += n
        dong.append(f"• {e(ten)}: <b>{e(so_tien) if n is not None else 'chưa rõ'}</b>" + (" <i>(sắp)</i>" if loai.startswith("SẮP") else ""))
    noi = (f"🧾 <b>TỔNG ĐỢT {time.strftime('%H:%M')}</b>{nhan} – {len(dot)} TK\n" + "\n".join(dong) +
           f"\n<b>TỔNG: {dinh_dang(tong, str(dot[0][3]))}</b> (chưa VAT)")
    if chua:
        noi += f"\n<i>chưa cộng {len(chua)} TK chưa đọc được số tiền</i>"
    return gui(cfg, noi, tag=tag)


def kiem(a):
    cfg = thu_tin()
    ds = doc_ds(a.ds)
    tt = {re.sub(r"\D", "", str(x.get("id"))): str(x.get("st", "")).upper() for x in doc_json(a.tt, [])}
    tien = {re.sub(r"\D", "", k): v for k, v in doc_json(a.tien, {}).items()} if a.tien else {}
    st = doc_json(STATE, {})
    now = time.time()
    can_tien, da_gui, dot = [], 0, []
    for i, tk in ds.items():
        s = tt.get(i)
        cu = st.get(i, {})
        if s in NO:
            moi = cu.get("st") not in NO
            if moi and i not in tien and not a.khong_cho_tien:
                can_tien.append(i)
                continue
            if moi or now - cu.get("luc", 0) >= NHAC_LAI:
                so_tien = tien.get(i) or cu.get("tien") or "chưa đọc được (mở trang thanh toán TK để xem)"
                dau = "⚠️" if moi else "🔁 NHẮC LẠI –"
                noi = (f"{dau} <b>{NO[s]}</b>\nTK: <b>{e(tk['ten'])}</b> ({i})\nMKT: <b>{e(tk['mkt'])}</b>\n"
                       f"Đuôi thẻ: <b>{e(tk['the'])}</b>\nSố tiền: <b>{e(so_tien)}</b>")
                if cu.get("yeu_cau") and not moi:
                    noi += "\n<i>(đã có bill đủ – chờ sếp thanh toán)</i>"
                r = gui(cfg, noi, tag=False)  # sếp chốt 30/11: chỉ tag ở tin tổng
                da_gui += 1
                dot.append((tk['ten'], i, NO[s], so_tien))
                msgs = ([] if moi else cu.get("msgs", [])) + [r.get("message_id")]
                st[i] = {**({} if moi else cu), "st": s, "luc": now, "tien": tien.get(i) or cu.get("tien", ""),
                         "tu": cu.get("tu", now) if not moi else now, "msgs": msgs}
                log(f"báo {s} {i} {tk['ten']} tiền={so_tien}")
        elif s and cu.get("st") in NO:
            if not cu.get("da_tt"):  # đã báo "ĐÃ THANH TOÁN" thì thôi báo lại
                gui(cfg, f"✅ <b>ĐÃ HẾT NỢ</b> – TK {e(tk['ten'])} ({i}) · MKT {e(tk['mkt'])} · trạng thái {e(s)}", tag=False)
                da_gui += 1
            st.pop(i, None)
            log(f"hết nợ {i} → {s}")
        elif s is None and i not in st.get("_khong_thay", []):
            st.setdefault("_khong_thay", []).append(i)  # TK chưa cấp quyền cho FB sếp: ghi 1 lần, không báo nhóm
            log(f"không đọc được TK {i} {tk['ten']} (chưa có quyền)")
    if dot:  # sếp chốt 30/11: đợt nào cũng có tin tổng (kể cả 1 TK), tag cả nhóm ở tin tổng
        tin_tong(cfg, dot)
        da_gui += 1
    ghi_json(STATE, st)
    print(json.dumps({"can_tien": can_tien, "da_gui": da_gui, "so_tk": len(ds),
                      "khong_doc_duoc": [i for i in ds if i not in tt]}, ensure_ascii=False))


def tai_anh(file_id, dich):
    tk = io.open(TOKEN, encoding="utf-8").read().strip()
    fp = api("getFile", file_id=file_id)["file_path"]
    r = requests.get(f"https://api.telegram.org/file/bot{tk}/{fp}", timeout=60)
    r.raise_for_status()
    os.makedirs(os.path.dirname(dich), exist_ok=True)
    io.open(dich, "wb").write(r.content)


def bill_cho(a):
    """In các ảnh bill chưa xử lý (đã tải về máy) + TK nợ ứng với bill, để Claude xem ảnh đọc số tiền."""
    thu_tin()
    st = doc_json(STATE, {})
    ds = doc_ds(a.ds) if a.ds else {}
    dang_no = [i for i, v in st.items() if isinstance(v, dict) and v.get("st") in NO]
    kq, da_album = [], set()
    for b in doc_json(BILL, []):
        if b.get("xong"):
            continue
        if b.get("album"):  # album nhiều ảnh → chỉ 1 mục, kèm các ảnh còn lại
            if b["album"] in da_album:
                continue
            da_album.add(b["album"])
        tk = next((i for i in dang_no if b.get("tra_loi") and b["tra_loi"] in (st[i].get("msgs") or [])), None)
        if not tk and len(dang_no) == 1:
            tk = dang_no[0]
        anh = os.path.join(TMP, "bill", f"{b['msg']}.jpg")
        if not os.path.exists(anh):
            tai_anh(b["file_id"], anh)
        cung = []
        for x in doc_json(BILL, []):
            if b.get("album") and x.get("album") == b["album"] and x["msg"] != b["msg"] and not x.get("xong"):
                p2 = os.path.join(TMP, "bill", f"{x['msg']}.jpg")
                if not os.path.exists(p2):
                    tai_anh(x["file_id"], p2)
                cung.append(p2)
        kq.append({"msg": b["msg"], "anh": anh, "anh_cung_album": cung, "nguoi": b.get("nguoi"), "tk": tk,
                   "ten": (ds.get(tk) or {}).get("ten", ""), "no": (st.get(tk) or {}).get("tien", ""), "dang_no": dang_no})
    print(json.dumps(kq, ensure_ascii=False))


def danh_dau_bill(msg):
    bl = doc_json(BILL, [])
    album = next((b.get("album") for b in bl if str(b["msg"]) == str(msg)), None)
    for b in bl:
        if str(b["msg"]) == str(msg) or (album and b.get("album") == album):
            b["xong"] = True
    ghi_json(BILL, bl)
    return next((b for b in bl if str(b["msg"]) == str(msg)), {})


def so(t):
    """'4.967.212 ₫' / '5,000,000 VND' / '$1,234.56' → float (None nếu không có số)."""
    t = re.sub(r"[^\d.,]", "", str(t or ""))
    if not re.search(r"\d", t):
        return None
    m = re.search(r"[.,](\d{1,2})$", t)  # phần lẻ 1-2 chữ số (USD/PHP)
    le = ""
    if m and len(re.sub(r"\D", "", t)) > len(m.group(1)) and t.count(m.group(0)[0]) == 1:
        le, t = m.group(1), t[: m.start()]
    return float(re.sub(r"\D", "", t) + ("." + le if le else ""))


def dinh_dang(n, mau=""):
    don_vi = "₫" if ("₫" in mau or "VND" in mau.upper() or not re.search(r"[$₱]|USD|PHP", mau)) else re.search(r"[$₱]|USD|PHP", mau).group(0)
    return (f"{n:,.0f}".replace(",", ".") + " ₫") if don_vi == "₫" else f"{n:,.2f} {don_vi}"


def bill_ket_qua(a):
    """Bill mới → (Claude đã đọc lại DƯ NỢ HIỆN TẠI trên trang thanh toán, truyền --no-moi) → so bill với dư nợ + VAT 1,1%
    → báo nhóm "ĐÃ NHẬN BILL" (số tiền bill, dư nợ update, đủ/không) → nhắn riêng sếp (đủ: kèm dòng dán vào Claude).
    Nhắn riêng lỗi (sếp chưa /start bot) → vẫn coi bill đã xử lý, ghi log."""
    cfg = thu_tin()
    st = doc_json(STATE, {})
    ds = doc_ds(a.ds) if a.ds else {}
    b = next((x for x in doc_json(BILL, []) if str(x["msg"]) == str(a.msg)), {})
    nguoi = e(b.get("nguoi") or "?")
    sep = cfg.get("sep_id", SEP_MAC_DINH)

    def rieng(noi):
        try:
            gui(cfg, noi, tag=False, chat=sep)
        except Exception as ex:
            log(f"nhắn riêng sếp lỗi: {ex}")
            gui(cfg, "⚠️ Chưa nhắn riêng được cho sếp – sếp mở @merah_canh_tkqc_bot bấm /start giúp.", tag=False)

    if a.ket_qua == "khong-phai-bill":  # ảnh trao đổi, ảnh spa… → bỏ qua, không nhắn gì
        danh_dau_bill(a.msg)
        return print("không phải bill – bỏ qua")
    if a.ket_qua == "khong-doc":
        gui(cfg, f"⚠️ Đã nhận bill nhưng KHÔNG ĐỌC ĐƯỢC số tiền – {nguoi} gửi lại ảnh rõ hơn giúp nhé.", tag=False, tra_loi=a.msg)
        danh_dau_bill(a.msg)
        return print("đã báo không đọc được")
    if a.ket_qua == "khong-ro-tk" or not a.tk:
        gui(cfg, f"⚠️ Đã nhận bill {e(a.tien or '')} – chưa rõ nạp cho TK nào. {nguoi} trả lời (reply) ảnh bill vào đúng tin báo nợ giúp nhé.",
            tag=False, tra_loi=a.msg)
        danh_dau_bill(a.msg)
        return print("đã báo chưa rõ TK")

    tk = ds.get(a.tk, {"ten": a.tk, "mkt": ""})
    cu = (st.get(a.tk) or {}).get("tien", "")
    no_txt = a.no_moi or cu or ""
    bill_n, no_n = so(a.tien), so(no_txt)
    ghi_chu = "" if a.no_moi else " <i>(chưa đọc lại được dư nợ mới – dùng số lúc báo)</i>"
    if bill_n is None or no_n is None:
        gui(cfg, f"📥 <b>ĐÃ NHẬN BILL</b> {e(a.tien)} – TK {e(tk['ten'])} ({a.tk})\nChưa so được với dư nợ – đã báo sếp kiểm tra.", tag=False, tra_loi=a.msg)
        rieng(f"⚠️ Bill {e(a.tien)} TK {e(tk['ten'])} ({a.tk}) – không so được với dư nợ ({e(no_txt or 'chưa rõ')}), sếp xem giúp.")
        danh_dau_bill(a.msg)
        return print("đã báo không so được")
    can = no_n * (1 + VAT)
    if bill_n >= can:
        kl = f"✅ <b>ĐỦ THANH TOÁN</b> (dư nợ + VAT {VAT_TXT})"
        du = True
    elif bill_n >= no_n:
        kl = (f"⚠️ <b>CÓ THỂ KHÔNG ĐỦ THANH TOÁN</b> vì chưa có phí VAT {VAT_TXT}")
        du = True
    else:
        kl = "❌ <b>KHÔNG ĐỦ THANH TOÁN</b>"
        du = False
    tang = f" (lúc báo {e(cu)})" if cu and a.no_moi and so(cu) != no_n else ""
    gui(cfg, f"📥 <b>ĐÃ NHẬN BILL</b>: <b>{e(a.tien)}</b> ({nguoi})\nTK: <b>{e(tk['ten'])}</b> ({a.tk})\n"
             f"Dư nợ update: <b>{e(no_txt)}</b>{tang}{ghi_chu}\n{kl}", tag=False, tra_loi=a.msg)
    if a.no_moi and a.tk in st:
        st[a.tk]["tien"] = a.no_moi
    if du:
        dong = f"THANH TOÁN TKQC | {a.tk} | {tk['ten']} | {no_txt}"
        rieng(f"💳 <b>YÊU CẦU THANH TOÁN</b>\nTK: <b>{e(tk['ten'])}</b> ({a.tk})\nMKT: {e(tk.get('mkt', ''))}\n"
              f"Dư nợ update: <b>{e(no_txt)}</b>\nBill nạp: {e(a.tien)} ({nguoi})\n{kl}\n\n"
              f"Copy dòng dưới gửi vào Claude:\n<code>{e(dong)}</code>")
        if a.tk in st:
            st[a.tk]["yeu_cau"] = time.time()
    else:
        rieng(f"❌ <b>BILL KHÔNG ĐỦ</b>\nTK: <b>{e(tk['ten'])}</b> ({a.tk}) · MKT {e(tk.get('mkt', ''))}\n"
              f"Dư nợ update: <b>{e(no_txt)}</b>\nBill nạp: {e(a.tien)} ({nguoi})\n{kl}")
    ghi_json(STATE, st)
    danh_dau_bill(a.msg)
    print("đã báo nhóm + nhắn riêng sếp:", "đủ" if du else "không đủ")


def bill_tong(a):
    """Sếp chốt 30/11: gom MỌI bill mới trong lượt → cộng tổng bill, so với TỔNG dư nợ update của các TK đang nợ (+VAT 1,1%)
    → 1 tin nhóm "ĐÃ NHẬN BILL" (tổng bill, dư nợ update từng TK, tổng dư nợ, đủ/không) → nhắn riêng sếp các dòng THANH TOÁN TKQC.
    --doc file JSON: {"bill": [{"msg", "tien"}], "khong_phai": [msg], "khong_doc": [msg], "no": {"<id TK>": "<dư nợ hiện tại>"}}"""
    cfg = thu_tin()
    st = doc_json(STATE, {})
    ds = doc_ds(a.ds) if a.ds else {}
    d = doc_json(a.doc, {})
    bl = {str(x["msg"]): x for x in doc_json(BILL, [])}
    sep = cfg.get("sep_id", SEP_MAC_DINH)
    for m in d.get("khong_phai", []):  # ảnh trao đổi/ảnh spa… → im lặng
        danh_dau_bill(m)
    for m in d.get("khong_doc", []):
        gui(cfg, f"⚠️ Đã nhận bill nhưng KHÔNG ĐỌC ĐƯỢC số tiền – {e((bl.get(str(m)) or {}).get('nguoi') or 'bạn')} gửi lại ảnh rõ hơn giúp nhé.",
            tag=False, tra_loi=m)
        danh_dau_bill(m)
    bills = [x for x in d.get("bill", []) if so(x.get("tien")) is not None]
    if not bills:
        return print("không có bill đọc được")

    def rieng(noi):
        try:
            gui(cfg, noi, tag=False, chat=sep)
        except Exception as ex:
            log(f"nhắn riêng sếp lỗi: {ex}")
            gui(cfg, "⚠️ Chưa nhắn riêng được cho sếp – sếp mở @merah_canh_tkqc_bot bấm /start giúp.", tag=False)

    mau = str(bills[0]["tien"])
    tong_bill = sum(so(x["tien"]) for x in bills)
    no_moi = {re.sub(r"\D", "", k): v for k, v in (d.get("no") or {}).items()}
    dang_no = [i for i, v in st.items() if isinstance(v, dict) and v.get("st") in NO and not v.get("da_tt")]
    dong_bill = [f"• {e((bl.get(str(x['msg'])) or {}).get('nguoi') or '?')}: {e(x['tien'])}" for x in bills]
    dong_no, lenh, tong_no, thieu_so = [], [], 0, []
    for i in dang_no:
        cu = st[i].get("tien", "")
        txt = no_moi.get(i) or cu
        n = so(txt)
        ten = (ds.get(i) or {}).get("ten", i)
        if n is None:
            thieu_so.append(ten)
            dong_no.append(f"• {e(ten)}: chưa đọc được")
            continue
        tong_no += n
        tang = f" <i>(lúc báo {e(cu)})</i>" if no_moi.get(i) and cu and so(cu) != n else ""
        dong_no.append(f"• {e(ten)}: <b>{e(txt)}</b>{tang}")
        lenh.append(f"THANH TOÁN TKQC | {i} | {ten} | {txt}")
        if no_moi.get(i):
            st[i]["tien"] = no_moi[i]
    can = tong_no * (1 + VAT)
    if not lenh:
        kl, du = "⚠️ Chưa có TK nào đang nợ để so – đã báo sếp xem.", None
    elif tong_bill >= can:
        kl, du = f"✅ <b>ĐỦ THANH TOÁN</b> (tổng dư nợ + VAT {VAT_TXT})", True
    elif tong_bill >= tong_no:
        kl, du = f"⚠️ <b>CÓ THỂ KHÔNG ĐỦ THANH TOÁN</b> vì chưa có phí VAT {VAT_TXT}", True
    else:
        kl, du = "❌ <b>KHÔNG ĐỦ THANH TOÁN</b>", False
    if thieu_so:
        kl += f"\n<i>chưa cộng {len(thieu_so)} TK chưa đọc được dư nợ</i>"
    noi = (f"📥 <b>ĐÃ NHẬN {len(bills)} BILL</b> – tổng: <b>{dinh_dang(tong_bill, mau)}</b>\n" + "\n".join(dong_bill) +
           "\n\n<b>Dư nợ update:</b>\n" + "\n".join(dong_no or ["(không có TK nào đang nợ)"]) +
           (f"\n<b>Tổng dư nợ: {dinh_dang(tong_no, mau)}</b>" if lenh else "") + f"\n{kl}")
    gui(cfg, noi, tag=False, tra_loi=bills[-1]["msg"])
    if du:
        rieng(f"💳 <b>YÊU CẦU THANH TOÁN</b> ({len(lenh)} TK)\n" + "\n".join(dong_no) +
              f"\nTổng dư nợ: <b>{dinh_dang(tong_no, mau)}</b>\nTổng bill: <b>{dinh_dang(tong_bill, mau)}</b>\n{kl}\n\n"
              "Copy các dòng dưới gửi vào Claude:\n<code>" + e("\n".join(lenh)) + "</code>")
        for x in lenh:
            st[x.split(" | ")[1]]["yeu_cau"] = time.time()
    else:
        rieng(("❌ <b>BILL KHÔNG ĐỦ</b>\n" if du is False else "⚠️ <b>BILL CHƯA SO ĐƯỢC</b>\n") + "\n".join(dong_no) +
              (f"\nTổng dư nợ: <b>{dinh_dang(tong_no, mau)}</b>" if lenh else "") + f"\nTổng bill: <b>{dinh_dang(tong_bill, mau)}</b>\n{kl}")
    ghi_json(STATE, st)
    for x in bills:
        danh_dau_bill(x["msg"])
    log(f"bill-tong: {len(bills)} bill = {tong_bill:.0f}, nợ {tong_no:.0f} → {du}")
    print("đã báo nhóm + nhắn riêng sếp:", {True: "đủ", False: "không đủ", None: "chưa so được"}[du])


def da_thanh_toan(a):
    """Sau khi Claude thanh toán xong (theo yêu cầu sếp gửi trong Claude) → báo nhóm."""
    cfg = thu_tin()
    st = doc_json(STATE, {})
    ds = doc_ds(a.ds) if a.ds else {}
    tk = ds.get(a.tk, {"ten": a.tk, "mkt": ""})
    gui(cfg, f"✅ <b>ĐÃ THANH TOÁN</b> tài khoản <b>{e(tk['ten'])}</b> ({a.tk})" + (f" · MKT {e(tk['mkt'])}" if tk.get("mkt") else "")
        + f"\nSố tiền: <b>{e(a.tien)}</b> (chưa bao gồm VAT)", tag=False)
    st.setdefault(a.tk, {})["da_tt"] = time.time()
    ghi_json(STATE, st)
    log(f"đã thanh toán {a.tk} {a.tien}")
    print("đã báo đã thanh toán")


SKILL_30P = r"C:\Users\ADMIN\.claude\scheduled-tasks\merah-canh-tat-qc-30p\SKILL.md"
KHOA_TAG = os.path.join(TMP, "dang_canh_tag.txt")
CACH_TAG = 5 * 60  # tag liên tục: tối đa 1 lượt / 5 phút


def tong_ket(a):
    """Cuối lượt canh do tag: trả lời người tag – TK nào đang cần thanh toán."""
    cfg = thu_tin()
    st = doc_json(STATE, {})
    ds = doc_ds(a.ds) if a.ds else {}
    no = [f"• {e(ds.get(i, {}).get('ten', i))} ({i}) – {e(v.get('tien') or 'chưa rõ số')}"
          + (" <i>(đã thanh toán, chờ Meta cập nhật)</i>" if v.get("da_tt") else " <i>(đã có bill đủ – chờ thanh toán)</i>" if v.get("yeu_cau") else "")
          for i, v in st.items() if isinstance(v, dict) and v.get("st") in NO]
    tt = os.path.join(TMP, "tt.json")
    moi = a.tu and os.path.exists(tt) and os.path.getmtime(tt) >= float(a.tu)  # lượt này có đọc lại trạng thái thật không
    noi = ((f"🔎 Kiểm tra xong lúc {time.strftime('%H:%M')}.\n" if moi else
            f"⚠️ Chưa kiểm tra lại được lúc {time.strftime('%H:%M')} – dưới đây là kết quả lượt canh trước.\n") +
           ("TK đang cần thanh toán:\n" + "\n".join(no) if no else "✅ Không có TK nào trong list cần thanh toán."))
    if a.sua:  # sửa thẳng tin "Đang kiểm tra" → không ra thêm tin
        try:
            api("editMessageText", chat_id=int(cfg["chat_id"]), message_id=int(a.sua), text=noi, parse_mode="HTML")
            return print("đã sửa tin thành kết quả")
        except Exception as ex:
            log(f"sửa tin lỗi: {ex}")
    gui(cfg, noi, tag=False, tra_loi=a.msg)
    print("đã trả lời tag")


def canh_tag(a):
    """Lịch Windows 1 phút (không tốn token): có người tag bot → gọi Claude chạy ngay bước A–E của lịch 30 phút."""
    cfg = thu_tin()
    t = cfg.get("tag_cho")
    if not t:
        return
    now = time.time()
    try:
        bat_dau = float(io.open(KHOA_TAG, encoding="utf-8").read().strip() or 0)
    except Exception:
        bat_dau = 0
    if now - bat_dau < 20 * 60:  # lượt trước còn đang chạy (tối đa 20 phút)
        return
    if now - cfg.get("tag_lan_cuoi", 0) < CACH_TAG:
        if not t.get("da_bao_cho"):
            gui(cfg, f"⏳ Vừa kiểm tra lúc {time.strftime('%H:%M', time.localtime(cfg['tag_lan_cuoi']))} – "
                     f"sẽ kiểm tra lại lúc {time.strftime('%H:%M', time.localtime(cfg['tag_lan_cuoi'] + CACH_TAG))}.", tag=False, tra_loi=t["msg"])
            t["da_bao_cho"] = True
            ghi_json(NHOM, cfg)
        return
    dang = gui(cfg, "🔎 Đang kiểm tra tài khoản… (khoảng 3–5 phút)", tag=False, tra_loi=t["msg"]).get("message_id")
    cfg.pop("tag_cho", None)
    cfg["tag_lan_cuoi"] = now
    ghi_json(NHOM, cfg)
    os.makedirs(TMP, exist_ok=True)
    io.open(KHOA_TAG, "w", encoding="utf-8").write(str(now))
    ds = os.path.join(TMP, "ds.json")
    prompt = (f"Lượt canh TKQC NGAY do có người tag bot Telegram. Đọc tệp {SKILL_30P}, CHỈ làm mục 'VIỆC THÊM' (bước A đến E: "
              "đọc Sheet, đọc trạng thái TK, chạy kiem, đọc số nợ nếu cần, xử lý bill) – KHÔNG làm phần canh tắt quảng cáo, "
              "KHÔNG thanh toán gì. Công cụ Google Sheets (get_values) và Meta Ads (ads_get_ad_accounts) là công cụ HOÃN: "
              "PHẢI dùng ToolSearch tìm 'get_values' và 'ads_get_ad_accounts' để nạp rồi mới gọi – có sẵn, đừng kết luận là không có. "
              "Chrome: dùng công cụ claude-in-chrome, chọn trình duyệt deviceId bắt đầu bằng 4f6b6d4a, đóng tab sau khi dùng. "
              f"Xong chạy: set PYTHONUTF8=1 && python {os.path.abspath(__file__)} tong-ket --ds {ds} --msg {t['msg']} --sua {dang} --tu {int(now)}")
    import shutil, subprocess
    cl = shutil.which("claude") or os.path.join(os.environ.get("APPDATA", ""), "npm", "claude.cmd")
    try:
        r = subprocess.run([cl, "-p", "--chrome", "--permission-mode", "auto", "--model", "sonnet"], input=prompt,
                           capture_output=True, text=True, encoding="utf-8", timeout=18 * 60, cwd=r"C:\MERAH\he-thong",
                           shell=(os.name == "nt"), creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        log(f"canh-tag xong (mã {r.returncode}): {(r.stdout or r.stderr or '')[-200:]!r}")
    except Exception as ex:
        log(f"canh-tag lỗi: {ex}")
        gui(cfg, "⚠️ Kiểm tra ngay bị lỗi – lượt canh 30 phút vẫn chạy bình thường.", tag=False, tra_loi=t["msg"])
    finally:
        try:
            os.remove(KHOA_TAG)
        except Exception:
            pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lenh", choices=["kiem", "nhom", "chon-nhom", "thu", "bill-cho", "bill-ket-qua", "bill-tong", "da-thanh-toan", "canh-tag", "tong-ket"])
    ap.add_argument("id", nargs="?")
    ap.add_argument("--topic", help="id chủ đề (topic) trong nhóm có chủ đề")
    ap.add_argument("--doc", help="bill-tong: file JSON bill đọc được + dư nợ update"); ap.add_argument("--ds"); ap.add_argument("--tt"); ap.add_argument("--tien")
    ap.add_argument("--msg"); ap.add_argument("--tk"); ap.add_argument("--sua"); ap.add_argument("--tu"); ap.add_argument("--no-moi", help="dư nợ hiện tại đọc lại trên trang thanh toán")
    ap.add_argument("--ket-qua", choices=["du", "thieu", "khong-doc", "khong-ro-tk", "khong-phai-bill"])
    ap.add_argument("--khong-cho-tien", action="store_true", help="báo luôn dù chưa đọc được số tiền (Chrome lỗi)")
    a = ap.parse_args()
    try:
        if a.lenh == "kiem":
            kiem(a)
        elif a.lenh == "canh-tag":
            canh_tag(a)
        elif a.lenh == "tong-ket":
            tong_ket(a)
        elif a.lenh == "bill-cho":
            bill_cho(a)
        elif a.lenh == "bill-tong":
            bill_tong(a)
        elif a.lenh == "bill-ket-qua":
            bill_ket_qua(a)
        elif a.lenh == "da-thanh-toan":
            da_thanh_toan(a)
        elif a.lenh == "nhom":
            cfg = thu_tin()
            print(json.dumps({"nhom_thay": cfg.get("nhom_thay", {}), "dang_chon": cfg.get("chat_id"), "topic": cfg.get("thread_id"), "chu_de": cfg.get("chu_de", {}),
                              "so_thanh_vien": {k: len(v) for k, v in cfg.get("thanh_vien", {}).items()}}, ensure_ascii=False))
        elif a.lenh == "chon-nhom":
            cfg = doc_json(NHOM, {})
            cfg["chat_id"] = a.id
            cfg["thread_id"] = a.topic or ""
            ghi_json(NHOM, cfg)
            print("đã chọn nhóm", a.id, cfg.get("nhom_thay", {}).get(a.id, ""))
        elif a.lenh == "thu":
            cfg = thu_tin()
            gui(cfg, "🤖 <b>MERAH báo nạp ngân sách</b> đã hoạt động – sẽ báo khi tài khoản trong list cần thanh toán (30 phút/lần).")
            print("đã gửi tin thử")
    except Exception as ex:
        log(f"lỗi {a.lenh}: {ex}")
        print(json.dumps({"loi": str(ex)}, ensure_ascii=False))
        sys.exit(1)


if __name__ == "__main__":
    main()
