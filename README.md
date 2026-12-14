# StoryPath

**Try it:** [Route planner](https://huchongshuang.github.io/storypath/) · [Knowledge graph](https://huchongshuang.github.io/storypath/storypath/kg/)
**How to use it:** [User guide (English)](docs/USER_GUIDE.md) · [使用说明（中文）](docs/USER_GUIDE.zh-CN.md)

Personalised heritage walking routes for Singapore's Chinatown and Kampong Gelam, built on a provenance-tracked heritage knowledge graph.

- **Route planner** (`storypath/index.html`): a free-text request is decomposed by an LLM into hard and soft constraints, sites are scored from the knowledge graph, and an orienteering-problem solver returns a timed walking itinerary, with a Pareto comparison against a score-only baseline.
- **Knowledge graph explorer** (`storypath/kg/index.html`): 220 nodes and 472 relationships from 20 sources (NHB / Roots.sg, URA and others), each relationship marked as source-stated, rule-derived or awaiting verification.

## Run locally

```bash
cd storypath
python -m http.server 8000
# open http://localhost:8000 (route planner) and http://localhost:8000/kg/ (graph)
```

Opening `index.html` directly from disk will not work, because the page loads `wp2.json`.

## Language model

See `storypath/deploy/README.md`. Three set-ups:

- a server-side proxy (Cloudflare Worker or Node) holding your key;
- visitors bring their own key;
- no model (keyword parser).

Never commit API keys.

## Repository layout

| Path | Contents |
|---|---|
| `storypath/` | static site: route planner, `wp2.json`, `config.js`, `kg/`, `deploy/` proxies |
| `data/` | knowledge graph: `nodes.csv`, `edges.csv`, `sources.csv`, `heritage_kg.json` |
| `scripts/` | build scripts: graph (`build_kg.py`), site profiles (`build_wp2.py`), graph relatedness (`build_rel.py`); geocodes and walking-distance matrix |

## Data notes

- Coordinates and walking distances: © OpenStreetMap contributors (ODbL); walking distances via OSRM's foot profile.
- Site descriptions are short summaries written for this project; see `data/sources.csv` for the original sources.
- Opening hours and visit durations are placeholders by site type and must be replaced with surveyed data before any public use or evaluation.

## Licence

Code: MIT (see `LICENSE`). Map-derived data (coordinates, walking distances) remain under ODbL © OpenStreetMap contributors; heritage information belongs to the cited sources.
