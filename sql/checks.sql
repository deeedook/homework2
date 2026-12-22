SELECT 'invalid_fields' AS test, count(*) AS errors FROM events
WHERE event_id=0 OR visitor_id=0 OR session_id=0 OR search_id=0 OR category_id=0
   OR device NOT IN ('mobile','desktop') OR event_name NOT IN ('search_performed','product_viewed')
   OR ts < 1764547200 OR ts >= 1767571200 OR user_id=0
   OR (event_name='search_performed' AND (empty(query_text) OR results_count IS NULL OR product_id IS NOT NULL OR source!='input'))
   OR (event_name='product_viewed' AND (product_id IS NULL OR product_id=0 OR source!='search' OR results_count IS NOT NULL))
UNION ALL SELECT 'duplicate_ids', toUInt64(count(*)-uniqExact(event_id)) FROM events
UNION ALL SELECT 'broken_search', count(*) FROM (
    SELECT search_id FROM events GROUP BY search_id
    HAVING countIf(event_name='search_performed')!=1
       OR uniqExact(tuple(visitor_id,session_id,device,category_id))!=1
       OR min(ts)!=minIf(ts,event_name='search_performed')
       OR (max(results_count)=0 AND count(*)>1)
)
UNION ALL SELECT 'coverage', toUInt64(uniqExact(day)!=35) FROM funnel
UNION ALL SELECT 'denominator', toUInt64(count(*) != (SELECT countIf(event_name='search_performed') FROM events)) FROM funnel
UNION ALL SELECT 'bounds', count(*) FROM funnel WHERE success NOT IN (0,1)

