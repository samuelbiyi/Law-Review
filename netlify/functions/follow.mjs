// Follow a law or a section: email confirmation (double opt-in), then alerts when it changes.
import { db, json, ipHash, token, validEmail, sendEmail, SITE } from "./_lib.mjs";

export default async (req, ctx) => {
  if (req.method !== "POST") return json({ error: "POST only" }, 405);
  let b;
  try { b = await req.json(); } catch { return json({ error: "bad request" }, 400); }
  if (b.website) return json({ ok: true });
  const email = String(b.email || "").trim().toLowerCase();
  const law = String(b.law || "").slice(0, 160), section = String(b.section || "").slice(0, 40), title = String(b.title || law).slice(0, 300);
  if (!validEmail(email) || !/^[a-z0-9-]+$/.test(law)) return json({ error: "Enter a valid email address." }, 400);
  const d = db();
  let [s] = await d.sql`SELECT id, token, confirmed FROM subscribers WHERE email = ${email}`;
  if (!s) [s] = await d.sql`INSERT INTO subscribers (email, token) VALUES (${email}, ${token()}) RETURNING id, token, confirmed`;
  await d.sql`INSERT INTO follows (subscriber_id, law_id, section) VALUES (${s.id}, ${law}, ${section}) ON CONFLICT DO NOTHING`;
  if (s.confirmed) return json({ ok: true, confirmed: true });
  const link = `${SITE}/api/confirm?t=${s.token}`;
  const sent = await sendEmail(email, "Confirm your alerts from Nigeria Law Check",
    `<p>You asked to follow <b>${title.replace(/</g, "&lt;")}</b>${section ? ", section " + section.replace(/</g, "&lt;") : ""}.</p>
     <p><a href="${link}">Confirm your email</a> to get an alert when it is amended, challenged, flagged or in the news.</p>
     <p style="color:#777">If this wasn't you, ignore this email.</p>`);
  return json({ ok: true, confirmed: false, email_sent: !!sent.ok });
};
export const config = { path: "/api/follow" };
