# Intercultural encounter score (contrast story style)

How strongly two sites of different communities show cultures meeting:

    score(a, b) = D(a, b) × [1 − (1 − exp(−d/d0) · (1 − exp(−ov/τ))) · (1 − S)]

- **D**: cultural distance, mean over ethnicity, religion, language and ancestral origin. Each facet is hierarchical: same leaf 0, same branch 0.5, different branch 1 (a generic tag against a leaf of its own branch 0.25). Attribute table in `features.py`.
- **d**: walking distance on the OSRM foot network (m).
- **ov**: years both sites have existed (start year to closure, or 2026). The median is used when a year is missing.
- **S**: shared practice, ICH element or event in the curated graph, 1 − 0.5^k.

**Calibration.** d0 and τ were fitted on official sources. A positive is a pair of sites named in the same paragraph or entry of an NHB, URA or Roots text (`comentions.tsv`, 13 sources). Candidates are same-precinct pairs of tagged sites that both appear in the scanned sources (462 pairs, 20 positives). The model is a logistic regression with E and a prominence control. Parameters come from profile likelihood (`fit_encounter.py`).

| Result | Value |
|---|---|
| τ (years of coexistence) | 30, bootstrap 95% interval 10 to 200; no time term rejected (LR = 13.0, p = 0.0003) |
| d0 (walking decay) | bounded below only: profile 95% d0 ≥ 250 m, flat above 500 m; 400 m used |
| AIC: rule score / distance only / this score / free logistic | 138.9 / 132.7 / 130.6 / 126.0 |
| CV AUC (5-fold × 20): same order | 0.73 / 0.82 / 0.83 / 0.86 |

**Limits.** Only 20 positives, mostly around Telok Ayer Street and South Bridge Road. Two PDF sources (S03, S04) were read through a fetch tool, not raw text. D is defined from the attribute table and is not calibrated; expert pairwise judgements could validate it.

Rebuild: `python features.py && python fit_encounter.py && python build_bridge_fit.py 400 30`
