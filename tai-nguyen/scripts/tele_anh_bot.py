# -*- coding: utf-8 -*-
"""BOT TELEGRAM NHẬN ẢNH ĐĂNG PAGE (sếp chốt 29/11/2026) – bot RIÊNG, tách với bot báo cáo MKT.

Nhân viên gửi ảnh/video vào nhóm "ảnh page" (có bot làm quản trị viên). Lịch Windows chạy file này 1 phút/lần
(không tốn hạn mức Claude):
  - Ngày: lấy từ lời nhắn (vd "28/11", "28-11-2026"); không ghi → ngày gửi.
  - Che mặt: đọc ý lời nhắn ("che mặt", "không che", "khách ok lộ mặt", "che chị áo trắng"...).
    Không rõ / không ghi → MẶC ĐỊNH CHE và bot hỏi lại.
  - Ảnh vào Drive TƯ LIỆU ĐĂNG BÀI/<dd-mm-yyyy>/, lời dặn ghi thêm vào NOTE.txt của ngày đó
    (luồng làm ảnh page đọc NOTE.txt như cũ). Xong xoá bản trên máy.
  - Bot trả lời "Đã nhận N ảnh – dd/mm – CHE MẶT/KHÔNG CHE".
  - Nhắn chữ "không che" / "che hết" (không kèm ảnh) trong 30 phút → sửa lô gần nhất của người đó.

  python tele_anh_bot.py               # 1 lượt (lịch 1 phút gọi)
  python tele_anh_bot.py nhom          # in các nhóm/chat bot đã thấy (để cài nhóm được phép)
  python tele_anh_bot.py cho-phep <chat_id>   # chỉ nhận ảnh từ nhóm này
Token: C:\\MERAH\\.bao-mat\\telegram_anh.txt (sếp tự dán bằng luu_khoa.ps1 -Ten telegram_anh).
"""
import io, json, os, re, subprocess, sys, tempfile, time, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

SEC = r"C:\MERAH\.bao-mat"
TOKEN = os.path.join(SEC, "telegram_anh.txt")
CHO_PHEP = os.path.join(SEC, "telegram_anh_nhom.json")
TU_LIEU = os.environ.get("MERAH_TU_LIEU_THU") or "{{ID_DRIVE}}"  # Drive MERAH/TƯ LIỆU ĐĂNG BÀI (biến môi trường = thư mục thử)
TMP = os.path.join(tempfile.gettempdir(), "merah-tele-anh")
STATE = os.path.join(TMP, "trang_thai.json")
LOCK = os.path.join(TMP, "dang_chay.lock")
LOG = os.path.join(TMP, "nhat_ky.txt")
SUA_TRONG = 30 * 60
DUOI = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp", "image/heic": ".heic", "video/mp4": ".mp4", "video/quicktime": ".mov"}


def log(s):
    os.makedirs(TMP, exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + s + "\n")


def kd(s):
    s = unicodedata.normalize("NFD", (s or "").lower()).replace("đ", "d")
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def doc_y(txt):
    """Trả (che, ro_y): che = True/False; ro_y = False khi phải đoán (mặc định che)."""
    t = " " + re.sub(r"[^a-z0-9]+", " ", kd(txt)) + " "
    if not t.strip():
        return True, False
    khong = [" khong che ", " ko che ", " k che ", " kh che ", " khg che ", " hong che ", " ko can che ", " khong can che ",
             " k can che ", " bo che ", " lo mat ", " show mat ", " de mat ", " dong y lo ", " ok lo ", " cho lo ",
             " khong can giau ", " no cover ", " khoi che ", " khoi can che "]
    if any(k in t for k in khong):
        # "không cho lộ mặt" / "không đồng ý lộ" = phải che
        if any(k in t for k in [" khong cho lo ", " ko cho lo ", " k cho lo ", " khong dong y lo ", " ko dong y lo ",
                                " khong duoc lo ", " ko duoc lo ", " khong show mat ", " ko show mat "]):
            return True, True
        return False, True
    if " che " in t or " giau mat " in t or " an mat " in t or " cover " in t:
        return True, True
    return True, False


CHE_TEN = {"mat": "CHE MẶT KHÁCH", "mat_mat": "CHE MẮT KHÁCH (thanh che mắt)", "khong": "KHÔNG CHE (khách đồng ý lộ mặt)"}
CHE_NGAN = {"mat": "CHE MẶT", "mat_mat": "CHE MẮT", "khong": "KHÔNG CHE"}
_AI_NHO = {}


