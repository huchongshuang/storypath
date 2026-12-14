// StoryPath AI - LLM proxy for any server with Node.js 18+ (no dependencies).
//   PROVIDER=anthropic ANTHROPIC_API_KEY=... MODEL=claude-sonnet-5-5 \
//   ALLOWED_ORIGINS=https://your-site.example.org PORT=8787 node node-proxy.mjs
// Optionally serves the static page too: STATIC_DIR=.. (the folder holding index.html, wp2.json, config.js).
// Then set proxyUrl in config.js to http(s)://<host>:8787/llm (use HTTPS in production, e.g. behind nginx/Caddy).
import http from "node:http";
import { readFile } from "node:fs/promises";
import path from "node:path";

const env = process.env;
const PORT = Number(env.PORT || 8787);
const MAX_PROMPT_CHARS = 60000, MAX_TOKENS_CAP = 2000;
const RATE = { limit: Number(env.RATE_LIMIT || 20), windowMs: 60_000 };
const ALLOWED_PREFIXES = [
  "You are the requirement-decomposition module of StoryPath AI",
  "Write a warm, concise walking-tour narrative",
  'Reply with the JSON {"ok":true} and nothing else.',
];
const allowed = (env.ALLOWED_ORIGINS || "").split(",").map((s) => s.trim()).filter(Boolean);
const hits = new Map();
const TYPES = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".json": "application/json" };

function limited(ip) {
  const now = Date.now(), arr = (hits.get(ip) || []).filter((t) => now - t < RATE.windowMs);
  arr.push(now); hits.set(ip, arr);
  return arr.length > RATE.limit;
}

async function callLLM(prompt, maxTokens) {
  if ((env.PROVIDER || "anthropic") === "openai") {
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
  const r = await fetch("https://api.anthropic.com/v1/messages", {
    method: "POST",
    headers: { "content-type": "application/json", "x-api-key": env.ANTHROPIC_API_KEY, "anthropic-version": "2023-06-01" },
    body: JSON.stringify({ model: env.MODEL, max_tokens: maxTokens, messages: [{ role: "user", content: prompt }] }),
  });
  if (!r.ok) throw new Error("Anthropic " + r.status);
  const j = await r.json();
  return (j.content || []).filter((b) => b.type === "text").map((b) => b.text).join("");
}

http.createServer(async (req, res) => {
  const origin = req.headers.origin || "";
  const originOk = allowed.length === 0 || allowed.includes(origin);
  const cors = { "Access-Control-Allow-Origin": originOk && origin ? origin : allowed[0] || "*", "Access-Control-Allow-Methods": "POST, OPTIONS", "Access-Control-Allow-Headers": "content-type", "Vary": "Origin" };
  const send = (status, obj) => { res.writeHead(status, { ...cors, "content-type": "application/json" }); res.end(JSON.stringify(obj)); };
  const url = new URL(req.url, "http://x");

  if (req.method === "OPTIONS") { res.writeHead(204, cors); return res.end(); }
  if (req.method === "GET" && env.STATIC_DIR) {
    const root = path.resolve(env.STATIC_DIR), file = path.resolve(root, "." + (url.pathname === "/" ? "/index.html" : url.pathname));
    if (!file.startsWith(root)) return send(403, { error: "forbidden" });
    try { const buf = await readFile(file); res.writeHead(200, { "content-type": TYPES[path.extname(file)] || "application/octet-stream" }); return res.end(buf); }
    catch { return send(404, { error: "not found" }); }
  }
  if (req.method !== "POST" || url.pathname !== "/llm") return send(404, { error: "POST /llm only" });
  if (!originOk) return send(403, { error: "origin not allowed" });
  const ip = (req.headers["x-forwarded-for"] || req.socket.remoteAddress || "anon").toString().split(",")[0].trim();
  if (limited(ip)) return send(429, { error: "rate limited, try again shortly" });

  let raw = ""; for await (const chunk of req) { raw += chunk; if (raw.length > MAX_PROMPT_CHARS * 2) return send(413, { error: "too large" }); }
  let body; try { body = JSON.parse(raw); } catch { return send(400, { error: "invalid JSON" }); }
  const prompt = String(body.prompt || "");
  if (!prompt || prompt.length > MAX_PROMPT_CHARS) return send(400, { error: "prompt missing or too long" });
  if (!ALLOWED_PREFIXES.some((p) => prompt.startsWith(p))) return send(400, { error: "prompt not accepted" });
  const maxTokens = Math.max(16, Math.min(Number(body.max_tokens) || 1000, MAX_TOKENS_CAP));
  try { send(200, { text: await callLLM(prompt, maxTokens) }); }
  catch (e) { send(502, { error: "upstream error", detail: String(e.message || e).slice(0, 200) }); }
}).listen(PORT, () => console.log(`StoryPath LLM proxy on :${PORT}`));
