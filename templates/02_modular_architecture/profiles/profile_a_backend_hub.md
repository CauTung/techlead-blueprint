# Profile A Module: Backend / Full-Stack Hub (`00_master_architecture.md`)

> **Khi nào nạp:** Dự án thuộc **Profile A** (SaaS, Custom Web/Mobile App, API Backend) hoặc tầng Backend/Middleware của **Profile C**. Gắn các mục 2.2, 2.3, 4 và 5 dưới đây vào [template_master_architecture.md](../template_master_architecture.md).

---

## 2.2. Level 2: Container Diagram (C4 Container — Profile A)

```mermaid
flowchart TD
    subgraph ClientLayer ["Tầng Giao Diện (Client Apps)"]
        WebSpa["Web Client (Next.js / Vue / React)"]
        MobileApp["Mobile App (Flutter / React Native)"]
    end

    subgraph EdgeLayer ["Tầng Cửa Ngõ (Edge & Gateway)"]
        ReverseProxy["Nginx / Envoy / Traefik Reverse Proxy"]
    end

    subgraph AppLayer ["Tầng Ứng Dụng (Modular Monolith)"]
        CoreAPI["API Core Service (Laravel / NestJS / Go / FastAPI)"]
        QueueWorker["Background Queue Worker (Redis / BullMQ / Celery)"]
    end

    subgraph DataLayer ["Tầng Dữ Liệu & Hàng Đợi (Persistence & Cache)"]
        RDBMS[("PostgreSQL / MySQL 8.0 Primary DB")]
        RedisCache[("Redis Cluster: Cache, Lock, Queue")]
        ObjectStorage[("S3 / MinIO Object Storage: Uploads")]
    end

    WebSpa & MobileApp -->|HTTPS / JSON / Bearer JWT| ReverseProxy
    ReverseProxy -->|Proxy Pass / Load Balancing| CoreAPI
    CoreAPI -->|Read / Write Transactions (3NF)| RDBMS
    CoreAPI -->|Distributed Lock & Rate Limit| RedisCache
    CoreAPI -->|Push Async Jobs| RedisCache
    QueueWorker -->|Pop & Process Jobs| RedisCache
    QueueWorker -->|Update Status / Snapshot| RDBMS
    CoreAPI & QueueWorker -->|Store / Retrieve Files| ObjectStorage
```

## 2.3. Hạ tầng Môi trường & Docker Compose (Infrastructure Blueprint)

```yaml
# docker-compose.yml mẫu cho môi trường Local / Staging (thay giá trị theo tech stack dự án)
version: '3.8'
services:
  db:
    image: <DB_IMAGE>          # vd: postgres:16-alpine | mysql:8.0
    restart: always
    environment:
      POSTGRES_DB: <DB_NAME>
      POSTGRES_USER: <DB_USER>
      POSTGRES_PASSWORD: <LOCAL_DEV_PASSWORD>
    ports:
      - "<DB_PORT>:<DB_PORT>"
    volumes:
      - db_data:/var/lib/postgresql/data
    healthcheck:
      test: ["<HEALTHCHECK_CMD>", "<HEALTHCHECK_ARGS>"]
      interval: 5s
      timeout: 5s
      retries: 5

  cache:
    image: <CACHE_IMAGE>       # vd: redis:7-alpine
    restart: always
    command: ["redis-server", "--appendonly", "yes", "--requirepass", "<LOCAL_DEV_PASSWORD>"]
    ports:
      - "<CACHE_PORT>:<CACHE_PORT>"
    volumes:
      - cache_data:/data

volumes:
  db_data:
  cache_data:
```

---

## 4. MÔ HÌNH CSDL & MÃ NGUỒN DDL CHUẨN PRODUCTION (CENTRAL SINGLE-SOURCE DDL)

> [!IMPORTANT]
> - Toàn bộ bảng, khóa ngoại (`FOREIGN KEY`), chỉ mục (`INDEX`), ràng buộc (`CHECK`) và bảng trung gian **bắt buộc định nghĩa tập trung tại The Hub**.
> - Các Spoke chỉ trích dẫn tên bảng/cột thuộc quyền sở hữu của domain đó.
> - 100% DDL phải chạy được ngay (không dùng `...`). Tham khảo mẫu đầy đủ tại [ddl_production_sample.sql](../../../examples/code_samples/ddl_production_sample.sql).

### 4.1. Sơ đồ Thực thể Quan hệ Toàn Cục (Master ERD)

```mermaid
erDiagram
    TENANT_OR_SCOPE_ENTITY ||--o{ ACTOR_ENTITY : contains
    ACTOR_ENTITY ||--o{ CORE_ENTITY_A : owns
    ACTOR_ENTITY ||--o{ AUDIT_LOG_ENTITY : triggers
    CORE_ENTITY_A ||--o{ CORE_ENTITY_B : relates_to
```

### 4.2. Mã nguồn DDL Chuẩn Production (Executable SQL Skeleton)

