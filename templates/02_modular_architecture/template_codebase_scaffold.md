# Template: Codebase Scaffold Layout (Bản Đồ Cấu Trúc Mã Nguồn Dự Án Mẫu)

File này là mẫu chuẩn định hình sẵn cây thư mục mã nguồn thực tế khi triển khai từ Blueprint sang Codebase, giúp Developer và AI Coding Agent bắt tay vào gõ code mà không làm xáo trộn kiến trúc Modular Monolith và Clean Architecture.
Tài liệu lưu tại: `docs/codebase_scaffold.md`.

---

# BẢN ĐỒ CẤU TRÚC MÃ NGUỒN: <TÊN_DỰ_ÁN>

* **Mô hình kiến trúc:** Modular Monolith (Clean / Hexagonal Architecture) hoặc Multi-Repo Phân Tách
* **Ngôn ngữ & Runtime:** TypeScript (Node.js 20+ / Bun) | Go | Python | Java
* **Quản lý Monorepo:** Turborepo / pnpm workspaces (nếu chung repo Web + Mobile + Backend)

---

## 0. BẢN ĐỒ MULTI-REPOSITORY (TÙY CHỌN — CHỈ DÙNG KHI DỰ ÁN TÁCH NHIỀU REPO)

*(Bỏ qua mục này nếu dự án dùng Single Repo / Monorepo. Nếu dự án tách riêng Storefront, Backoffice, Middleware, Docs, Testing... bắt buộc liệt kê tại đây để tránh lạc nhánh và lệch tài liệu giữa các repo):*

| Thành phần (Component) | Repo nội bộ (Internal) | Mirror khách hàng (nếu có) | Tech Stack | Quy ước Branch (`main`/`develop`/feature) | Vị trí tài liệu code-level |
|---|---|---|---|---|---|
| `<Storefront / Web>` | `<org/web-app>` | `<client-org/web-app>` | `<Next.js / Hydrogen>` | `main` (prod), `develop` (dev) | `AGENTS.md`, `README.md` |
| `<Middleware / API>` | `<org/api-service>` | `—` | `<TypeScript / Go>` | `main`, `feature/<TASK_ID>` | `AGENTS.md`, `docs/architecture.md` |
| `<Project Docs>` | `<org/project-document>` | `—` | `Markdown` | `main` | `AGENTS.md` (Project-level only) |

---

## 1. CÂY THƯ MỤC GỐC DỰ ÁN (PROJECT ROOT LAYOUT)

```
<project_root>/
├── docs/                                  # Toàn bộ hồ sơ kỹ thuật & kiến trúc
│   ├── 01_spec.md                         # Đặc tả yêu cầu & Business Rules
│   ├── 02_wbs.md                          # WBS 2 tuyến
│   ├── architecture/                      # Hồ sơ kiến trúc chuẩn Hub-and-Spoke
│   │   ├── 00_master_architecture.md      # The Hub (C4, Central DDL/Metadata, Global Locks)
│   │   ├── quality_requirements.md        # NFRs (QR-*)
│   │   ├── contracts/shared_registry.md   # Universal DTOs & Headers dùng chung
│   │   ├── decisions/                     # ADR-NNNN-<slug>.md
│   │   └── domains/<domain_slug>.md       # Domain Spokes chi tiết
│   ├── tasks/                             # Danh mục task thi công chi tiết (<TASK_ID>-<slug>.md)
│   ├── tracking/                          # open_items.md, design_flags.md, risk_register.md
│   └── change_requests/                   # Lưu vết các yêu cầu thay đổi từ khách
├── docker-compose.yml                     # Hạ tầng cục bộ (<DB>, <Cache>, <Queue> — Profile A/C)
├── project.json                           # Cấu hình máy đọc duy nhất (prefix, budget, platform)
├── .env.example                           # Mẫu biến môi trường an toàn (Không chứa secret thật)
├── .gitignore                             # Chặn .env, node_modules, build artifacts
└── package.json                           # Scripts quản trị dự án (hoặc config tương ứng stack)
```

---

## 2. CẤU TRÚC THƯ MỤC BACKEND (MODULAR CLEAN ARCHITECTURE)

Toàn bộ logic nghiệp vụ được đóng gói độc lập theo từng Domain Module trong `src/modules/`:

