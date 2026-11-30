CREATE TABLE users (
  id             TEXT PRIMARY KEY,
  email_lookup   TEXT NOT NULL UNIQUE,
  email_enc      TEXT NOT NULL,
  password_hash  TEXT NOT NULL,
  role           TEXT NOT NULL DEFAULT 'viewer'
                 CHECK (role IN ('admin', 'viewer')),
  created_at     TEXT NOT NULL,
  last_login_at  TEXT
) STRICT;

CREATE TABLE sessions (
  id           TEXT PRIMARY KEY,
  user_id      TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  family_id    TEXT NOT NULL,
  token_hash   TEXT NOT NULL UNIQUE,
  expires_at   TEXT NOT NULL,
  used_at      TEXT,
  revoked_at   TEXT,
  created_at   TEXT NOT NULL
) STRICT;
CREATE INDEX sessions_family_idx ON sessions (family_id);

CREATE TABLE audit_log (
  id            TEXT PRIMARY KEY,
  user_id       TEXT REFERENCES users(id) ON DELETE SET NULL,
  event_type    TEXT NOT NULL,
  question_enc  TEXT,
  answer_enc    TEXT,
  citations     TEXT,
  confidence    REAL,
  declined      INTEGER CHECK (declined IN (0, 1)),
  detail        TEXT,
  created_at    TEXT NOT NULL
) STRICT;
CREATE INDEX audit_log_created_idx ON audit_log (created_at DESC);

CREATE TABLE rate_limits (
  key           TEXT NOT NULL,
  window_start  INTEGER NOT NULL,
  count         INTEGER NOT NULL,
  PRIMARY KEY (key, window_start)
) STRICT;