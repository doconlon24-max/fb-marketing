import sys, json, re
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
ins=C.lay_het(f"{C.TK}/insights", level="adset", date_preset="maximum", fields="adset_id,adset_name,campaign_name,spend,actions,impressions,clicks,frequency,date_start,date_stop", limit=500)
print("adset có số liệu:", len(ins))
out=[]
for x in ins:
    if float(x["spend"])<20000: continue
    s=C.api("GET", x["adset_id"], fields="optimization_goal,destination_type,targeting,start_time,end_time,daily_budget,lifetime_budget,adset_schedule,campaign{daily_budget,objective,created_time}")
    ads=C.api("GET", f"{x['adset_id']}/ads", fields="creative{object_type,object_story_id,video_id,image_url}", limit=20).get("data",[])
    loai=set()
    for ad in ads:
        cr=ad.get("creative") or {}
        ot=cr.get("object_type","")
        loai.add("video" if (ot=="VIDEO" or cr.get("video_id")) else ("ảnh" if ot in ("PHOTO","SHARE","STATUS") else ot or "?"))
    t=s.get("targeting",{}); geo=t.get("geo_locations",{})
    gl=geo.get("cities",[])+geo.get("custom_locations",[])
    out.append(dict(camp=x["campaign_name"], nhom=x["adset_name"], tu=x["date_start"], den=x["date_stop"], chi=float(x["spend"]), tin=a(x,T), d3=a(x,D3), don=don(x),
        imp=float(x.get("impressions",0)), clk=float(x.get("clicks",0)), freq=float(x.get("frequency",0)),
        opt=s.get("optimization_goal"), tuoi=f"{t.get('age_min')}-{t.get('age_max')}", gt={1:"Nam",2:"Nữ"}.get((t.get("genders") or [0])[0],"All"),
        geo=(f"{len(gl)} điểm, {max([g.get('radius',0) or 0 for g in gl])}km" if gl else ",".join(geo.get("countries",[]) or [r.get("name","") for r in geo.get("regions",[])]) or "?"),
        vitri="AUTO" if not t.get("publisher_platforms") else "+".join(t["publisher_platforms"]), adv=t.get("targeting_automation",{}).get("advantage_audience"),
        so_thich=len(t.get("flexible_spec",[]) or []), ns=s.get("daily_budget") or s.get("lifetime_budget") or (s.get("campaign") or {}).get("daily_budget"), loai="+".join(sorted(loai)),
        lich=bool(s.get("adset_schedule"))))
json.dump(out, open(r"C:\Users\ADMIN\AppData\Local\Temp\claude\766680b8f295063b\{{ID_KET_NOI}}\scratchpad\toan_bo.json","w",encoding="utf-8"), ensure_ascii=False)
print("đã lưu", len(out))
