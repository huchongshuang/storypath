// StoryPath AI - site-wide LLM settings. Edit this file when you deploy the page.
//
// provider:
//   "auto"      - use proxyUrl if set; else Claude when the page is opened inside claude.ai;
//                 else a visitor's own key if they entered one; else the keyword parser.
//   "proxy"     - always call your own server proxy (recommended for a public site; see deploy/).
//   "openai"    - OpenAI-compatible API with the visitor's own key (OpenAI, DeepSeek, Qwen, Ollama, ...).
//   "anthropic" - Anthropic API with the visitor's own key.
//   "claude"    - Claude via claude.ai (only works when the page is opened inside claude.ai).
//   "off"       - keyword parser only, no LLM.
//
// Never put an API key in this file: everything here is public.
window.STORYPATH_CONFIG = {
  provider: "auto",
  proxyUrl: "",              // e.g. "https://storypath-llm.<your-subdomain>.workers.dev/llm"
  allowUserKeys: true,       // false hides the own-key options from visitors
  lockProvider: false,       // true stops visitors from changing the provider
  baseUrl: "https://api.openai.com/v1",  // default for OpenAI-compatible mode
  model: "",                 // default model name for own-key modes (visitors can change it)
  tileUrl: "",               // optional map tiles, e.g. "https://{s}.tile.example.com/{z}/{x}/{y}.png"; default OpenStreetMap
  tileAttribution: ""        // attribution HTML for your tile provider
};
