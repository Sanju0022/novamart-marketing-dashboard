CREATE TABLE IF NOT EXISTS live_marketing_events (
    event_id BIGSERIAL PRIMARY KEY,
    event_time TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    channel TEXT NOT NULL,
    region TEXT NOT NULL,
    impressions INTEGER NOT NULL CHECK (impressions >= 0),
    clicks INTEGER NOT NULL CHECK (clicks >= 0),
    conversions INTEGER NOT NULL CHECK (conversions >= 0),
    spend NUMERIC(12,2) NOT NULL CHECK (spend >= 0),
    revenue NUMERIC(12,2) NOT NULL CHECK (revenue >= 0),
    active_customers INTEGER NOT NULL CHECK (active_customers >= 0)
);

CREATE INDEX IF NOT EXISTS idx_live_marketing_events_time
    ON live_marketing_events (event_time DESC);
