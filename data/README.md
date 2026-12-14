# StoryPath AI – WP1.1 Heritage Data Collection (v0.1, 2026-12-09)

Case studies: **Chinatown** and **Kampong Gelam**, Singapore.
220 nodes · 472 edges · 20 cited sources.

## Files
| File | Contents |
|---|---|
| `nodes.csv` | id, label, type, subtype, heritage_class (tangible/intangible), precinct, address, year_start, year_end, description, sources, degree, betweenness |
| `edges.csv` | source, target, relation, provenance, sources, rule, note, confidence |
| `sources.csv` | source_id, title, url, publisher, source_type |
| `heritage_kg.json` | everything above in one file (for Neo4j / networkx / RDF conversion) |
| `build_kg.py` | the reproducible build script (curated records + derivation rules + analysis) |

## Node types
Precinct, SubDistrict, Street, HistoricalPlaceName, Place, HeritageBusiness, Community, OriginPlace, Person, ICHElement (NHB ICH inventory), Practice (documented trade/custom not separately inventoried), Designation, Trail, Period, Event.

## Provenance (WP1.1 requirement: separate source-supported from computational relations)
- `source` (377): stated in the cited source(s).
- `derived` (90): produced by a documented rule, with a confidence score:
  - R1 ancestral origin → dialect group; R2 trade category → practice; R3 cuisine/name → origin community;
  - R4 Malay attire → Malay community; R5 year → period bin; R6 shared region (Tamil Nadu); R7 mosque/dargah → Islamic practice.
- `background` (5): domain knowledge still to be checked against a citation (e.g. Al-Abrar Mosque ↔ Chulia; Siong Leng ↔ Nanyin).

## Known gaps / next steps
1. Geocode addresses (OneMap API) → coordinates and travel-time matrix for the WP2 OP model.
2. Fill year/address for the 45 Kampong Gelam heritage businesses from their individual Roots.sg pages (38 places/businesses still lack an address).
3. Add the SG Heritage Business Registry (Chinatown), festivals (Chinese New Year, Hari Raya bazaar), Roots.sg collection objects and National Archives oral histories.
4. Get the `derived` and `background` edges reviewed by an expert (WP3.2).
5. Map the schema to CIDOC-CRM / schema.org for RDF export.
