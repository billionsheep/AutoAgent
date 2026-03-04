CREATE TABLE IF NOT EXISTS message_events (
  message_id TEXT PRIMARY KEY,
  conversation_id TEXT NOT NULL,
  conversation_title TEXT NOT NULL,
  sender_id TEXT NOT NULL,
  text TEXT NOT NULL,
  timestamp_ms INTEGER NOT NULL,
  ingested_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS conversations (
  conversation_id TEXT PRIMARY KEY,
  conversation_title TEXT NOT NULL,
  last_message_ts_ms INTEGER NOT NULL,
  last_message_preview TEXT NOT NULL,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS customer_profiles (
  sender_id TEXT PRIMARY KEY,
  tags TEXT NOT NULL DEFAULT '[]',
  intent_level TEXT NOT NULL DEFAULT 'unknown',
  last_project TEXT NOT NULL DEFAULT '',
  last_contact_ts_ms INTEGER NOT NULL,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS reply_logs (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  message_id TEXT NOT NULL,
  edge_id TEXT NOT NULL DEFAULT '',
  reply_text TEXT NOT NULL,
  status TEXT NOT NULL,
  detail TEXT NOT NULL DEFAULT '',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS control_state (
  id INTEGER PRIMARY KEY CHECK(id = 1),
  mode TEXT NOT NULL,
  updated_at_ms INTEGER NOT NULL,
  updated_by TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS control_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  command TEXT NOT NULL,
  issued_by TEXT NOT NULL,
  detail TEXT NOT NULL DEFAULT '',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS edge_heartbeats (
  edge_id TEXT PRIMARY KEY,
  timestamp_ms INTEGER NOT NULL,
  rss_mb REAL NOT NULL,
  queue_depth INTEGER NOT NULL,
  mode TEXT NOT NULL,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_msg_conv_ts ON message_events(conversation_id, timestamp_ms);
