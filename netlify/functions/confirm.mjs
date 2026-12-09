// Confirm or unsubscribe via the token in the email link.
import { db, SITE } from "./_lib.mjs";

const page = (title, msg) => new Response(`<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${title}</title>
<body style="margin:0;background:#0a0d0c;color:#ecefe9;font:16px/1.6 -apple-system,Segoe UI,sans-serif;display:grid;place-items:center;min-height:100vh">
<div style="max-width:440px;padding:28px;border:1px solid rgba(255,255,255,.08);border-radius:16px;background:#111614"><h1 style="font-size:24px;margin:0 0 8px">${title}</h1><p style="color:#b9c1bb">${msg}</p><p><a style="color:#3fbf87" href="${SITE}/">Back to Nigeria Law Check</a></p></div>`,
  { headers: { "content-type": "text/html; charset=utf-8" } });

export default async (req) => {
  const u = new URL(req.url), t = u.searchParams.get("t") || "", stop = u.searchParams.get("stop");
  if (!/^[a-f0-9]{48}$/.test(t)) return page("Link not valid", "This link is incomplete or has expired.");
  const d = db();
  if (stop) {
    const r = await d.sql`DELETE FROM subscribers WHERE token = ${t} RETURNING id`;
    return page("Unsubscribed", r.length ? "You won't get any more alerts. Your email has been deleted." : "You were already unsubscribed.");
  }
  const r = await d.sql`UPDATE subscribers SET confirmed = TRUE WHERE token = ${t} RETURNING id`;
  return page(r.length ? "You're subscribed" : "Link not valid", r.length ? "You'll get an email when a law you follow is amended, challenged, flagged or in the news." : "This link is incomplete or has expired.");
};
export const config = { path: "/api/confirm" };
