import { getDatabase } from "@netlify/database";
import { createHash, randomBytes } from "node:crypto";

export const db = () => getDatabase();
export const json = (body, status = 200) => new Response(JSON.stringify(body), { status, headers: { "content-type": "application/json" } });
export const ipHash = (req, ctx) => createHash("sha256").update((ctx?.ip || req.headers.get("x-nf-client-connection-ip") || "") + (process.env.HASH_SALT || "nlc")).digest("hex").slice(0, 24);
export const token = () => randomBytes(24).toString("hex");
export const validEmail = (e) => typeof e === "string" && e.length < 200 && /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(e);
export const SITE = process.env.SITE_URL || "https://nigerialawcheck.com";

export async function sendEmail(to, subject, html) {
  const key = process.env.RESEND_API_KEY;
  if (!key) return { skipped: "no RESEND_API_KEY" };
  const r = await fetch("https://api.resend.com/emails", {
    method: "POST", headers: { Authorization: `Bearer ${key}`, "content-type": "application/json" },
    body: JSON.stringify({ from: process.env.MAIL_FROM || "Nigeria Law Check <alerts@nigerialawcheck.com>", to: [to], subject, html }),
  });
  return { ok: r.ok, status: r.status };
}

export async function rateLimited(table, ipH, perHour) {
  const rows = await db().sql`SELECT count(*)::int AS n FROM ${db().sql.identifier({ table })} WHERE ip_hash = ${ipH} AND created_at > NOW() - INTERVAL '1 hour'`;
  return rows[0].n >= perHour;
}
