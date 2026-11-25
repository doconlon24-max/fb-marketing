"""Áp CÀI ĐẶT CHUẨN mới (sếp chốt 20/11) cho các nhóm CLAUDE đang bật. Nhóm Lượt mua (LM) giữ nguyên để theo dõi, CHỈ bỏ Reels overlay.
- Tuổi 26–64 (giữ giới tính đang có), bán kính 16km, vị trí THỦ CÔNG chỉ Facebook (bỏ Reels overlay + Stories, không tự động).
Chạy tay: python ap_cai_dat_moi.py (xem trước) / --lam (làm thật).
canh_qc.py tự gọi ap(lam=True) mỗi lượt khi còn file C:\\MERAH\\trang-thai-may\\cho_ap_cai_dat_moi.json và TK ghi được.
"""
import json, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import canh_qc as C

CHO = os.path.join(C.MAY, "cho_ap_cai_dat_moi.json")
FB = ["feed", "marketplace", "search", "instream_video", "facebook_reels", "profile_feed"]
IG = ["stream", "story", "explore_home", "reels", "profile_feed", "ig_search", "profile_reels"]


def ap(lam=False):
    """Trả list (id, tên, thay đổi). Lỗi Meta (TK khoá) → ném RuntimeError."""
    kq = []
    camps = C.lay_het(f"{C.TK}/campaigns", fields="id,name", effective_status='["ACTIVE"]',
                      filtering='[{"field":"name","operator":"CONTAIN","value":"CLAUDE"}]')
    for c in camps:
        if not c["name"].upper().startswith("CLAUDE"):
            continue
        for s in C.lay_het(f"{c['id']}/adsets", fields="id,name,optimization_goal,targeting", effective_status='["ACTIVE"]'):
            t = s["targeting"]
            if s.get("optimization_goal") == "MESSAGING_PURCHASE_CONVERSION" or " LM " in s["name"].upper():
                # nhóm Lượt mua: sếp dặn giữ nguyên để theo dõi – CHỈ bỏ Reels overlay (sếp duyệt bỏ overlay ở mọi nhóm CLAUDE)
                if t.get("facebook_positions") and "facebook_reels_overlay" not in t["facebook_positions"]:
                    continue
                t.update(publisher_platforms=["facebook", "instagram", "messenger"],
                         facebook_positions=FB + ["story", "notification"], instagram_positions=IG, messenger_positions=["story"])
                if lam:
                    C.api("POST", s["id"], targeting=json.dumps(t)); time.sleep(31)
                kq.append((s["id"], s["name"], "chỉ bỏ vị trí Reels overlay (nhóm Lượt mua – giữ nguyên phần còn lại)"))
                continue
            doi = []
            if t.get("age_min") != 26 or t.get("age_max") != 64:
                doi.append(f"tuổi {t.get('age_min')}-{t.get('age_max')} → 26-64")
                t["age_min"], t["age_max"] = 26, 64
            for g in t.get("geo_locations", {}).get("custom_locations", []) + t.get("geo_locations", {}).get("cities", []):
                if g.get("radius") and g.get("radius") != 16:
                    doi.append(f"bán kính {g['radius']} → 16km")
                    g["radius"], g["distance_unit"] = 16, "kilometer"
            if t.get("publisher_platforms") != ["facebook"] or sorted(t.get("facebook_positions") or []) != sorted(FB):
                doi.append("vị trí → chỉ Facebook thủ công (bỏ Reels overlay, Stories)")
                t["publisher_platforms"], t["facebook_positions"] = ["facebook"], FB
                for k in ("instagram_positions", "messenger_positions", "audience_network_positions", "threads_positions"):
                    t.pop(k, None)
            if not doi:
                continue
            ten = s["name"].replace("30-64", "26-64").replace("25-64", "26-64").replace("15km", "16km")
            if lam:
                C.api("POST", s["id"], targeting=json.dumps(t), **({"name": ten} if ten != s["name"] else {})); time.sleep(31)
            kq.append((s["id"], s["name"], "; ".join(doi)))
    return kq


if __name__ == "__main__":
    C.TOK = C.token()
    for i, n, d in ap(lam="--lam" in sys.argv):
        print(("ĐÃ SỬA " if "--lam" in sys.argv else "SẼ SỬA ") + n + " | " + d)
