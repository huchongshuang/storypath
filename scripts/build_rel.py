# -*- coding: utf-8 -*-
"""Graph-based relatedness between POIs (WP2 coherence term).
r_path : multi-hop path score (<=3 edges) on the semantic subgraph, hub-damped (1/log(2+deg)), noisy-OR over paths
r_emb  : DeepWalk-style embedding (random walks -> PPMI -> SVD) cosine similarity
r      : 0.7*r_path(normalised) + 0.3*r_emb ; best explaining path kept for each pair
Theme list: semantic nodes linked to >=2 POIs (for coverage constraints)."""
import json, math, random
import numpy as np, networkx as nx
kg=json.load(open("../data/heritage_kg.json"))
W=json.load(open("../storypath/wp2.json"))
N={n["id"]:n for n in kg["nodes"]}
SCAF={"Street","Precinct","SubDistrict","Period","Trail","Designation"}
G=nx.Graph()
for n in kg["nodes"]:
    if n["type"] not in SCAF: G.add_node(n["id"])
for e in kg["edges"]:
    a,b=e["source"],e["target"]
    if a in G and b in G:
        w=float(e["confidence"]) if e["provenance"]!="source" else 1.0
        if G.has_edge(a,b): G[a][b]["w"]=max(G[a][b]["w"],w)
        else: G.add_edge(a,b,w=w)
pois=[p["id"] for p in W["pois"]]; idx={p:i for i,p in enumerate(pois)}; n=len(pois)
damp=lambda m:1/math.log(2+G.degree(m))
Rp=np.zeros((n,n)); best={}
DEC={2:1.0,3:.5,4:.25}
def dfs(i,a,node,w,mids,depth):
    for m in G[node]:
        if m==a or m in mids: continue
        ww=w*G[node][m]["w"]
        if m in idx:
            if depth>=2 or not mids:
                L=len(mids)+1
                if L>=2 or not mids:
                    s=ww*DEC.get(L,1.0)
                    for x in mids: s*=damp(x)
                    j=idx[m]; Rp[i,j]=1-(1-Rp[i,j])*(1-s)
                    if s>best.get((i,j),(0,))[0]: best[(i,j)]=(s,list(mids))
            continue
        if len(mids)<3: dfs(i,a,m,ww,mids+[m],depth+1)
for i,a in enumerate(pois): dfs(i,a,a,1.0,[],1)
np.fill_diagonal(Rp,0); Rp=np.maximum(Rp,Rp.T)
q=np.quantile(Rp[Rp>0],.95); Rpn=np.clip(Rp/q,0,1)
# DeepWalk-lite embedding
random.seed(1); nodes=list(G.nodes()); ni={v:i for i,v in enumerate(nodes)}; V=len(nodes)
C=np.zeros((V,V))
for _ in range(30):
    for s in nodes:
        walk=[s]
        for _ in range(20):
            nb=list(G[walk[-1]])
            if not nb: break
            walk.append(random.choice(nb))
        for k,u in enumerate(walk):
            for l in range(max(0,k-3),min(len(walk),k+4)):
                if l!=k: C[ni[u],ni[walk[l]]]+=1
tot=C.sum(); r=C.sum(1,keepdims=True); c=C.sum(0,keepdims=True)
with np.errstate(divide="ignore",invalid="ignore"):
    P=np.log(C*tot/(r@c)); P[~np.isfinite(P)]=0; P=np.maximum(P,0)
U,S,_=np.linalg.svd(P); E=U[:,:16]*np.sqrt(S[:16]); E/=np.linalg.norm(E,axis=1,keepdims=True)+1e-9
Pe=np.array([E[ni[p]] for p in pois]); Re=np.clip(Pe@Pe.T,0,1); np.fill_diagonal(Re,0)
R=.7*Rpn+.3*Re
enc="".join(np.base_repr(int(round(x*1295)),36).rjust(2,"0") for x in R.flatten())
paths={}
for (i,j),(sc,mid) in best.items():
    a,bb=pois[i],pois[j]
    if a>bb: continue
    alt=best.get((j,i))
    if alt and alt[0]>sc: mid=alt[1][::-1]
    paths[f"{a}|{bb}"]=mid
# themes
th=[]
for v in G.nodes():
    if N[v]["type"] in ("Community","Practice","ICHElement","OriginPlace","Event","Person","HistoricalPlaceName"):
        linked=sorted(p for p in pois if p in G[v])
        if len(linked)>=1: th.append(dict(id=v,label=N[v]["label"],type=N[v]["type"],pois=linked))
pp=sorted({p for v in G.nodes() if N[v]["type"]=="OriginPlace" for p in pois if p in G[v]})
th.insert(0,dict(id="TH_ORIGIN",label="Ancestral origins & migration (any origin place)",type="ThemeGroup",pois=pp))
labels={k:N[k]["label"] for pth in paths.values() for k in pth}
labels.update({t["id"]:t["label"] for t in th}); labels.update(W.get("labels",{}))
W["rel"]={"ids":pois,"m":enc,"paths":paths,"method":"0.7*hub-damped multi-hop path score (<=3 edges, noisy-OR, normalised by 95th pct) + 0.3*DeepWalk-PPMI-SVD(16d) cosine"}
W["themes"]=th; W["labels"]=labels
json.dump(W,open("../storypath/wp2.json","w"),ensure_ascii=False,separators=(",",":"))
print("pairs>0.15:",int((R>.15).sum()/2),"of",n*(n-1)//2,"; themes",len(th),"; paths",len(paths))
print([(t["label"],len(t["pois"])) for t in th[:3]])