def hieu_y(txt):
    """AI đọc ý lời dặn (Claude CLI, model Haiku – rẻ, ~vài giây). Trả {che: mat|mat_mat|khong, ro: bool, ai_da: bool, ghi_chu}.
    Không gọi được AI → dự phòng bằng từ khoá (doc_y)."""
    txt = (txt or "").strip()
    if not txt:
        return {"che": "mat", "ro": False, "ai_da": False, "ghi_chu": ""}
    if txt in _AI_NHO:
        return _AI_NHO[txt]
    import shutil
    prompt = ("Bạn đọc lời dặn của nhân viên spa MERAH gửi kèm ảnh khách để làm ảnh đăng Facebook (tiếng Việt/Anh/Tagalog, có thể viết tắt, "
              "không dấu, sai chính tả). Hiểu Ý, không bắt từ khoá. Trả về DUY NHẤT 1 dòng JSON:\n"
              '{"che":"mat|mat_mat|khong|chua_ro","ai_da":true/false,"ghi_chu":"..."}\n'
              "- che=mat: che/cover/giấu/làm mờ MẶT khách. che=mat_mat: chỉ che MẮT (cover mắt, che mắt, bịt mắt). "
              "che=khong: khách đồng ý lộ mặt / không cần che / show mặt. chua_ro: lời nhắn không nói gì về che.\n"
              "- 'mat' không dấu mà không rõ mặt hay mắt → coi là mặt.\n"
              "- ai_da=true nếu dặn làm đẹp da bằng AI / AI đẹp da.\n"
              "- ghi_chu: yêu cầu riêng ngắn gọn bằng tiếng Việt (che người nào, ảnh nào, đăng giờ nào...), không có thì rỗng.\n"
              "Lời dặn: <<<" + txt[:500] + ">>>")
    try:
        cl = shutil.which("claude") or os.path.join(os.environ.get("APPDATA", ""), "npm", "claude.cmd")
        r = subprocess.run([cl, "-p", "--model", "haiku"], input=prompt, capture_output=True, text=True, encoding="utf-8",
                           timeout=90, shell=(os.name == "nt"), creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        m = re.search(r"\{.*\}", r.stdout or "", re.S)
        j = json.loads(m.group(0))
        che = j.get("che")
        kq = {"che": che if che in CHE_TEN else "mat", "ro": che in CHE_TEN, "ai_da": bool(j.get("ai_da")),
              "ghi_chu": str(j.get("ghi_chu") or "")[:200], "nguon": "AI"}
    except Exception as e:
        log("AI hiểu ý lỗi, dùng từ khoá: %s" % e)
        che, ro = doc_y(txt)
        kq = {"che": "mat" if che else "khong", "ro": ro, "ai_da": "ai" in kd(txt).split(), "ghi_chu": "", "nguon": "từ khoá"}
    _AI_NHO[txt] = kq
    return kq


def doc_ngay(txt, ts):
    lt = time.localtime(ts)
    m = re.search(r"(?<!\d)(\d{1,2})\s*[/.\-]\s*(\d{1,2})(?:\s*[/.\-]\s*(\d{2,4}))?(?!\d)", txt or "")
    if m:
        d, mo = int(m.group(1)), int(m.group(2))
        y = int(m.group(3)) if m.group(3) else lt.tm_year
        if y < 100:
            y += 2000
        if 1 <= d <= 31 and 1 <= mo <= 12:
            return "%02d-%02d-%04d" % (d, mo, y), True
    return time.strftime("%d-%m-%Y", lt), False


def doc_json(p, mac=None):
    try:
        return json.load(io.open(p, encoding="utf-8-sig"))
    except Exception:
        return mac


def ghi_json(p, v):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with io.open(p + ".tmp", "w", encoding="utf-8") as f:
        json.dump(v, f, ensure_ascii=False, indent=1)
    os.replace(p + ".tmp", p)


def api():
    import requests
    t = open(TOKEN, encoding="utf-8").read().strip()
    return requests, "https://api.telegram.org/bot" + t, "https://api.telegram.org/file/bot" + t


def rclone(*a, inp=None):
    from duong_dan_may import dat_rclone
    dat_rclone()
    p = subprocess.run(["rclone", *a, "--drive-root-folder-id", TU_LIEU], input=inp, capture_output=True, timeout=600,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if p.returncode:
        raise RuntimeError("rclone %s: %s" % (a[0], p.stderr.decode("utf-8", "replace")[-300:]))
    return p.stdout


def them_note(ngay, dong):
    try:
        cu = rclone("cat", "merah:%s/NOTE.txt" % ngay).decode("utf-8", "replace")
    except Exception:
        cu = ""
    if not cu.strip():
        cu = "NOTE – tư liệu đăng page %s (nhận qua bot Telegram ảnh page)\n" % ngay.replace("-", "/")
    moi = cu.rstrip("\n") + "\n" + dong + "\n"
    rclone("rcat", "merah:%s/NOTE.txt" % ngay, inp=moi.encode("utf-8"))


def tra_loi(rq, b, chat, txt, reply=None, thread=None):
    d = {"chat_id": chat, "text": txt}
    if reply:
        d["reply_to_message_id"] = reply
        d["allow_sending_without_reply"] = True
    if thread:
        d["message_thread_id"] = thread
    try:
        rq.post(b + "/sendMessage", data=d, timeout=30)
    except Exception as e:
        log("gửi trả lời lỗi: %s" % e)


def tep_cua(m):
    if m.get("photo"):
        p = max(m["photo"], key=lambda x: x.get("file_size") or x.get("width", 0) * x.get("height", 0))
        return p["file_id"], ".jpg", p.get("file_size") or 0
    for k in ("document", "video"):
        d = m.get(k)
        if d and (d.get("mime_type", "").startswith("image/") or d.get("mime_type", "").startswith("video/")):
            ext = DUOI.get(d.get("mime_type")) or os.path.splitext(d.get("file_name") or "")[1] or ".bin"
            return d["file_id"], ext, d.get("file_size") or 0
    return None


def dem_tep(ds):
    v = sum(1 for x in ds if os.path.splitext(x)[1].lower() in (".mp4", ".mov"))
    a = len(ds) - v
    return " + ".join(x for x in ["%d ảnh" % a if a else "", "%d video" % v if v else ""] if x)


def yeu_cau(y):
    """Câu yêu cầu ngắn cho thông báo trong nhóm (sếp chốt 29/11: chỉ số ảnh + yêu cầu + đã đẩy vào tư liệu ngày nào)."""
    t = {"mat": "Che mặt khách", "mat_mat": "Che mắt khách", "khong": "Không che (khách đồng ý lộ mặt)"}[y["che"]]
    if not y["ro"]:
        t += " (chưa ghi yêu cầu – mặc định che)"
    if y["ai_da"]:
        t += ", AI đẹp da"
    if y["ghi_chu"]:
        t += ". " + y["ghi_chu"].rstrip(".")
    return t


def ten_nguoi(m):
    fo = m.get("forward_origin") or {}  # tin chuyển tiếp → ghi tên người gửi gốc
    goc = fo.get("sender_user") or {}
    if goc or fo.get("sender_user_name"):
        ten = " ".join(x for x in [goc.get("first_name"), goc.get("last_name")] if x) or fo.get("sender_user_name")
        u = m.get("from") or {}
        return "%s (%s chuyển tiếp)" % (ten, u.get("first_name") or "?")
    u = m.get("from") or {}
    return (" ".join(x for x in [u.get("first_name"), u.get("last_name")] if x) or u.get("username") or "?").strip()


def mot_luot():
    rq, b, bf = api()
    st = doc_json(STATE, {}) or {}
    off = st.get("offset", 0)
    r = rq.get(b + "/getUpdates", params={"offset": off, "timeout": 0, "allowed_updates": json.dumps(["message"])}, timeout=60).json()
    if not r.get("ok"):
        raise RuntimeError("getUpdates: %s" % r.get("description"))
    ups = r.get("result", [])
    cho = doc_json(CHO_PHEP, {}) or {}
    ds_ok = set(str(x) for x in cho.get("chat_ids", []))
    thay = st.setdefault("thay_chat", {})
    lo = {}            # khoá lô -> {tin nhắn}
    nhom_cap = st.setdefault("album", {})  # media_group_id -> caption (album rơi sang lượt sau)
    sua = []
    for u in ups:
        off = max(off, u["update_id"] + 1)
        m = u.get("message")
        if not m:
            continue
        c = m["chat"]
        thay[str(c["id"])] = {"ten": c.get("title") or ten_nguoi(m), "loai": c.get("type"), "luc": time.strftime("%d/%m %H:%M")}
        if str(c["id"]) not in ds_ok:
            continue
        cap = m.get("caption") or ""
        f = tep_cua(m)
        if not f:
            if m.get("text") and not m["text"].startswith("/"):
                sua.append(m)
            continue
        g = m.get("media_group_id")
        if g and cap:
            nhom_cap[g] = {"cap": cap, "luc": time.time()}
        k = "g" + g if g else "m%s" % m["message_id"]
        e = lo.setdefault(k, {"chat": c["id"], "thread": m.get("message_thread_id"), "reply": m["message_id"], "ts": m["date"],
                              "nguoi": ten_nguoi(m), "uid": (m.get("from") or {}).get("id"), "tep": [], "g": g})
        e["tep"].append((m["message_id"], f))
    for e in lo.values():  # album: lời nhắn chỉ gắn vào 1 ảnh → dùng cho cả lô
        e["cap"] = (nhom_cap.get(e["g"]) or {}).get("cap", "") if e["g"] else ""
    for u in ups:  # tin 1 ảnh: lời nhắn của chính nó
        m = u.get("message") or {}
        if not m.get("media_group_id") and ("m%s" % m.get("message_id")) in lo:
            lo["m%s" % m["message_id"]]["cap"] = m.get("caption") or ""
    # Lời dặn nhắn riêng (không kèm ảnh): thường gửi NGAY SAU lô ảnh ("Team cover mặt khách rồi đăng nhé")
    # → gắn cho lô ảnh ngay TRƯỚC nó (≤ 5 phút, cùng người); không có lô trước → giữ cho lô ảnh KẾ TIẾP (≤ 15 phút).
    dung = set()
    for m in sua:
        if not hieu_y(m["text"])["ro"] and not doc_ngay(m["text"], m["date"])[1]:
            continue
        uid = (m.get("from") or {}).get("id")
        truoc = [e for e in lo.values() if e["uid"] == uid and max(x[0] for x in e["tep"]) < m["message_id"] and 0 <= m["date"] - e["ts"] <= 300]
        if truoc:
            e = max(truoc, key=lambda e: max(x[0] for x in e["tep"]))
            e["cap"] = (e["cap"].strip() + " / " if e["cap"].strip() else "") + m["text"]
            dung.add(m["message_id"])
        elif not any(e["uid"] == uid and min(x[0] for x in e["tep"]) > m["message_id"] for e in lo.values()) and                 str(uid) in st.get("lo_gan", {}):
            pass  # lô trước đã xử lý ở lượt trước → nhánh SỬA bên dưới
        else:
            st.setdefault("dan_truoc", {})[str(uid)] = {"cap": m["text"], "ts": m["date"], "mid": m["message_id"]}
    for e in sorted(lo.values(), key=lambda e: min(x[0] for x in e["tep"])):  # lô không lời nhắn → lời dặn nhắn trước đó
        d = st.get("dan_truoc", {}).get(str(e["uid"]))
        if not e["cap"].strip() and d and d["mid"] not in dung and d["mid"] < min(x[0] for x in e["tep"]) and 0 <= e["ts"] - d["ts"] <= 900:
            e["cap"] = d["cap"]
            dung.add(d["mid"])
    sua = [m for m in sua if m["message_id"] not in dung and str(m["message_id"]) not in [str(v.get("mid")) for v in st.get("dan_truoc", {}).values()]]
    gan = st.setdefault("lo_gan", {})
    for k, e in lo.items():
        ngay, co_ngay = doc_ngay(e["cap"], e["ts"])
        y = hieu_y(e["cap"])
        os.makedirs(os.path.join(TMP, ngay), exist_ok=True)
        ten_ok, loi = [], []
        for mid, (fid, ext, size) in e["tep"]:
            if size and size > 20 * 1024 * 1024:
                loi.append("1 tệp > 20MB (Telegram không cho bot tải – gửi qua Drive)")
                continue
            try:
                gf = rq.get(b + "/getFile", params={"file_id": fid}, timeout=60).json()
                if not gf.get("ok"):
                    raise RuntimeError(gf.get("description"))
                data = rq.get(bf + "/" + gf["result"]["file_path"], timeout=300).content
                ten = "tg-%s-%s%s" % (time.strftime("%H%M%S", time.localtime(e["ts"])), mid, ext)
                p = os.path.join(TMP, ngay, ten)
                with open(p, "wb") as fo:
                    fo.write(data)
                rclone("copyto", p, "merah:%s/%s" % (ngay, ten))
                os.remove(p)
                ten_ok.append(ten)
            except Exception as ex:
                loi.append(str(ex)[:120])
                log("tải/đẩy lỗi %s: %s" % (mid, ex))
        if not ten_ok:
            tra_loi(rq, b, e["chat"], "⚠️ Chưa nhận được ảnh: " + "; ".join(loi), e["reply"], e["thread"])
            continue
        dong = "[Telegram %s – %s] %d tệp (%s): %s%s%s%s. Lời dặn: \"%s\"" % (
            time.strftime("%d/%m %H:%M", time.localtime(e["ts"])), e["nguoi"], len(ten_ok), ", ".join(ten_ok), CHE_TEN[y["che"]],
            "" if y["ro"] else " (mặc định – lời nhắn chưa rõ)", " + SHOW MẶT + AI ĐẸP DA" if y["ai_da"] else "",
            (". Yêu cầu riêng: " + y["ghi_chu"]) if y["ghi_chu"] else "", e["cap"].strip() or "(không ghi)")
        try:
            them_note(ngay, dong)
        except Exception as ex:
            log("ghi NOTE lỗi %s: %s" % (ngay, ex))
            loi.append("chưa ghi được NOTE")
        gan[str(e["uid"])] = {"ngay": ngay, "tep": ten_ok, "luc": time.time(), "chat": e["chat"]}
        t = "✅ Đã tiếp nhận %s\n📝 Yêu cầu: %s\n📁 Đã đẩy vào Tư liệu đăng bài ngày %s" % (
            dem_tep(ten_ok), yeu_cau(y), ngay.replace("-", "/"))
        if loi:
            t += "\n⚠️ " + "; ".join(loi)
        tra_loi(rq, b, e["chat"], t, e["reply"], e["thread"])
        log("nhận %s %d tệp che=%s ro=%s (%s)" % (ngay, len(ten_ok), y["che"], y["ro"], y.get("nguon")))
    for m in sua:
        g = gan.get(str((m.get("from") or {}).get("id")))
        t = m["text"]
        if not g or time.time() - g["luc"] > SUA_TRONG:
            continue
        y = hieu_y(t)
        if not y["ro"]:
            continue
        try:
            them_note(g["ngay"], "[Telegram %s – %s] SỬA lô %s: %s. Lời dặn: \"%s\"" % (
                time.strftime("%d/%m %H:%M", time.localtime(m["date"])), ten_nguoi(m), ", ".join(g["tep"]),
                CHE_TEN[y["che"]] + ((". " + y["ghi_chu"]) if y["ghi_chu"] else ""), t.strip()))
            tra_loi(rq, b, m["chat"]["id"], "✏️ Đã sửa yêu cầu %s ngày %s: %s" % (dem_tep(g["tep"]), g["ngay"].replace("-", "/"),
                    yeu_cau(y)), m["message_id"], m.get("message_thread_id"))
        except Exception as ex:
            log("sửa NOTE lỗi: %s" % ex)
    now = time.time()
    st["album"] = {k: v for k, v in nhom_cap.items() if now - v["luc"] < 3600}
    st["lo_gan"] = {k: v for k, v in gan.items() if now - v["luc"] < SUA_TRONG}
    st["dan_truoc"] = {k: v for k, v in st.get("dan_truoc", {}).items() if now - v["ts"] < 900 and v["mid"] not in dung}
    st["offset"] = off
    ghi_json(STATE, st)


def main():
    a = sys.argv[1:]
    if a and a[0] == "nhom":
        rq, b, _ = api()
        st = doc_json(STATE, {}) or {}
        r = rq.get(b + "/getUpdates", params={"offset": st.get("offset", 0), "timeout": 0}, timeout=60).json()
        thay = st.get("thay_chat", {})
        for u in r.get("result", []):
            m = u.get("message") or u.get("my_chat_member") or {}
            c = m.get("chat") or {}
            if c:
                thay[str(c["id"])] = {"ten": c.get("title") or c.get("first_name"), "loai": c.get("type"), "luc": "mới"}
        print(json.dumps(thay, ensure_ascii=False, indent=1))
        print("Nhóm đang được phép:", (doc_json(CHO_PHEP, {}) or {}).get("chat_ids", []))
        return
    if a and a[0] == "cho-phep":
        cho = doc_json(CHO_PHEP, {}) or {}
        ds = set(str(x) for x in cho.get("chat_ids", []))
        ds.add(a[1])
        ghi_json(CHO_PHEP, {"chat_ids": sorted(ds)})
        print("Đã cho phép:", sorted(ds))
        return
    if not os.path.exists(TOKEN):
        return
    os.makedirs(TMP, exist_ok=True)
    if os.path.exists(LOCK) and time.time() - os.path.getmtime(LOCK) < 900:
        return
    open(LOCK, "w").close()
    try:
        mot_luot()
    except Exception as e:
        log("LỖI: %s" % e)
    finally:
        try:
            os.remove(LOCK)
        except Exception:
            pass


if __name__ == "__main__":
    main()
