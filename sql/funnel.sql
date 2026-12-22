CREATE VIEW funnel AS
SELECT *, toDate(toDateTime(started, 'UTC')) AS day,
       CASE WHEN hits > 0 AND first_view BETWEEN started AND started + 1800
            THEN 1 ELSE 0 END AS success
FROM searches

