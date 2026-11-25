"""Đổi vị trí các nhóm CLAUDE đang chạy: CHỈ Facebook thủ công, bỏ Reels overlay + Stories (sếp chốt 20/11). Chạy: python bo_reels_overlay.py (xem trước) / --lam (làm). Cần TK MR 1 không UNSETTLED."""
import sys, json
sys.path.insert(0, r"C:\MERAH\he-thong\tai-nguyen\scripts")
import canh_qc as C
C.TOK = C.token()
FB = ["feed", "marketplace", "video_feeds", "search", "instream_video", "facebook_reels", "profile_feed"]  # sếp chốt 20/11: chỉ Facebook thủ công, bỏ Reels overlay + Stories
IG = ["stream", "story", "explore", "explore_home", "reels", "profile_feed", "ig_search", "profile_reels"]
camps = C.lay_het(f"{C.TK}/campaigns", fields="id,name", filtering='[{"field":"name","operator":"CONTAIN","value":"CLAUDE"}]', effective_status='["ACTIVE"]')
lam = "--lam" in sys.argv
for c in camps:
    if not c["name"].upper().startswith("CLAUDE"): continue
    for s in C.lay_het(f"{c['id']}/adsets", fields="id,name,effective_status,targeting", effective_status='["ACTIVE"]'):
        t = s["targeting"]
        cur = t.get("facebook_positions")
        if cur and "facebook_reels_overlay" not in cur:
            print("ĐÃ BỎ TRƯỚC ĐÓ", s["name"]); continue
        t.update(publisher_platforms=["facebook"], facebook_positions=FB)
        for k in ("instagram_positions", "messenger_positions", "audience_network_positions", "threads_positions"):
            t.pop(k, None)
        t.pop("audience_network_positions", None)
        print(("SỬA " if lam else "SẼ SỬA ") + s["name"])
        if lam:
            print("  ", C.api("POST", s["id"], targeting=json.dumps(t)))
