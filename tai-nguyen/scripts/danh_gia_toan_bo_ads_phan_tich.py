import json, collections, re
D = json.load(open(r"C:\Users\ADMIN\AppData\Local\Temp\claude\766680b8f295063b\{{ID_KET_NOI}}\scratchpad\toan_bo.json", encoding="utf-8"))
D = [x for x in D if not re.search(r"TD -|TUYỂN|TUYEN|VINH QUANG", x["camp"].upper()) and x["geo"] not in ("QA","SA")]
for x in D:
    x["nam"] = ""
    x["ben"] = "CLAUDE" if x["camp"].upper().startswith(("CLAUDE", "[CQC]")) else "SẾP"
    x["opt2"] = {"MESSAGING_PURCHASE_CONVERSION": "Lượt mua", "CONVERSATIONS": "Tin nhắn"}.get(x["opt"], x["opt"])
    lo = int(x["tuoi"].split("-")[0]) if x["tuoi"].split("-")[0].isdigit() else 0
    x["tuoi2"] = "18-25" if lo <= 25 else ("26-29" if lo < 30 else "30+")
    x["geo2"] = "Bán kính quanh Makati" if "km" in x["geo"] else "Toàn PH / vùng"
    x["st"] = "Có sở thích" if x["so_thich"] else "Không sở thích"
    x["adv2"] = "Advantage+ đối tượng BẬT" if x["adv"] == 1 else "Advantage+ đối tượng TẮT"
def bang(tieu, f, loc=lambda x: True):
    G = collections.defaultdict(collections.Counter)
    for x in D:
        if not loc(x): continue
        c = G[f(x)]; c["n"] += 1; c["chi"] += x["chi"]; c["tin"] += x["tin"]; c["d3"] += x["d3"]; c["don"] += x["don"]; c["clk"] += x["clk"]; c["imp"] += x["imp"]
    print(f"\n### {tieu}\n| Nhóm | Số nhóm QC | Chi | Tin | Giá tin | Tin 3 | Đơn | Giá/đơn | Đơn/100 tin | CTR |\n|---|---|---|---|---|---|---|---|---|---|")
    for k, c in sorted(G.items(), key=lambda kv: -kv[1]["chi"]):
        t = c["tin"] or 1
        print(f"| {k} | {c['n']} | {c['chi']:,.0f} | {c['tin']:.0f} | {c['chi']/t:,.0f} | {c['d3']/t*100:.0f}% | {c['don']:.0f} | {(c['chi']/c['don'] if c['don'] else 0):,.0f} | {c['don']/t*100:.1f} | {(c['clk']/c['imp']*100 if c['imp'] else 0):.1f}% |")
bang("Năm × bên × tối ưu", lambda x: f"{x['nam']} {x['ben']} {x['opt2']}")
TN = lambda x: x["opt2"] == "Tin nhắn"
bang("Camp TIN NHẮN – loại nội dung", lambda x: f"{x['nam']} {x['loai']}", TN)
bang("Camp TIN NHẮN – tuổi tối thiểu", lambda x: f"{x['nam']} {x['tuoi2']}", TN)
bang("Camp TIN NHẮN – khu vực", lambda x: f"{x['nam']} {x['geo2']}", TN)
bang("Camp TIN NHẮN – giới tính", lambda x: f"{x['nam']} {x['gt']}", TN)
bang("Camp TIN NHẮN – sở thích", lambda x: f"{x['nam']} {x['st']}", TN)
bang("Camp TIN NHẮN – Advantage+ đối tượng", lambda x: f"{x['nam']} {x['adv2']}", TN)
bang("Camp TIN NHẮN – vị trí", lambda x: f"{x['nam']} {x['vitri']}", TN)
LMf = lambda x: x["opt2"] == "Lượt mua"
bang("Camp LƯỢT MUA – loại nội dung", lambda x: f"{x['nam']} {x['loai']}", LMf)
bang("Camp LƯỢT MUA – tuổi", lambda x: f"{x['tuoi2']}", LMf)
bang("Camp LƯỢT MUA – khu vực", lambda x: f"{x['geo2']}", LMf)
bang("Camp LƯỢT MUA – vị trí", lambda x: f"{x['vitri']}", LMf)
print("\n### Top 15 nhóm ra đơn (mọi thời gian)\n| Nhóm | Từ–đến | Tối ưu | Tuổi | GT | Khu vực | Nội dung | Chi | Đơn | Giá/đơn | Tin 3 |\n|---|---|---|---|---|---|---|---|---|---|---|")
for x in sorted(D, key=lambda x: -x["don"])[:15]:
    t = x["tin"] or 1
    print(f"| {x['nhom'][:48]} | {x['tu'][5:]}→{x['den'][5:]} {x['nam']} | {x['opt2']} | {x['tuoi']} | {x['gt']} | {x['geo']} | {x['loai']} | {x['chi']:,.0f} | {x['don']:.0f} | {(x['chi']/x['don'] if x['don'] else 0):,.0f} | {x['d3']/t*100:.0f}% |")
print("\n### Nhóm đốt tiền nhiều nhất (≥3tr, giá/đơn > 1,5tr hoặc 0 đơn)\n| Nhóm | Năm | Tối ưu | Tuổi | Khu vực | Nội dung | Chi | Đơn | Tin 3 |\n|---|---|---|---|---|---|---|---|---|")
for x in sorted([x for x in D if x["chi"] >= 3e6 and (x["don"] == 0 or x["chi"]/x["don"] > 1.5e6)], key=lambda x: -x["chi"])[:12]:
    t = x["tin"] or 1
    print(f"| {x['nhom'][:48]} | {x['nam']} | {x['opt2']} | {x['tuoi']} | {x['geo']} | {x['loai']} | {x['chi']:,.0f} | {x['don']:.0f} | {x['d3']/t*100:.0f}% |")