```sql
-- Khung DDL chuẩn 3NF + Optimistic Lock + Soft Delete (điền bảng/cột thật của dự án;
-- xem ví dụ PostgreSQL 16 đầy đủ tại examples/code_samples/ddl_production_sample.sql)

CREATE TABLE <PARENT_SCOPE_TABLE> (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    <CODE_COL> VARCHAR(64) NOT NULL UNIQUE,
    <NAME_COL> VARCHAR(255) NOT NULL,
    status VARCHAR(32) NOT NULL DEFAULT '<ACTIVE_STATUS>' CHECK (status IN ('<STATUS_1>', '<STATUS_2>')),
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMPTZ NULL
);
CREATE INDEX idx_<PARENT_SCOPE_TABLE>_status ON <PARENT_SCOPE_TABLE> (status) WHERE deleted_at IS NULL;

CREATE TABLE <PRIMARY_ENTITY_TABLE> (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    <PARENT_FK_COL> UUID NULL REFERENCES <PARENT_SCOPE_TABLE>(id) ON DELETE RESTRICT,
    <IDENTITY_OR_CODE_COL> VARCHAR(255) NOT NULL,
    <BUSINESS_ATTR_1> VARCHAR(255) NOT NULL,
    status VARCHAR(32) NOT NULL DEFAULT '<DEFAULT_STATUS>' CHECK (status IN ('<STATUS_1>', '<STATUS_2>', '<STATUS_3>')),
    version INTEGER NOT NULL DEFAULT 1,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMPTZ NULL
);
CREATE UNIQUE INDEX uq_<PRIMARY_ENTITY_TABLE>_active ON <PRIMARY_ENTITY_TABLE> (<IDENTITY_OR_CODE_COL>) WHERE deleted_at IS NULL;
CREATE INDEX idx_<PRIMARY_ENTITY_TABLE>_status ON <PRIMARY_ENTITY_TABLE> (status) WHERE deleted_at IS NULL;

-- Bảng giao dịch cam kết có Snapshot bất biến (bổ sung cho mọi entity giao dịch tài chính / hợp đồng):
CREATE TABLE <SNAPSHOT_TX_TABLE> (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    <ACTOR_FK_COL> UUID NOT NULL REFERENCES <PRIMARY_ENTITY_TABLE>(id) ON DELETE RESTRICT,
    snapshot_unit_value BIGINT NOT NULL,
    snapshot_currency CHAR(3) NOT NULL,
    snapshot_entity_name VARCHAR(255) NOT NULL,
    snapshot_policy_or_terms JSONB NOT NULL DEFAULT '{}'::jsonb,
    status VARCHAR(32) NOT NULL CHECK (status IN ('<PENDING>', '<COMMITTED>', '<REVERSED>')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

### 4.3. Quy định Snapshot Dữ liệu Cam kết Bắt buộc
Mọi bảng giao dịch cam kết (Orders, Bookings, Contracts, Invoices, Allocations) phải lưu snapshot bất biến tại thời điểm commit:
- `snapshot_unit_value`: Giá trị định lượng / đơn giá tại thời điểm thực thi (smallest unit hoặc `NUMERIC`).
- `snapshot_currency`: Mã tiền tệ ISO-4217.
- `snapshot_entity_name`: Tên thực thể tại thời điểm thực thi.
- `snapshot_policy_or_terms`: Chính sách/điều khoản áp dụng tại thời điểm xác nhận.

---

## 5. CƠ CHẾ ĐỒNG THỜI & KHÓA PHÂN TÁN TOÀN CỤC (PROFILE A)

### 5.1. Kiến trúc Khóa Đa Tầng
1. **Tầng 1 (Client Debounce)**: Disable nút hành động + debounce `300ms`.
2. **Tầng 2 (Redis Lua Distributed Lock)**: Khóa ngắn hạn (`TTL = 5s`) cho thao tác tranh chấp tài nguyên giới hạn ([redis_lua_concurrency.lua](../../../examples/code_samples/redis_lua_concurrency.lua)).
3. **Tầng 3 (Database Row Lock)**: `SELECT FOR UPDATE` trong Transaction hoặc Optimistic Lock bằng cột `version`.

### 5.2. Chuẩn Idempotency Toàn Cục (`Idempotency-Key`)
Bắt buộc header `Idempotency-Key: <UUIDv4>` cho 100% API `POST`/`PUT`/`PATCH` biến đổi giao dịch ([idempotency_table_schema.sql](../../../examples/code_samples/idempotency_table_schema.sql)):

```sql
CREATE TABLE <IDEMPOTENCY_TABLE> (
    idempotency_key VARCHAR(64) PRIMARY KEY,
    <ACTOR_FK_COL> UUID NOT NULL REFERENCES <ACTOR_TABLE>(id) ON DELETE CASCADE,
    request_path VARCHAR(255) NOT NULL,
    request_params_hash VARCHAR(64) NOT NULL,
    response_code INTEGER NULL,
    response_body JSONB NULL,
    status VARCHAR(32) NOT NULL DEFAULT 'PROCESSING' CHECK (status IN ('PROCESSING', 'COMPLETED', 'FAILED')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    locked_until TIMESTAMPTZ NOT NULL
);
CREATE INDEX idx_<IDEMPOTENCY_TABLE>_lookup ON <IDEMPOTENCY_TABLE> (idempotency_key, <ACTOR_FK_COL>, locked_until);
```

### 5.3. Quy tắc Sắp xếp Khóa Chống Deadlock (`Lock Ordering Rule`)
Khi một transaction khóa >= 2 bản ghi cùng lúc, **bắt buộc sắp xếp tài nguyên theo thứ tự tăng dần của Primary Key** trước khi gọi `SELECT FOR UPDATE` — tuyệt đối không khóa theo thứ tự mảng gửi từ client.
