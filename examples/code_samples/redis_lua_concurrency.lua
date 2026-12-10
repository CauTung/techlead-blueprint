-- ============================================================================
-- REDIS LUA DISTRIBUTED LOCK & ATOMIC DECREMENT SCRIPTS
-- Purpose: Zero race condition, atomic resource reservation, zero deadlock
-- ============================================================================

-- ----------------------------------------------------------------------------
-- SCRIPT 1: ACQUIRE DISTRIBUTED LOCK (Chiếm quyền khóa phân tán)
-- KEYS[1]: lock_key (e.g., "lock:resource:{aggregate_type}:{aggregate_id}")
-- ARGV[1]: owner_token (UUIDv4 duy nhất của phiên / request)
-- ARGV[2]: ttl_seconds (Thời hạn giữ khóa tạm thời)
-- Trả về: 1 nếu thành công, 0 nếu tài nguyên đang bị khóa bởi request khác
-- ----------------------------------------------------------------------------
local current = redis.call('GET', KEYS[1])
if current == false then
    redis.call('SET', KEYS[1], ARGV[1], 'EX', tonumber(ARGV[2]))
    return 1
else
    return 0
end

-- ----------------------------------------------------------------------------
-- SCRIPT 2: RELEASE DISTRIBUTED LOCK (Giải phóng khóa an toàn - chỉ chủ sở hữu)
-- KEYS[1]: lock_key
-- ARGV[1]: owner_token
-- Trả về: 1 nếu xóa thành công, 0 nếu không phải chủ khóa hoặc đã hết hạn
-- ----------------------------------------------------------------------------
-- if redis.call('GET', KEYS[1]) == ARGV[1] then
--     return redis.call('DEL', KEYS[1])
-- else
--     return 0
-- end

-- ----------------------------------------------------------------------------
-- SCRIPT 3: ATOMIC INVENTORY / RESOURCE DECREMENT (Trừ tài nguyên nguyên tử)
-- KEYS[1]: inventory_key (e.g., "inventory:stock:{sku}")
-- ARGV[1]: requested_quantity
-- Trả về: 1 nếu đủ tồn kho và đã trừ, 0 nếu hết hàng
-- ----------------------------------------------------------------------------
-- local current_stock = tonumber(redis.call('GET', KEYS[1]) or 0)
-- local requested = tonumber(ARGV[1])
-- if current_stock >= requested then
--     redis.call('DECRBY', KEYS[1], requested)
--     return 1
-- else
--     return 0
-- end
