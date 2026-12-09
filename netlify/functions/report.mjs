// Report a mistake on any finding, alert, suggested change or provision.
import { db, json, ipHash, validEmail, rateLimited } from "./_lib.mjs";

export default async (req, ctx) => {
  if (req.method !== "POST") return json({ error: "POST only" }, 405);
  let b;
  try { b = await req.json(); } catch { return json({ error: "bad request" }, 400); }
  if (b.website) return json({ ok: true }); // honeypot
  const message = String(b.message || "").trim().slice(0, 4000);
  if (message.length < 5) return json({ error: "Please describe the problem." }, 400);
  const ip = ipHash(req, ctx);
  if (await rateLimited("reports", ip, 20)) return json({ error: "Too many reports from you in the last hour." }, 429);
  const email = validEmail(b.email) ? b.email.trim().toLowerCase() : null;
  await db().sql`INSERT INTO reports (page, kind, target, message, email, ip_hash)
                 VALUES (${String(b.page || "").slice(0, 300)}, ${String(b.kind || "other").slice(0, 40)}, ${String(b.target || "").slice(0, 200)}, ${message}, ${email}, ${ip})`;
  return json({ ok: true });
};
export const config = { path: "/api/report" };
