SELECT day, count(*) AS requests, sum(success) AS opened,
       round(100.0 * sum(success) / count(*), 4) AS cr
FROM funnel GROUP BY day ORDER BY day
