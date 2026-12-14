# -*- coding: utf-8 -*-
"""StoryPath AI - WP2 data layer: POI candidates with
 - coordinates (OSM Nominatim geocode of curated addresses)
 - 12-d heritage profile vector derived from the WP1 knowledge graph
 - significance score, visit duration, assumed opening hours
 - pairwise semantic relatedness (shared KG neighbours) for route coherence
"""
import json, math, re
from collections import defaultdict

kg = json.load(open("../data/heritage_kg.json"))
geo = json.load(open("geo.json"))
N = {n["id"]: n for n in kg["nodes"]}
adj = defaultdict(list)
for e in kg["edges"]:
    adj[e["source"]].append((e["target"], e)); adj[e["target"]].append((e["source"], e))

DIMS = ["history","architecture","religion","food","crafts","performing","clan","migration","chinese","malay","indian","muslim"]
DIMZH = ["History","Architecture","Religion","Food","Crafts & trades","Performing arts","Clans & community","Migration & origins","Chinese culture","Malay culture","Indian culture","Muslim culture"]

# KG neighbour -> dimension contributions (weights)
NB = {
 "ICH_OPERA":{"performing":1,"chinese":.6}, "ICH_HAWKER":{"food":1}, "ICH_SONGKOK":{"crafts":.8,"malay":.8,"muslim":.5},
 "ICH_KEBAYA":{"crafts":.9,"malay":.6}, "ICH_BAJU":{"crafts":.8,"malay":.8},
 "PX_CLAN":{"clan":1,"chinese":.5,"migration":.4}, "PX_TCM":{"history":.4,"chinese":.6}, "PX_RICKSHAW":{"history":.7},
 "PX_WATERCART":{"history":.6}, "PX_HINDU":{"religion":1,"indian":1}, "PX_ISLAMIC":{"religion":1,"muslim":1},
 "PX_HAJJ":{"muslim":.9,"crafts":.3}, "PX_BLACKSMITH":{"crafts":.9,"history":.4}, "PX_COPPER":{"crafts":.9},
 "PX_GEM":{"crafts":.8}, "PX_ATTAR":{"crafts":1,"muslim":.4}, "PX_BATIK":{"crafts":1,"malay":.5},
 "PX_JAVAARTS":{"performing":1,"malay":.6}, "PX_KERONCONG":{"performing":.9,"malay":.6}, "PX_PRINT":{"history":.6,"malay":.7},
 "PX_NASIPADANG":{"food":1,"malay":.7,"migration":.4}, "PX_BIRYANI":{"food":1,"indian":.6,"muslim":.6},
 "CM_HOKKIEN":{"chinese":1}, "CM_TEOCHEW":{"chinese":1}, "CM_CANTONESE":{"chinese":1}, "CM_HAKKA":{"chinese":1}, "CM_CHMETH":{"chinese":.8,"religion":.4},
 "CM_CHULIA":{"indian":1,"muslim":1}, "CM_HINDU":{"indian":1,"religion":.5}, "CM_ROYAL":{"malay":1,"history":.6,"muslim":.5},
 "CM_JAVANESE":{"malay":.8,"migration":.6}, "CM_SUMATRAN":{"malay":.8,"migration":.6}, "CM_ARAB":{"muslim":.9,"migration":.5},
 "CM_KGCHINESE":{"chinese":.8}, "CM_KGINDIAN":{"indian":.9},
 "EV_WWII":{"history":.8}, "EV_HAWKERRESETTLE":{"history":.4,"food":.3}, "DS_NM":{"architecture":.8,"history":.5},
}
SUB = {  # subtype -> base vector, visit minutes, hours profile
 "religious site":({"religion":1,"architecture":.6},20,"worship"), "clan association":({"clan":1,"chinese":.7,"migration":.6},8,"exterior"),
 "club":({"clan":.8,"chinese":.6,"history":.3},8,"exterior"), "music association":({"performing":.8,"clan":.6,"chinese":.6},8,"exterior"),
 "civic building":({"architecture":.8,"history":.6},8,"exterior"), "burial ground":({"history":.7,"clan":.6,"chinese":.5},10,"exterior"),
 "theatre":({"performing":.9,"architecture":.5,"history":.4},10,"exterior"), "medical institution":({"history":.6,"architecture":.6},10,"exterior"),
 "park":({"history":.2},10,"park"), "hawker centre":({"food":1},40,"hawker"), "museum":({"history":1,"architecture":.4},60,"museum"),
 "palace / museum":({"history":1,"architecture":.9,"malay":1},60,"museum"), "residence":({"architecture":.7,"history":.5,"malay":.5},10,"exterior"),
 "lodging house (lost)":({"history":.8,"migration":.6},5,"exterior"), "shophouse row":({"architecture":1},8,"exterior"), "shophouse":({"architecture":.9},5,"exterior"),
 "community centre":({"clan":.4},5,"exterior"), "school (former)":({"architecture":.7,"history":.6,"chinese":.6},8,"exterior"),
 "trade association":({"crafts":.5,"history":.3},5,"exterior"), "school":({"history":.7,"muslim":.8,"architecture":.4},8,"exterior"),
 "printing press":({"history":.7},5,"exterior"), "restaurant":({"food":1},45,"meal"), "market (lost)":({"history":.8,"food":.3},5,"exterior"),
 "mosque (lost)":({"history":.8,"religion":.4,"muslim":.6},5,"exterior"), "modernist building":({"architecture":1},10,"exterior"), "shop":({"crafts":.8},15,"shop"),
}
BIZ = {"food & drink":({"food":1},40,"meal"), "pilgrimage necessities":({"crafts":.5,"muslim":.8},15,"shop")}
HOURS = {"worship":(7*60,21*60),"exterior":(0,24*60),"park":(0,24*60),"hawker":(8*60,21*60),"museum":(10*60,18*60),
         "meal":(11*60,22*60),"shop":(10*60,19*60)}

