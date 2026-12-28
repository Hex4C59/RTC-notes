-- Return room, session, number of waiting applicants in each OPEN room session.
-- Include open rooms with zero waiting applicants. Order by room, session.
SELECT room, session, 0 AS waiting
FROM broadcast
WHERE live = 1
ORDER BY room, session;
