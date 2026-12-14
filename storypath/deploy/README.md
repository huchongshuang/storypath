# Deploying StoryPath

The site is static: `index.html` (route planner), `wp2.json`, `config.js`, and `kg/` (knowledge-graph explorer). Any static host works (GitHub Pages, Netlify, Cloudflare Pages, a university web server).

The only question is where the language model calls go. Pick one of three set-ups in `config.js`.

## 1. Public site: run a proxy (recommended)

Visitors don't need a key, and yours is never sent to the browser.

**Cloudflare Workers**

```bash
cd deploy
cp wrangler.toml.example wrangler.toml   # set MODEL, PROVIDER, ALLOWED_ORIGINS
npx wrangler secret put ANTHROPIC_API_KEY  # or OPENAI_API_KEY with PROVIDER = "openai"
npx wrangler deploy
```

**Any server with Node 18+**

```bash
PROVIDER=anthropic ANTHROPIC_API_KEY=... MODEL=claude-sonnet-5-5 \
ALLOWED_ORIGINS=https://your-site.example.org node deploy/node-proxy.mjs
```

Put it behind HTTPS (nginx, Caddy). With `STATIC_DIR=..` the same process also serves the page.

Then, in `config.js`:

```js
provider: "proxy",
proxyUrl: "https://storypath-llm.<you>.workers.dev/llm",
allowUserKeys: false,
lockProvider: true
```

Both proxies:

- keep the key in server-side secrets;
- accept only the page's two prompt types, so the endpoint can't be used as a general chatbot;
- check the request's `Origin`;
- cap prompt length and `max_tokens`;
- rate-limit by IP (in memory for Node; Cloudflare needs a Rate Limiting binding).

Also set a monthly spend limit with your provider.

`OPENAI_BASE_URL` works with any OpenAI-compatible API, such as DeepSeek, Qwen/DashScope, Azure OpenAI or a local Ollama.

## 2. Demo or research use: visitors bring their own key

Leave `provider: "auto"` and `allowUserKeys: true`. Visitors open **LLM settings** (top right) and paste their own key.

- The key is kept in the browser: in sessionStorage by default, or in localStorage if they tick "Remember".
- It is sent only to the chosen provider.
- Anthropic calls use the `anthropic-dangerous-direct-browser-access` header, which is meant for exactly this "bring your own key" case.

Never put your own key in `config.js`: everything in it is public.

## 3. No language model

Set `provider: "off"`. A keyword parser fills in the constraints. It is weaker, but the knowledge graph scoring, the OP solver and the comparison all work unchanged.

## Notes

- Inside claude.ai the page can only reach Claude itself, so set-ups 1 and 2 apply once you host the page yourself.
- Credit OpenStreetMap (ODbL) for the coordinates and walking distances; the page footer already does.
- Opening hours and visit durations in `wp2.json` are placeholders by site type. Replace them with surveyed data before any public launch or formal evaluation.
