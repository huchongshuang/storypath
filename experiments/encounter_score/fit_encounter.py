# -*- coding: utf-8 -*-
"""Fit d0 (walking-distance decay) and tau (years of coexistence) of the encounter score on official co-mentions.
Logistic model: logit P(co-mention) = a + b * E(d0, tau) + c * prominence, profile likelihood over a (d0, tau) grid,
compared with the rule score, distance only and a free logistic model (AIC, repeated 5-fold CV), plus a pair bootstrap.
Run from this folder after features.py. Writes fit_rerun.json (fit.json holds the full run with bootstrap and model comparison)."""
import json, numpy as np, pandas as pd
from scipy.optimize import minimize
from scipy.stats import chi2
from sklearn.model_selection import RepeatedStratifiedKFold
from sklearn.metrics import roc_auc_score
df = pd.read_csv("pairs.csv"); df = df[df.corpus].reset_index(drop=True)
y = df.y.values; prom = df.prom.values
ovmed = df.ov.median(); df["ovi"] = df.ov.fillna(ovmed); df["ovmiss"] = df.ov.isna().astype(int)
def E(d0, tau, d=df.d.values, ov=df.ovi.values, S=df.S.values):
    return 1 - (1 - np.exp(-d / d0) * (1 - np.exp(-ov / tau))) * (1 - S)
def nll_logit(X, y):
    X = np.column_stack([np.ones(len(y))] + X)
    f = lambda be: np.sum(np.logaddexp(0, X @ be)) - y @ (X @ be) + 1e-4 * be[1:] @ be[1:]
    r = minimize(f, np.zeros(X.shape[1]), method="BFGS"); return r.fun, r.x
D0 = np.array([50, 75, 100, 150, 200, 250, 300, 400, 500, 600, 800, 1000, 1500, 2000, 3000])
TAU = np.array([5, 10, 20, 30, 50, 75, 100, 150, 200, 300, 1e9])
L = np.array([[nll_logit([E(d0, t), prom], y)[0] for t in TAU] for d0 in D0])
i, j = np.unravel_index(L.argmin(), L.shape); Lmin = L[i, j]
print("best d0", D0[i], "tau", TAU[j])
print("profile dNLL d0:", dict(zip(D0.tolist(), np.round(L.min(1) - Lmin, 2))))
print("profile dNLL tau:", dict(zip(TAU.tolist(), np.round(L.min(0) - Lmin, 2))), "| 95% cut (1 df):", round(chi2.ppf(.95, 1) / 2, 2))
json.dump(dict(d0=float(D0[i]), tau=float(TAU[j]), ovmed=float(ovmed), n=len(df), pos=int(y.sum()),
               used=dict(d0=400, tau=30)), open("fit_rerun.json", "w"), indent=1)
