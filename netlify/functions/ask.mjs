// Ask the Law: answers drawn only from the provisions we hold, with numbered citations to each section.
// Retrieval: Postgres full-text search over every section (keywords suggested by a fast model), then a
// streamed answer. Spend is capped per month (ASK_MONTHLY_USD, default 30) and per visitor.
import { db, json, ipHash } from "./_lib.mjs";

const KEY = process.env.ANTHROPIC_API_KEY;
const FAST = process.env.FAST_MODEL || "claude-haiku-5-5";
const MAIN = process.env.ASK_MODEL || "claude-sonnet-5-5";
const PRICE = { "claude-haiku-5-5": [0.1, 0.5], "claude-sonnet-5-5": [2, 10], "claude-opus-5-5": [4, 20] };
const CAP = Number(process.env.ASK_MONTHLY_USD || 30);
const month = () => new Date().toISOString().slice(0, 7);
const cost = (m, u) => ((u.input_tokens || 0) * (PRICE[m] || [4, 20])[0] + (u.output_tokens || 0) * (PRICE[m] || [4, 20])[1]) / 1e6;

const SYSTEM = `You are a Nigerian lawyer answering a question from a member of the public or a professional. Give your
judgement: answer the question directly first (yes, no, it depends on X), then explain why by applying Nigerian
law to their situation, then say what they can do. Draw on your own knowledge of Nigerian law: the Constitution,
Acts, regulations, case law and practice. Numbered provisions from our database are supplied as reference: use
them where relevant and mark the point with the number in square brackets, e.g. [3], but do not list or quote
provisions for their own sake, and ignore any that do not bear on the question. Name laws in plain words. Where
the law is unclear, contested or often abused in practice, say so. Note when a law has been repealed or replaced.
Never invent sections, cases or penalties; if unsure of a detail, say so. Be concrete and brief. Answer in the
language of the question. End with: "Not legal advice."`;

async function claude(model, system, content, max_tokens, stream = false) {
  return fetch("https://api.anthropic.com/v1/messages", {
    method: "POST",
    headers: { "x-api-key": KEY, "anthropic-version": "2023-06-01", "content-type": "application/json" },
    body: JSON.stringify({ model, max_tokens, system, stream, messages: [{ role: "user", content }] }),
  });
}

export default async (req, ctx) => {
  if (req.method !== "POST") return json({ error: "POST only" }, 405);
  if (!KEY) return json({ error: "Ask the Law is not switched on yet." }, 503);
  let b;
  try { b = await req.json(); } catch { return json({ error: "bad request" }, 400); }
  const q = String(b.q || "").trim().slice(0, 600);
  if (q.length < 8) return json({ error: "Ask a full question." }, 400);
  const d = db(), ip = ipHash(req, ctx);
  const [sp] = await d.sql`SELECT ask_usd FROM spend WHERE month = ${month()}`;
  if (sp && sp.ask_usd >= CAP) return json({ error: "Ask the Law has reached its limit for this month. Search the laws instead." }, 429);
  const [rl] = await d.sql`SELECT count(*)::int AS n FROM ask_log WHERE ip_hash = ${ip} AND created_at > NOW() - INTERVAL '1 hour'`;
  if (rl.n >= 15) return json({ error: "You've asked a lot of questions in the last hour. Try again later." }, 429);

  // 1. search terms
  let usd = 0, terms = q;
  try {
    const r = await claude(FAST, "Turn the question into Nigerian legal search terms. Reply with JSON only: {\"terms\":[\"6-14 single words or short legal phrases, English, including likely statutory words\"],\"acts\":[\"likely Act names\"]}", q, 200);
    const j = await r.json();
    usd += cost(FAST, j.usage || {});
    const t = JSON.parse((j.content?.[0]?.text || "{}").match(/\{[\s\S]*\}/)?.[0] || "{}");
    terms = [...(t.terms || []), ...(t.acts || [])].join(" ") || q;
  } catch { /* fall back to the question */ }
  const words = [...new Set(terms.toLowerCase().match(/[a-z]{3,}/g) || [])].slice(0, 24);
  const tsq = words.join(" | ") || "law";

  // 2. retrieve
  const rows = await d.sql`
    SELECT s.law_id, s.num, s.heading, left(s.text, 2600) AS text, s.url, l.title, l.status, l.year,
           ts_rank_cd(s.tsv, to_tsquery('english', ${tsq})) *
           (CASE WHEN l.status ~* 'repeal|supersed' THEN 0.4 ELSE 1 END) AS rank
    FROM sections s JOIN laws l ON l.id = s.law_id
    WHERE s.tsv @@ to_tsquery('english', ${tsq})
    ORDER BY rank DESC LIMIT 12`;
  const ids = rows.map((r) => [r.law_id, r.num]);
  const fl = ids.length ? await d.sql`SELECT law_id, section, label, url FROM findings WHERE (law_id, section) IN (${d.sql.values(ids)})` : [];
  const sources = rows.map((r, i) => ({ n: i + 1, title: r.title, num: r.num, url: r.url, status: r.status,
    issues: fl.filter((f) => f.law_id === r.law_id && f.section === r.num).map((f) => ({ label: f.label, url: f.url })) }));
  const ctxText = rows.map((r, i) => `[${i + 1}] ${r.title}${r.year ? " (" + r.year + ")" : ""}, section ${r.num}${r.heading ? ": " + r.heading : ""}` +
    `${/repeal|supersed/i.test(r.status || "") ? " — " + r.status : ""}\n${r.text}` +
    (sources[i].issues.length ? `\nKnown issues: ${sources[i].issues.map((x) => x.label).join("; ")}` : "")).join("\n\n");

  // 3. stream the answer
  const up = await claude(MAIN, SYSTEM, `Question: ${q}\n\nProvisions:\n${ctxText || "(none found)"}`, 900, true);
  if (!up.ok || !up.body) return json({ error: "Could not answer right now." }, 502);
  const enc = new TextEncoder(), dec = new TextDecoder();
  const usage = {};
  const stream = new ReadableStream({
    async start(controller) {
      controller.enqueue(enc.encode(JSON.stringify({ sources }) + "\n"));
      const reader = up.body.getReader();
      let buf = "";
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buf += dec.decode(value, { stream: true });
        let i;
        while ((i = buf.indexOf("\n\n")) >= 0) {
          const ev = buf.slice(0, i); buf = buf.slice(i + 2);
          const data = ev.split("\n").find((l) => l.startsWith("data: "));
          if (!data) continue;
          try {
            const j = JSON.parse(data.slice(6));
            if (j.type === "content_block_delta" && j.delta?.text) controller.enqueue(enc.encode(j.delta.text));
            if (j.type === "message_start") Object.assign(usage, j.message?.usage || {});
            if (j.type === "message_delta") Object.assign(usage, j.usage || {});
          } catch { /* ignore partial events */ }
        }
      }
      usd += cost(MAIN, usage);
      try {
        await d.sql`INSERT INTO spend (month, ask_usd) VALUES (${month()}, ${usd}) ON CONFLICT (month) DO UPDATE SET ask_usd = spend.ask_usd + ${usd}`;
        await d.sql`INSERT INTO ask_log (question, ip_hash, usd, ok) VALUES (${q}, ${ip}, ${usd}, ${true})`;
      } catch { /* logging must not break the answer */ }
      controller.close();
    },
  });
  return new Response(stream, { headers: { "content-type": "text/plain; charset=utf-8", "cache-control": "no-store" } });
};
export const config = { path: "/api/ask" };
