# -*- coding: utf-8 -*-
"""Intercultural encounter score for the contrast story style, with parameters fitted on official co-mentions (enc/fit.json).
bridge(a,b) = D(a,b) * [1 - (1 - exp(-d/d0) * (1 - exp(-ov/tau))) * (1 - S)]
D  cultural distance over ethnicity, religion, language, origin (enc/features.py)
d  walking distance (m); ov years both sites existed (median used where a year is missing); S shared practice/ICH/event (1 - 0.5^k)
Usage: python build_bridge_fit.py [d0] [tau] [out_json]"""
import sys, json, itertools, numpy as np
sys.argv += [None] * 3
exec(open("features.py").read().split("# co-mentions")[0])   # A, comm_d, C, P, N, sem, span, walk_m
fit = json.load(open("fit.json"))
d0 = float(sys.argv[1] or fit["d0"]); tau = float(sys.argv[2] or fit["tau"]); out = sys.argv[3] or "../../storypath/wp2.json"
FAC = ["ethnicity", "religion", "language", "origin"]
PRETTY = {"SouthChina": "southern China", "Sinitic": "Chinese languages", "MalayWorld": "the Malay world", "Austronesian": "Austronesian languages", "MalayArchipelago": "the Malay Archipelago", "SouthIndia": "South India", "Dravidian": "Dravidian languages", "Indian": "Indian", "Chinese": "Chinese", "Islam": "Islam", "Christianity": "Christianity", "ChineseReligion": "Chinese religion", "Hinduism": "Hinduism", "Arab": "Arab", "Arabia": "Arabia", "Semitic": "Semitic languages"}
LBL = {"CM_HOKKIEN": "Hokkien", "CM_TEOCHEW": "Teochew", "CM_CANTONESE": "Cantonese", "CM_HAKKA": "Hakka", "CM_CHMETH": "Chinese Methodist",
       "CM_KGCHINESE": "Hokkien", "CM_ROYAL": "Malay royal", "CM_JAVANESE": "Javanese", "CM_SUMATRAN": "Minangkabau", "CM_BAWEANESE": "Boyanese",
       "CM_BANJARESE": "Banjarese", "CM_HINDU": "Tamil Hindu", "CM_CHULIA": "Chulia (Tamil Muslim)", "CM_KGINDIAN": "Indian Muslim",
       "CM_ARAB": "Hadhrami Arab", "GEN_CHINESE": "Chinese", "GEN_MALAY": "Malay", "GEN_INDMUS": "Indian Muslim", "GEN_INDHIN": "Indian Hindu"}
ids = [p["id"] for p in W["pois"]]; n = len(ids); B = np.zeros((n, n)); why = {}
for i, j in itertools.combinations(range(n), 2):
    a, b = ids[i], ids[j]
    if not C[a] or not C[b]: continue
    x, y = min(((x, y) for x in C[a] for y in C[b]), key=lambda t: comm_d(*t))
    D = comm_d(x, y)
    if D <= 0: continue
    d = walk_m(a, b); sa, sb = span(a), span(b)
    ov = fit["ovmed"] if (sa is None or sb is None) else max(0, min(sa[1], sb[1]) - max(sa[0], sb[0]))
    sh = sem[a] & sem[b]; S = 1 - .5 ** len(sh)
    e = 1 - (1 - np.exp(-d / d0) * (1 - np.exp(-ov / tau))) * (1 - S)
    v = D * e
    if v < .02: continue
    B[i, j] = B[j, i] = v
    diff = [(f if p[0] != q[0] else ("dialect group" if f == "ethnicity" else f"{f} (within {PRETTY.get(p[0], p[0])})")) for f, p, q in zip(FAC, A[x], A[y]) if facet_d(p, q) > 0]
    t = f"{LBL[x]} and {LBL[y]} (differ in {', '.join(diff)}): {d} m apart"
    t += f", side by side for about {int(ov)} years" if (sa and sb and ov > 0) else ""
    if sh: t += f", both linked to {N[sorted(sh)[0]]['label']}"
    why[f"{a}|{b}"] = t
W["bridge"] = {"ids": ids, "m": "".join(np.base_repr(int(round(min(1, x) * 1295)), 36).rjust(2, "0") for x in B.flatten()), "why": why,
               "method": f"intercultural encounter score D x noisyOR(exp(-d/{d0:g}) x (1-exp(-ov/{tau:g})), S); d0 and tau fitted on official co-mentions"}
json.dump(W, open(out, "w"), ensure_ascii=False, separators=(",", ":"))
iu = np.triu_indices(n, 1); print(f"d0={d0:g} tau={tau:g} pairs>0.10:", int((B[iu] > .1).sum()), "max", round(B.max(), 3))
