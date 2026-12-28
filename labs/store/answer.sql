SELECT b.room, b.session, COUNT(a.user_id) AS waiting
FROM broadcast AS b
LEFT JOIN application AS a
  ON a.room = b.room AND a.session = b.session AND a.state = 'waiting'
WHERE b.live = 1
GROUP BY b.room, b.session
ORDER BY b.room, b.session;