```
backend/src/
├── config/                                # Cấu hình môi trường & Thẩm định an toàn (Rule 12)
│   ├── env.schema.ts                      # Zod schema validation Crash-Fast khi boot
│   └── index.ts                           # Export type-safe Env object
│
├── core/                                  # Nền tảng hạ tầng dùng chung toàn hệ thống
│   ├── database/                          # Kết nối PostgreSQL, Connection Pool, Base Repository
│   │   ├── migrations/                    # File SQL migrations tuần tự (Expand & Contract)
│   │   └── seeds/                         # Scripts nạp dữ liệu mồi (Rule 10 & Seed Matrix)
│   ├── logger/                            # Structured JSON Logger kèm X-Correlation-ID middleware
│   ├── errors/                            # Lớp đối tượng lỗi chuẩn RFC 7807 (ProblemDetailsError)
│   ├── queue/                             # Kết nối Message Queue & Base Worker Abstract Class
│   └── middleware/                        # Auth Guard, Rate Limiter, Timeout Budget
│
├── modules/                               # CÁC BOUNDED CONTEXT (TƯƠNG ỨNG TỪNG DOMAIN SPOKE)
│   ├── <domain_slug>/                     # Ví dụ: modules/billing/ hoặc modules/identity/
│   │   ├── domain/                        # [TẦNG 1 - CORE]: Entities, Value Objects, Domain Events
│   │   │   ├── entities/                  # Định nghĩa Entity thuần túy, Invariants
│   │   │   ├── events/                    # Event Definitions (ví dụ: OrderPaidEvent)
│   │   │   └── repositories/              # Repository Interfaces (Hợp đồng cổng ra)
│   │   │
│   │   ├── application/                   # [TẦNG 2 - USE CASES]: Điều phối luồng dữ liệu
│   │   │   ├── use-cases/                 # Xử lý Command & Query (ví dụ: CreateOrderUseCase)
│   │   │   ├── dtos/                      # Request DTO, Response DTO nội bộ module
│   │   │   └── handlers/                  # Event Handlers lắng nghe từ Queue nội bộ
│   │   │
│   │   ├── infrastructure/                # [TẦNG 3 - ADAPTERS]: Triển khai CSDL & Ngoại vi
│   │   │   ├── persistence/               # Database Repository Implementations (SQL/ORM)
│   │   │   ├── external/                  # Gọi dịch vụ bên thứ ba (SMS, Payment Gateway SDK)
│   │   │   └── workers/                   # Triển khai Background Worker nhận job từ Queue
│   │   │
│   │   └── presentation/                  # [TẦNG 4 - GIAO DIỆN]: Tiếp nhận Request
│   │       ├── controllers/               # HTTP Controllers (REST / Webhook)
│   │       ├── routes/                    # Route registration
│   │       └── validations/               # Zod validation schema cho payload client
│   │
│   └── <another_domain_slug>/             # Module domain độc lập tiếp theo
│
└── app.ts                                 # Khởi tạo Express/Fastify/Nest, đăng ký module routes
```

---

## 3. CẤU TRÚC THƯ MỤC FRONTEND (VÍ DỤ THAM KHẢO — NEXT.JS APP ROUTER / TÙY CHỌN THEO STACK)

```
frontend/src/
├── app/                                   # Định tuyến Next.js App Router (Tương ứng Screen Inventory)
│   ├── (auth)/                            # Group route xác thực: login, register
│   ├── (dashboard)/                       # Group route quản trị: dashboard, settings
│   └── layout.tsx                         # Root Layout
├── components/                            # Thư viện giao diện UI
│   ├── ui/                                # Atomic components (Button, Input, Modal, Skeleton)
│   └── shared/                            # Header, Footer, Sidebar, Navigation
├── modules/                               # UI & Logic theo từng Bounded Context
│   └── <domain_slug>/
│       ├── components/                    # Component chuyên biệt của domain
│       ├── hooks/                         # React Query / SWR hooks gọi API domain
│       └── types/                         # Interfaces TypeScript đồng bộ từ Shared Registry
└── lib/                                   # Utilities, API Client (Axios/Fetch), Zod helpers
```

---

## 4. BA NGUYÊN TẮC CỐT LÕI GIỮ SẠCH CODEBASE (CODEBASE BOUNDARY RULES)

1. **Nguyên Tắc Phụ Thuộc Hướng Tâm (Dependency Rule)**:
   * Tầng `domain/` tuyệt đối không được phép `import` bất kỳ thứ gì từ `infrastructure/` hoặc `presentation/`.
2. **Cấm Gọi Chéo Bảng CSDL (Zero Cross-Module DB Coupling)**:
   * Module A tuyệt đối không được phép truy vấn trực tiếp vào bảng thuộc quyền sở hữu của Module B. Mọi giao tiếp liên Domain phải thông qua **Domain Service Interface** hoặc **Domain Event**.
3. **Mọi Tác Vụ Bất Đồng Bộ Đều Qua Queue**:
   * Khi hoàn tất một nghiệp vụ: Dispatch một Domain Event vào Queue nội bộ để Worker tương ứng xử lý, không gọi chuỗi hàm bất tận gây rò rỉ bộ nhớ.
