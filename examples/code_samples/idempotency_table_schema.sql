-- ============================================================================
-- IDEMPOTENCY KEYS DATABASE SCHEMA & LOOKUP INDEX
-- Purpose: Deduplicate mutating requests across retries and double clicks
-- ============================================================================

CREATE TABLE idempotency_keys (
    key VARCHAR(64) PRIMARY KEY,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    request_path VARCHAR(255) NOT NULL,
    request_params_hash VARCHAR(64) NOT NULL,
    response_code INTEGER NULL,
    response_body JSONB NULL,
    status VARCHAR(32) NOT NULL DEFAULT 'PROCESSING' CHECK (status IN ('PROCESSING', 'COMPLETED', 'FAILED')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    locked_until TIMESTAMPTZ NOT NULL
);

-- Index tra cứu nhanh và tự động dọn bản ghi hết hạn
CREATE INDEX idx_idempotency_lookup ON idempotency_keys (key, user_id, locked_until);
CREATE INDEX idx_idempotency_cleanup ON idempotency_keys (locked_until) WHERE status != 'PROCESSING';