def year_hist(y):
    if not str(y).isdigit(): return 0
    y=int(y); return max(0,min(1,(1960-y)/120))

pois = []
for nid,(lat,lon,*_) in geo.items():
    n = N[nid]; v = defaultdict(float)
    if n["type"]=="HeritageBusiness":
        base,dur,hp = BIZ.get(n["subtype"],({"crafts":.9},15,"shop"))
    else:
        base,dur,hp = SUB.get(n["subtype"],({"history":.5},10,"exterior"))
    for k,w in base.items(): v[k]=max(v[k],w)
    v["history"] = max(v["history"], year_hist(n["year_start"]))
    if n["precinct"]=="Kampong Gelam" and n["type"]=="HeritageBusiness": v["malay"]=max(v["malay"],.3)
    reasons = []
    for m,e in adj[nid]:
        if m in NB:
            for k,w in NB[m].items(): v[k]=max(v[k], w*(0.85 if e["provenance"]!="source" else 1))
            reasons.append(m)
        if e["relation"]=="ANCESTRAL_ORIGIN": v["migration"]=max(v["migration"],.9)
    if n["precinct"]=="Kampong Gelam" and "PX_ISLAMIC" in reasons: v["malay"]=max(v["malay"],.6)
    nm = any(m=="DS_NM" for m,_ in adj[nid])
    trails = sum(1 for m,_ in adj[nid] if N[m]["type"]=="Trail")
    lost = "lost" in n["subtype"]
    sig = .3 + (.35 if nm else 0) + .08*trails + .25*year_hist(n["year_start"]) + min(.15, n["betweenness"]*4)
    sig = round(min(1, sig*(0.6 if lost else 1)),3)
    o,c = HOURS[hp]
    # neighbours used for coherence & explanation (exclude scaffolding)
    sem = sorted({m for m,_ in adj[nid] if N[m]["type"] in ("Community","Practice","ICHElement","OriginPlace","Person","Event","HistoricalPlaceName")})
    pois.append(dict(id=nid,label=n["label"],type=n["type"],sub=n["subtype"],precinct=n["precinct"],addr=n["address"],
        year=n["year_start"],lat=round(lat,6),lon=round(lon,6),v=[round(v[d],2) for d in DIMS],sig=sig,dur=dur,
        open=o,close=c,hours=hp,nm=nm,lost=lost,desc=n["description"],src=n["sources"],sem=sem))

# pairwise relatedness: weighted Jaccard on semantic neighbours, + 2-hop via shared community/origin
rel = {}
semsets = {p["id"]:set(p["sem"]) for p in pois}
for i,a in enumerate(pois):
    for b in pois[i+1:]:
        A,B = semsets[a["id"]],semsets[b["id"]]
        if not A or not B: continue
        inter = A&B
        if inter:
            r = round(len(inter)/len(A|B),3)
            rel[f'{a["id"]}|{b["id"]}'] = [r, sorted(inter)]
labels = {k:N[k]["label"] for p in pois for k in p["sem"]}
out = dict(dims=DIMS, dimzh=DIMZH, pois=pois, rel=rel, labels=labels,
           sources={s["id"]:[s["title"],s["url"]] for s in kg["sources"]})
pts=json.load(open("pts.json"))
out["walk"]={"ids":[p[0] for p in pts],"m":open("walk_matrix.txt").read().strip(),"unit":10,
  "source":"OSRM foot profile via routing.openstreetmap.de (OSM data); network walking distance, metres/10, base-36 pairs, row-major"}
json.dump(out, open("../storypath/wp2.json","w"), ensure_ascii=False, separators=(",",":"))
print(len(pois), "pois;", len(rel), "related pairs")
for p in sorted(pois,key=lambda p:-p["sig"])[:8]: print(p["sig"],p["label"],p["v"])
