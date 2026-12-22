CREATE VIEW searches AS
SELECT search_id, visitor_id, session_id, device,
       min(CASE WHEN event_name='search_performed' THEN ts END) AS started,
       min(CASE WHEN event_name='product_viewed' AND source='search' THEN ts END) AS first_view,
       max(results_count) AS hits
FROM events
GROUP BY search_id, visitor_id, session_id, device
HAVING countIf(event_name='search_performed') = 1
