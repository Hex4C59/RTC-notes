-- 上一页在时间 20 ms、事件 2 结束。先找更晚的，再把同一毫秒内编号更大的也纳入。
SELECT id, arrived_ms
FROM room_event
WHERE room = 8 AND (arrived_ms > 20 OR (arrived_ms = 20 AND id > 2))
ORDER BY arrived_ms, id
LIMIT 2;
