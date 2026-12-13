-- Convert legacy soft-deleted reward entries to content-free tombstones, then purge their content.
INSERT INTO tau_reward_tombstones (id, actor, memory_id, deleted_at, reason, request_id)
SELECT md5('legacy-tombstone:' || actor || ':' || id::text)::uuid,
       actor, id, deleted_at, 'legacy_soft_deleted_reward_memory',
       md5('legacy-request:' || actor || ':' || id::text)::uuid
FROM tau_reward_memory m
WHERE deleted_at IS NOT NULL
  AND NOT EXISTS (
      SELECT 1 FROM tau_reward_tombstones t
      WHERE t.actor=m.actor AND t.memory_id=m.id
  )
ON CONFLICT (request_id) DO NOTHING;

DELETE FROM tau_reward_memory WHERE deleted_at IS NOT NULL;
