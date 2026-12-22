CREATE TABLE IF NOT EXISTS events (
    event_id UInt64,
    ts UInt32,
    event_name LowCardinality(String),
    visitor_id UInt64,
    session_id UInt64,
    user_id Nullable(UInt64),
    device LowCardinality(String),
    search_id UInt64,
    category_id UInt16,
    query_text String,
    results_count Nullable(UInt32),
    product_id Nullable(UInt64),
    source LowCardinality(String)
) ENGINE = MergeTree
ORDER BY (search_id, ts, event_id)
