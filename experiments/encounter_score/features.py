# -*- coding: utf-8 -*-
"""Features for the intercultural encounter score between two sites.
D   cultural distance: mean hierarchical distance over ethnicity, religion, language, origin (same leaf 0, same branch 0.5, other branch 1;
    a generic tag against a leaf of its own branch 0.25); for sites with several communities the most similar pair is used
d   walking distance (m), OSRM foot network
ov  years both sites have existed (start year to closure year or 2026); missing years flagged
S   shared practice / ICH element / event in the curated graph: 1 - 0.5^k for k shared nodes
prom prominence control: product of the two sites' significance
y   1 if an official source names both sites in the same paragraph or entry"""
import json, collections, itertools, numpy as np, pandas as pd
ROOT = "../.."
W = json.load(open(f"{ROOT}/storypath/wp2.json")); kg = json.load(open(f"{ROOT}/data/heritage_kg.json"))
N = {n["id"]: n for n in kg["nodes"]}; adj = collections.defaultdict(set)
for e in kg["edges"]: adj[e["source"]].add(e["target"]); adj[e["target"]].add(e["source"])
# community attributes: (branch, leaf) per facet; leaf None = generic
A = {  # ethnicity, religion, language, origin
 "CM_HOKKIEN":   [("Chinese","Hokkien"), ("ChineseReligion",None), ("Sinitic","Hokkien"), ("SouthChina","Fujian")],
 "CM_TEOCHEW":   [("Chinese","Teochew"), ("ChineseReligion",None), ("Sinitic","Teochew"), ("SouthChina","Guangdong-Chaozhou")],
 "CM_CANTONESE": [("Chinese","Cantonese"), ("ChineseReligion",None), ("Sinitic","Cantonese"), ("SouthChina","Guangdong-PearlRiver")],
 "CM_HAKKA":     [("Chinese","Hakka"), ("ChineseReligion",None), ("Sinitic","Hakka"), ("SouthChina","Guangdong-Jiaying")],
 "CM_CHMETH":    [("Chinese",None), ("Christianity","Methodist"), ("Sinitic",None), ("SouthChina",None)],
 "CM_KGCHINESE": [("Chinese","Hokkien"), ("ChineseReligion",None), ("Sinitic","Hokkien"), ("SouthChina","Fujian")],
 "CM_ROYAL":     [("MalayWorld","Malay"), ("Islam",None), ("Austronesian","Malay"), ("MalayArchipelago","Johor-Riau")],
 "CM_JAVANESE":  [("MalayWorld","Javanese"), ("Islam",None), ("Austronesian","Javanese"), ("MalayArchipelago","Java")],
 "CM_SUMATRAN":  [("MalayWorld","Minangkabau"), ("Islam",None), ("Austronesian","Minangkabau"), ("MalayArchipelago","Sumatra")],
 "CM_BAWEANESE": [("MalayWorld","Boyanese"), ("Islam",None), ("Austronesian","Bawean"), ("MalayArchipelago","Bawean")],
 "CM_BANJARESE": [("MalayWorld","Banjarese"), ("Islam",None), ("Austronesian","Banjar"), ("MalayArchipelago","Kalimantan")],
 "CM_HINDU":     [("Indian","Tamil"), ("Hinduism",None), ("Dravidian","Tamil"), ("SouthIndia","TamilNadu")],
 "CM_CHULIA":    [("Indian","Tamil"), ("Islam",None), ("Dravidian","Tamil"), ("SouthIndia","Coromandel")],
 "CM_KGINDIAN":  [("Indian","Tamil"), ("Islam",None), ("Dravidian","Tamil"), ("SouthIndia",None)],
 "CM_ARAB":      [("Arab","Hadhrami"), ("Islam",None), ("Semitic","Arabic"), ("Arabia","Hadhramaut")],
 "GEN_CHINESE":  [("Chinese",None), ("ChineseReligion",None), ("Sinitic",None), ("SouthChina",None)],
 "GEN_MALAY":    [("MalayWorld",None), ("Islam",None), ("Austronesian",None), ("MalayArchipelago",None)],
 "GEN_INDMUS":   [("Indian",None), ("Islam",None), ("Dravidian",None), ("SouthIndia",None)],
 "GEN_INDHIN":   [("Indian",None), ("Hinduism",None), ("Dravidian",None), ("SouthIndia",None)],
}
def facet_d(x, y):
    if x[0] != y[0]: return 1.0
    if x[1] is None and y[1] is None: return 0.0
    if x[1] is None or y[1] is None: return 0.25
    return 0.0 if x[1] == y[1] else 0.5
