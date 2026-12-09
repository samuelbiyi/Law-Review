// Legislative Impact Simulator: the legal repercussions of repealing, rewriting or renumbering a provision.
// The page sends the provision, the proposed change and what we know about it (links, powers, findings);
// a model reads them and returns positive and negative repercussions as JSON. Shares the Ask monthly cap.
import { db, json, ipHash } from "./_lib.mjs";

const KEY = process.env.ANTHROPIC_API_KEY;
const MAIN = process.env.ASK_MODEL || "claude-sonnet-5-5";
const FAST = process.env.FAST_MODEL || "claude-haiku-5-5";
const PRICE = { "claude-haiku-5-5": [0.1, 0.5], "claude-sonnet-5-5": [2, 10], "claude-opus-5-5": [4, 20] };
const CAP = Number(process.env.ASK_MONTHLY_USD || 30);
const month = () => new Date().toISOString().slice(0, 7);
const cost = (m, u) => ((u.input_tokens || 0) * (PRICE[m] || [4, 20])[0] + (u.output_tokens || 0) * (PRICE[m] || [4, 20])[1]) / 1e6;

const SYSTEM = `You assess proposed changes to Nigerian legislation. You get a provision, the proposed change
(repeal, rewrite or renumber) and facts about how the provision connects to the rest of the law. Give the likely
legal repercussions, both positive and negative: effect on rights and the Constitution (especially Chapter IV),
on the people and bodies affected, on enforcement and pending cases, on other provisions and Acts that rely on
it, and any gaps or transition problems the change creates. Be specific to the text; do not pad. Do not invent
cases or sections. Reply with JSON only:
{"summary":"2 sentences","positive":["..."],"negative":["..."],"affected":["who is affected and how"],
"breaks":["provisions or Acts that would need consequential changes"],"transition":["what the change needs to work"],
"constitutional":"one or two sentences, or empty"}`;

export default async (req, ctx) => {
  if (req.method !== "POST") return json({ error: "POST only" }, 405);
  if (!KEY) return json({ error: "The simulator is not switched on yet." }, 503);
  let b;
  try { b = await req.json(); } catch { return json({ error: "bad request" }, 400); }
  const op = ["repeal", "edit", "renumber"].includes(b.op) ? b.op : "edit";
  const orig = String(b.original || "").slice(0, 8000), prop = String(b.proposed || "").slice(0, 8000);
  if (!b.law || !orig) return json({ error: "Choose a law and a section first." }, 400);
  if (op === "edit" && prop.trim() === orig.trim()) return json({ error: "Change the wording first, or choose Repeal." }, 400);
  let d = null, model = MAIN;
  const ip = ipHash(req, ctx);
  try {
    d = db();
    const [sp] = await d.sql`SELECT ask_usd FROM spend WHERE month = ${month()}`;
    if (sp && sp.ask_usd >= CAP) return json({ error: "The simulator has reached its limit for this month." }, 429);
    const [rl] = await d.sql`SELECT count(*)::int AS n FROM ask_log WHERE ip_hash = ${ip} AND created_at > NOW() - INTERVAL '1 hour'`;
    if (rl.n >= 15) return json({ error: "Too many runs this hour. Try again later." }, 429);
  } catch { d = null; model = FAST; } // no database: use the cheap model and skip logging
  const content = `Law: ${String(b.law).slice(0, 300)}
Provision: ${String(b.section || "").slice(0, 100)}
Current wording:
${orig}

Proposed change: ${op === "repeal" ? "repeal this provision" : op === "renumber" ? "renumber this provision" : "replace the wording with:\n" + prop}

What we know about it:
${String(b.context || "").slice(0, 4000)}`;
  const r = await fetch("https://api.anthropic.com/v1/messages", {
    method: "POST",
    headers: { "x-api-key": KEY, "anthropic-version": "2023-06-01", "content-type": "application/json" },
    body: JSON.stringify({ model, max_tokens: 1800, system: SYSTEM, messages: [{ role: "user", content }] }),
  });
  if (!r.ok) return json({ error: "The analysis failed. Try again." }, 502);
  const j = await r.json();
  const text = (j.content || []).map((c) => c.text || "").join("");
  let out;
  try { out = JSON.parse(text.slice(text.indexOf("{"), text.lastIndexOf("}") + 1)); } catch { return json({ error: "The analysis came back unreadable. Try again." }, 502); }
  if (d) {
    try {
      const usd = cost(model, j.usage || {});
      await d.sql`INSERT INTO ask_log (ip_hash, question, usd) VALUES (${ip}, ${"[sim] " + String(b.law).slice(0, 200)}, ${usd})`;
      await d.sql`INSERT INTO spend (month, ask_usd) VALUES (${month()}, ${usd}) ON CONFLICT (month) DO UPDATE SET ask_usd = spend.ask_usd + ${usd}`;
    } catch {}
  }
  return json(out);
};

export const config = { path: "/api/simulate" };
