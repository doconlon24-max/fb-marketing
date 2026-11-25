"""Insight khách camp lượt mua (LM): tuổi×giới, khu vực, vị trí, thiết bị, giờ, thứ, top quảng cáo. Chỉ ĐỌC Meta.
Chạy: python insight_luot_mua.py > bang.md rồi cập nhật quang-cao/insight-khach-hang-luot-mua.md (2 tuần/lần). Đổi TR bên dưới nếu cần."""
import sys, json, collections, datetime
sys.path.insert(0, r"C:\MERAH\he-thong\tai-nguyen\scripts")
import canh_qc as C
C.TOK = C.token()
T="onsite_conversion.messaging_conversation_started_7d"; D3="onsite_conversion.messaging_user_depth_3_message_send"
def a(r,k): return sum(float(x["value"]) for x in r.get("actions",[]) or [] if x["action_type"]==k)
def don(r):
    for k in C.DON_KEYS:
        v=a(r,k)
        if v: return v
    return 0
TR=json.dumps({"since":"2026-09-01","until":datetime.date.today().isoformat()})
LM=json.dumps([{"field":"campaign.name","operator":"CONTAIN","value":"LM"}])
def bang(tieu, bd, f=LM, top=12, key=None):
    rr=C.lay_het(f"{C.TK}/insights", level="account", breakdowns=bd, time_range=TR, filtering=f, fields="spend,actions,impressions,clicks", limit=500)
    out=[]
    for x in rr:
        lab=" / ".join(str(x.get(b,"")) for b in bd.split(","))
        chi=float(x["spend"]); t=a(x,T); d=don(x)
        out.append((d, chi, lab, t, a(x,D3)))
    tot_d=sum(o[0] for o in out) or 1; tot_c=sum(o[1] for o in out) or 1
    print(f"\n### {tieu}\n| Nhóm | Chi | % chi | Tin | Giá tin | Tin 3 | Đơn | % đơn | Giá/đơn | Đơn/100 tin |\n|---|---|---|---|---|---|---|---|---|---|")
    for d,chi,lab,t,d3 in sorted(out, key=key or (lambda o:-o[0]))[:top]:
        if chi<50000 and d==0: continue
        print(f"| {lab} | {chi:,.0f} | {chi/tot_c*100:.0f}% | {t:.0f} | {(chi/t if t else 0):,.0f} | {(d3/t*100 if t else 0):.0f}% | {d:.0f} | {d/tot_d*100:.0f}% | {(chi/d if d else 0):,.0f} | {(d/t*100 if t else 0):.1f} |")
bang("Tuổi × giới tính","age,gender",top=14)
bang("Khu vực","region",top=10)
bang("Vị trí hiển thị","publisher_platform,platform_position",top=10)
bang("Thiết bị","impression_device",top=6)
bang("Giờ trong ngày (giờ tài khoản GMT+7; PH = +1)","hourly_stats_aggregated_by_advertiser_time_zone",top=24,key=lambda o:o[2])
# thứ trong tuần
rr=C.lay_het(f"{C.TK}/insights", level="account", time_increment=1, time_range=TR, filtering=LM, fields="spend,actions,date_start", limit=500)
W=collections.defaultdict(collections.Counter)
for x in rr:
    w=datetime.date.fromisoformat(x["date_start"]).weekday(); c=W[w]; c["chi"]+=float(x["spend"]); c["t"]+=a(x,T); c["d"]+=don(x)
ten=["T2","T3","T4","T5","T6","T7","CN"]
print("\n### Thứ trong tuần\n| Thứ | Chi | Tin | Đơn | Giá/đơn |\n|---|---|---|---|---|")
for w in range(7):
    c=W[w]; print(f"| {ten[w]} | {c['chi']:,.0f} | {c['t']:.0f} | {c['d']:.0f} | {(c['chi']/c['d'] if c['d'] else 0):,.0f} |")
# quảng cáo
ads=C.lay_het(f"{C.TK}/insights", level="ad", time_range=TR, filtering=LM, fields="ad_name,ad_id,campaign_name,spend,actions,frequency,ctr", limit=500)
print("\n### Top quảng cáo ra đơn (camp lượt mua)\n| Quảng cáo | Camp | Chi | Tin | Tin 3 | Đơn | Giá/đơn | Tần suất | CTR |\n|---|---|---|---|---|---|---|---|---|")
for x in sorted(ads, key=lambda x:-don(x))[:12]:
    chi=float(x["spend"]); t=a(x,T); d=don(x)
    print(f"| {x['ad_name'][:45]} | {x['campaign_name'][:35]} | {chi:,.0f} | {t:.0f} | {(a(x,D3)/t*100 if t else 0):.0f}% | {d:.0f} | {(chi/d if d else 0):,.0f} | {float(x.get('frequency',0)):.1f} | {float(x.get('ctr',0)):.1f}% |")