def comm_d(a, b, w=(1, 1, 1, 1)): return sum(wi * facet_d(x, y) for wi, x, y in zip(w, A[a], A[b])) / sum(w)
ix = {d: i for i, d in enumerate(W["dims"])}
def comms(p):
    c = [m for m in adj[p["id"]] if m in A]
    if c: return c
    v = p["v"]; g = []
    if v[ix["chinese"]] >= .5: g.append("GEN_CHINESE")
    if v[ix["malay"]] >= .5: g.append("GEN_MALAY")
    if v[ix["indian"]] >= .5: g.append("GEN_INDMUS" if v[ix["muslim"]] >= .5 else "GEN_INDHIN")
    return g
P = {p["id"]: p for p in W["pois"]}; C = {k: comms(p) for k, p in P.items()}
wk = W["walk"]; wid = {k: i for i, k in enumerate(wk["ids"])}; M = len(wk["ids"])
def walk_m(a, b): i, j = wid[a], wid[b]; return int(wk["m"][(i * M + j) * 2:(i * M + j) * 2 + 2], 36) * wk["unit"]
def span(k):
    n = N[k]; s = n["year_start"]
    if not str(s).isdigit(): return None
    e = 2026
    if (P[k]["lost"] or P[k]["label"].startswith("Former")) and str(n["year_end"]).isdigit() and int(n["year_end"]) > int(s) + 10: e = int(n["year_end"])
    return int(s), e
SEMT = ("Practice", "ICHElement", "Event")
sem = {k: {m for m in adj[k] if N[m]["type"] in SEMT} for k in P}
# co-mentions
cm = pd.read_csv(f"comentions.tsv", sep="\t")
pos = collections.defaultdict(set)
for _, r in cm.iterrows():
    for a, b in itertools.combinations(sorted(r["ids"].split(",")), 2): pos[(a, b)].add(r["source"])
SCANNED = {"S02", "S03", "S04", "S05", "S06", "S09", "S11", "S12", "S13", "S17", "S18", "S19", "S20"}
def in_corpus(k): return bool(set(P[k]["src"].split(";")) & SCANNED)
rows = []
for a, b in itertools.combinations(sorted(P), 2):
    if P[a]["precinct"] != P[b]["precinct"] or not C[a] or not C[b]: continue
    D = min(comm_d(x, y) for x in C[a] for y in C[b])
    if D <= 0: continue
    sa, sb = span(a), span(b)
    ov = None if (sa is None or sb is None) else max(0, min(sa[1], sb[1]) - max(sa[0], sb[0]))
    k = len(sem[a] & sem[b])
    rows.append(dict(a=a, b=b, precinct=P[a]["precinct"], D=round(D, 4), d=walk_m(a, b), ov=ov, k=k, S=1 - .5 ** k,
                     prom=P[a]["sig"] * P[b]["sig"], corpus=in_corpus(a) and in_corpus(b),
                     y=int((a, b) in pos), src=";".join(sorted(pos.get((a, b), []))),
                     same_branch=int(all(A[x][0][0] == A[y][0][0] for x in C[a] for y in C[b]))))
df = pd.DataFrame(rows)
df.to_csv(f"pairs.csv", index=False)
print(df.shape, "positives", df.y.sum(), "in corpus", df.corpus.sum(), "pos in corpus", df[df.corpus].y.sum(), "missing ov", df.ov.isna().sum())
print(df[df.y == 1][["a", "b", "D", "d", "ov", "k", "src"]].to_string())
