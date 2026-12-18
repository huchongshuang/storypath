# StoryPath user guide

[中文版](USER_GUIDE.zh-CN.md)

StoryPath plans heritage walks through Singapore's **Chinatown** and **Kampong Gelam**. You say what you'd like to see; it picks sites from a heritage knowledge graph and builds a timed walking route on a map.

- **Route planner:** https://huchongshuang.github.io/storypath/
- **Knowledge graph explorer:** https://huchongshuang.github.io/storypath/storypath/kg/

It runs in any modern browser on a computer or phone. Nothing to install, no account needed.

> StoryPath is a research prototype. Opening hours and visit lengths are estimates, so check them before you go.

---

## 1. Plan a route

1. Open the route planner.
2. In **What would you like to see?**, describe your visit in your own words. You can write in any language. Useful details:
   - how much time you have, and when you start ("three hours this afternoon", "from 10am");
   - where you start or end (an MRT station such as Chinatown, Telok Ayer, Maxwell, Outram Park, Bugis or Nicoll Highway);
   - what interests you (clan associations, mosques, temples, food, crafts, architecture, Chinese opera, Malay culture…);
   - anything that limits you (walking slowly, not too much walking, a meal on the way, places to skip).
3. Choose a **Story style**:
   - **Follow one community in depth**: consecutive stops share a community, an ancestral origin or a tradition, for example a walk through Cantonese clan halls and opera venues.
   - **Contrast cultures side by side**: consecutive stops belong to different communities that lived next to each other or met, for example a Hokkien temple, an Indian-Muslim shrine and a Hindu temple on neighbouring streets. The route also tries to cover as many cultures as it can.
   - **Decide from my request** (default): StoryPath picks the style from your words. Words such as "multicultural", "diversity" or "different cultures" choose the contrast style.
4. Or click one of the **Try:** examples.
5. Press **Plan route**. It takes a few seconds.

Example: *"Half a day with my elderly parents, who walk slowly. They like mosques and Malay culture. Start from Bugis MRT, and keep the walking short."*

## 2. Read the result

**Left panel**

- **Summary:** start and end time, walking distance, how well the route matches your interests, and how well consecutive stops connect as a story ("coherence").
- **Itinerary:** each stop with its arrival time, type, visit length and why it was chosen. Grey lines between stops show the walk (minutes and metres).
- **Details** under a stop: a short description, its score, how it links to the previous stop in the knowledge graph, its address and coordinates, a map link, and the sources.
- Click a stop to jump to it on the map.

**Map**

- The blue line follows real walking paths.
- Numbered pins are your stops; grey dots are other heritage sites. Hover over any dot to see its name.
- Click a pin for its time, address, coordinates and links to OpenStreetMap or Google Maps.

**Write a narrative for this route** (bottom left) asks an AI model to write a short walking-tour text using only facts from the route. This needs an AI model to be connected; see section 5.

## 3. Change the plan

Open the **Constraints** tab. It shows what StoryPath understood from your request:

- **Hard constraints** must hold: time, start and end, precincts, walking speed and limit, maximum stops, meal, themes, story chain.
- **Preferences** are sliders for each interest (history, religion, food, crafts…), plus coherence, variety and pace.

Edit anything and press **Re-optimise**.

Tips:
- If the route ends early, raise **Max walking (km)** or **Max stops**.
- To cover both precincts, tick both and **A stop in each precinct**. They are about 3 km apart (roughly 40 minutes on foot).
- **Themes** (for example "Hawker Culture" or "Cantonese community") ask the route to include at least one site linked to each theme.
- **Story chain** asks every next stop to be linked to the previous one in the knowledge graph.
- **Story style** (under Preferences) switches between following one community and contrasting cultures. In the contrast style, each stop's details name its culture and how it relates to the previous stop, for example "Indian Hindu and Indian Muslim side by side on South Bridge Road".

## 4. Compare tab

StoryPath re-plans your request several ways and plots them:

- the **baseline**, which uses only each site's own score;
- versions that put more and more weight on how well the stops connect.

Click a point or a row to show that route. This shows what the knowledge graph adds.

## 5. Connect an AI model (optional)

Without a model, StoryPath reads your request with a simple keyword parser. It works, but a model understands requests much better and can write narratives.

1. Click the button at the top right (it says **No LLM · keyword parser**).
2. Under **Provider**, choose a service in **Use your own API key**, for example OpenAI, Anthropic (Claude), Google Gemini, DeepSeek, Qwen, Mistral or OpenRouter.
3. Paste your **API key**. The model and address are filled in for most providers. **Get a key** links to the provider's page.
4. Press **Test**. When it says **Connected ✓**, press **Save**.
5. Tick **Remember on this device** only if you want the key kept after you close the tab.

About your key:
- It stays in your browser and is sent only to the provider you chose. It is never sent to StoryPath or GitHub.
- Use a key with a spending limit, and don't save it on a shared computer.
- **Forget key** removes it from this browser.

If **Test** says it *couldn't reach the provider from this browser*, that provider doesn't accept requests straight from web pages. Pick another provider, or ask the site owner to set up a server proxy (see the developer notes below).

## 6. Knowledge graph explorer

https://huchongshuang.github.io/storypath/storypath/kg/

- Each dot is a site, community, tradition, person, place of origin or event. Lines are relationships.
- Search by name, or filter by precinct, node type or evidence. **Source-stated** means a cited source says it; **rule-derived** and **to verify** relationships are inferred and still need checking.
- Click a dot to see its details, its relationships and their sources.

## 7. Troubleshooting

| Problem | What to do |
|---|---|
| "The data file can't be loaded…" | The page was opened straight from a downloaded file. Use the online link, or run `python -m http.server` in the `storypath` folder and open `http://localhost:8000`. |
| The map is a plain diagram, not a real map | Map tiles couldn't load (no internet, or a blocked network). The route still works; lines are straight. |
| The route is short or ends early | Raise the time, walking limit or maximum stops in **Constraints**, then press **Re-optimise**. |
| The AI test fails | Check the key, the model name and your balance with the provider. If it's a browser (CORS) problem, try another provider. |
| A site is closed when you arrive | Opening hours are estimates. Check the venue before you visit. |

## 8. Privacy

StoryPath has no accounts and stores nothing on a server. Your settings are kept only in your browser.

To work, the page contacts these services:
- OpenStreetMap, for map tiles;
- the FOSSGIS OSRM service, which receives the route's coordinates to draw walking paths;
- Google Fonts and cdnjs, for fonts and the map library;
- your chosen AI provider, which receives your request text, but only if you connect one.

## 9. Coverage and limits

- Only Chinatown and Kampong Gelam, and walking only.
- 76 mapped sites; some heritage businesses still lack an address and aren't routed yet.
- Opening hours and visit lengths are placeholders by site type, and many clan associations can only be seen from outside.
- Site information is summarised from NHB, Roots.sg, URA and other cited sources. Map data © OpenStreetMap contributors.

## 10. Feedback

Report problems or ideas at https://github.com/huchongshuang/storypath/issues

## For developers

- Run locally: `cd storypath && python -m http.server 8000`
- Deploy your own copy with a server-side AI proxy, so visitors don't need keys: see [`storypath/deploy/README.md`](../storypath/deploy/README.md).
- Data and build scripts: [`data/`](../data) and [`scripts/`](../scripts). Licence: MIT; map data under ODbL.
