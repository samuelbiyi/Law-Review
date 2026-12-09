CREATE TABLE IF NOT EXISTS laws (
  id TEXT PRIMARY KEY, title TEXT NOT NULL, year INT, status TEXT, jurisdiction TEXT, url TEXT, updated_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS sections (
  law_id TEXT NOT NULL, num TEXT NOT NULL, heading TEXT, text TEXT, summary TEXT, url TEXT, h TEXT,
  tsv tsvector GENERATED ALWAYS AS (
    setweight(to_tsvector('english', coalesce(heading, '')), 'A') ||
    setweight(to_tsvector('english', coalesce(summary, '')), 'B') ||
    setweight(to_tsvector('english', left(coalesce(text, ''), 60000)), 'C')) STORED,
  PRIMARY KEY (law_id, num)
);
CREATE INDEX IF NOT EXISTS sections_tsv ON sections USING GIN (tsv);
CREATE TABLE IF NOT EXISTS findings (
  id TEXT PRIMARY KEY, law_id TEXT, section TEXT, label TEXT, what TEXT, url TEXT, priority REAL
);
CREATE INDEX IF NOT EXISTS findings_law ON findings (law_id, section);
CREATE TABLE IF NOT EXISTS reports (
  id SERIAL PRIMARY KEY, created_at TIMESTAMPTZ DEFAULT NOW(), page TEXT, kind TEXT, target TEXT,
  message TEXT, email TEXT, ip_hash TEXT, status TEXT DEFAULT 'new'
);
CREATE TABLE IF NOT EXISTS subscribers (
  id SERIAL PRIMARY KEY, email TEXT UNIQUE NOT NULL, token TEXT NOT NULL, confirmed BOOLEAN DEFAULT FALSE,
  created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE TABLE IF NOT EXISTS follows (
  subscriber_id INT REFERENCES subscribers(id) ON DELETE CASCADE, law_id TEXT NOT NULL, section TEXT NOT NULL DEFAULT '',
  created_at TIMESTAMPTZ DEFAULT NOW(), PRIMARY KEY (subscriber_id, law_id, section)
);
CREATE TABLE IF NOT EXISTS alerts_sent (
  subscriber_id INT, item TEXT, sent_at TIMESTAMPTZ DEFAULT NOW(), PRIMARY KEY (subscriber_id, item)
);
CREATE TABLE IF NOT EXISTS ask_log (
  id SERIAL PRIMARY KEY, created_at TIMESTAMPTZ DEFAULT NOW(), question TEXT, ip_hash TEXT, usd REAL, ok BOOLEAN
);
CREATE TABLE IF NOT EXISTS spend (month TEXT PRIMARY KEY, ask_usd REAL DEFAULT 0);
