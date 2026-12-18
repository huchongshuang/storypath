# -*- coding: utf-8 -*-
"""Cross-cultural 'bridge' relation for the contrast story style (WP2).
cult[poi]  : cultural groups of a site (Chinese, Malay, Indian Hindu, Indian Muslim, Arab), from Community edges, else from the profile vector
bridge     : for two sites of different groups, how strongly they show cultures meeting:
             same street 1.0 | <=250 m walk 0.7 | shared faith or practice across groups 0.8 | shared event 0.5 | <=500 m walk 0.4
             hawker centres (shared tables) pair with any tagged site within 500 m at 0.5
Writes cult, shared and bridge{ids,m,why} into site3/wp2.json."""
import json, collections, numpy as np
kg = json.load(open("../data/heritage_kg.json"))
W = json.load(open("../storypath/wp2.json"))
N = {n["id"]: n for n in kg["nodes"]}
adj = collections.defaultdict(list)
for e in kg["edges"]:
    adj[e["source"]].append(e["target"]); adj[e["target"]].append(e["source"])
CM = {"CM_HOKKIEN": "Chinese", "CM_TEOCHEW": "Chinese", "CM_CANTONESE": "Chinese", "CM_HAKKA": "Chinese", "CM_CHMETH": "Chinese",
      "CM_KGCHINESE": "Chinese", "CM_ROYAL": "Malay", "CM_JAVANESE": "Malay", "CM_SUMATRAN": "Malay", "CM_BAWEANESE": "Malay",
      "CM_BANJARESE": "Malay", "CM_HINDU": "Indian Hindu", "CM_CHULIA": "Indian Muslim", "CM_KGINDIAN": "Indian Muslim", "CM_ARAB": "Arab"}
DIM = W["dims"]; ix = {d: i for i, d in enumerate(DIM)}
SHARED = {"CT_CCFC", "CT_MAXWELL", "KG_GMFC"}
pois = W["pois"]; ids = [p["id"] for p in pois]; n = len(ids)
cult = {}
for p in pois:
    g = {CM[m] for m in adj[p["id"]] if m in CM}
    if not g:
        v = p["v"]
        if v[ix["chinese"]] >= .5: g.add("Chinese")
        if v[ix["malay"]] >= .5: g.add("Malay")
        if v[ix["indian"]] >= .5: g.add("Indian Muslim" if v[ix["muslim"]] >= .5 else "Indian Hindu")
    cult[p["id"]] = sorted(g)
# walking metres
wk = W["walk"]; wid = {k: i for i, k in enumerate(wk["ids"])}; M = len(wk["ids"])
def walk_m(a, b):
    i, j = wid.get(a), wid.get(b)
    if i is None or j is None: return 1e9
    return int(wk["m"][(i * M + j) * 2:(i * M + j) * 2 + 2], 36) * wk.get("unit", 10)
street = {p["id"]: [m for m in adj[p["id"]] if N[m]["type"] == "Street"] for p in pois}
SEM_T = ("Practice", "ICHElement")
sem = {p["id"]: {m for m in adj[p["id"]] if N[m]["type"] in SEM_T} for p in pois}
evs = {p["id"]: {m for m in adj[p["id"]] if N[m]["type"] == "Event"} for p in pois}
B = np.zeros((n, n)); why = {}
for i, a in enumerate(ids):
    for j in range(i + 1, n):
        b = ids[j]; ga, gb = set(cult[a]), set(cult[b])
        d = walk_m(a, b); cand = []
        sa, sb = a in SHARED, b in SHARED
        if (sa and gb) or (sb and ga):
            if d <= 500: cand.append((.5, f"a shared table: the hawker centre and a {('/'.join(sorted(gb or ga)))} site {d} m apart"))
        elif ga and gb and not (ga & gb):
            pair = f"{'/'.join(sorted(ga))} and {'/'.join(sorted(gb))}"
            st = set(street[a]) & set(street[b])
            if st: cand.append((1.0, f"{pair} side by side on {N[sorted(st)[0]]['label']}"))
            if d <= 250: cand.append((.7, f"{pair} neighbours, {d} m apart"))
            elif d <= 500: cand.append((.4, f"{pair} within {d} m"))
            sp = sem[a] & sem[b]
            if sp: cand.append((.8, f"{pair} sharing {N[sorted(sp)[0]]['label'].lower()}"))
            ev = evs[a] & evs[b]
            if ev: cand.append((.5, f"{pair} both shaped by {N[sorted(ev)[0]]['label']}"))
        if cand:
            s, t = max(cand); B[i, j] = B[j, i] = s; why[f"{a}|{b}"] = t
W["cult"] = cult; W["shared"] = sorted(SHARED)
W["bridge"] = {"ids": ids, "m": "".join(np.base_repr(int(round(x * 1295)), 36).rjust(2, "0") for x in B.flatten()), "why": why,
               "method": "cross-group pairs: same street 1.0, shared practice/faith 0.8, <=250 m 0.7, shared event 0.5, <=500 m 0.4, hawker centre <=500 m 0.5"}
json.dump(W, open("../storypath/wp2.json", "w"), ensure_ascii=False, separators=(",", ":"))
cnt = collections.Counter(g for v in cult.values() for g in v)
print("groups:", dict(cnt), "untagged:", sum(1 for v in cult.values() if not v), "bridge pairs:", len(why))
for k in list(why)[:12]: print(k, why[k])
