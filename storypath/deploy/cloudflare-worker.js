// StoryPath AI - LLM proxy for Cloudflare Workers.
// The API key lives only in the Worker's secrets; the public page never sees it.
//
// Request  (from the page): POST /llm  {"prompt": "...", "purpose": "parse"|"narrate"|"test", "max_tokens": 2000}
// Response (to the page):   {"text": "..."}
//
// Secrets / variables (wrangler secret put ... / dashboard):
//   PROVIDER          "anthropic" (default) or "openai"
//   ANTHROPIC_API_KEY  when PROVIDER = anthropic
//   OPENAI_API_KEY     when PROVIDER = openai
//   OPENAI_BASE_URL    optional, default https://api.openai.com/v1 (any OpenAI-compatible endpoint)
//   MODEL              model name, e.g. claude-sonnet-5-5 or your provider's model
//   ALLOWED_ORIGINS    comma-separated origins allowed to call the proxy, e.g. https://storypath.example.org
// Optional binding: RATE_LIMITER (Workers Rate Limiting) - see wrangler.toml.example.

const MAX_PROMPT_CHARS = 60000;
const MAX_TOKENS_CAP = 2000;
// Only prompts the StoryPath page itself builds are forwarded, so the proxy cannot be used as a general chatbot.
const ALLOWED_PREFIXES = [
  "You are the requirement-decomposition module of StoryPath AI",
  "Write a warm, concise walking-tour narrative",
  'Reply with the JSON {"ok":true} and nothing else.',
];

export default {
  async fetch(req, env) {
    const origin = req.headers.get("Origin") || "";
    const allowed = (env.ALLOWED_ORIGINS || "").split(",").map((s) => s.trim()).filter(Boolean);
    const originOk = allowed.length === 0 || allowed.includes(origin);
    const cors = {
      "Access-Control-Allow-Origin": originOk && origin ? origin : allowed[0] || "*",
      "Access-Control-Allow-Methods": "POST, OPTIONS",
      "Access-Control-Allow-Headers": "content-type",
      "Vary": "Origin",
    };
    const json = (obj, status = 200) =>
      new Response(JSON.stringify(obj), { status, headers: { ...cors, "content-type": "application/json" } });

    if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: cors });
    if (req.method !== "POST") return json({ error: "POST only" }, 405);
    if (!originOk) return json({ error: "origin not allowed" }, 403);

    if (env.RATE_LIMITER) {
      const ip = req.headers.get("CF-Connecting-IP") || "anon";
      const { success } = await env.RATE_LIMITER.limit({ key: ip });
      if (!success) return json({ error: "rate limited, try again shortly" }, 429);
    }

    let body;
    try { body = await req.json(); } catch { return json({ error: "invalid JSON" }, 400); }
    const prompt = String(body.prompt || "");
    if (!prompt || prompt.length > MAX_PROMPT_CHARS) return json({ error: "prompt missing or too long" }, 400);
    if (!ALLOWED_PREFIXES.some((p) => prompt.startsWith(p))) return json({ error: "prompt not accepted" }, 400);
    const maxTokens = Math.max(16, Math.min(Number(body.max_tokens) || 1000, MAX_TOKENS_CAP));

    try {
      const text = (env.PROVIDER || "anthropic") === "openai"
        ? await callOpenAI(env, prompt, maxTokens)
        : await callAnthropic(env, prompt, maxTokens);
      return json({ text });
    } catch (e) {
      return json({ error: "upstream error", detail: String(e.message || e).slice(0, 200) }, 502);
    }
  },
};

async function callAnthropic(env, prompt, maxTokens) {
  const r = await fetch("https://api.anthropic.com/v1/messages", {
    method: "POST",
    headers: { "content-type": "application/json", "x-api-key": env.ANTHROPIC_API_KEY, "anthropic-version": "2023-06-01" },
    body: JSON.stringify({ model: env.MODEL, max_tokens: maxTokens, messages: [{ role: "user", content: prompt }] }),
  });
  if (!r.ok) throw new Error("Anthropic " + r.status);
  const j = await r.json();
  return (j.content || []).filter((b) => b.type === "text").map((b) => b.text).join("");
}

async function callOpenAI(env, prompt, maxTokens) {
  const base = (env.OPENAI_BASE_URL || "https://api.openai.com/v1").replace(/\/+$/, "");
  const r = await fetch(base + "/chat/completions", {
    method: "POST",
    headers: { "content-type": "application/json", authorization: "Bearer " + env.OPENAI_API_KEY },
    body: JSON.stringify({ model: env.MODEL, max_tokens: maxTokens, temperature: 0.2, messages: [{ role: "user", content: prompt }] }),
  });
  if (!r.ok) throw new Error("OpenAI-compatible " + r.status);
  const j = await r.json();
  return String(j.choices?.[0]?.message?.content ?? "");
}
