# Template: Quality Requirements (`architecture/quality_requirements.md`)

> **ÁP DỤNG THEO QUY MÔ (COMPLEXITY TIERING)**:
> * **Tier 1 (< 20 Man-Days)**: Không cần file riêng — giữ mục tiêu định lượng cơ bản trong `01_spec.md` §1.
> * **Tier 2 & Tier 3 (≥ 20 Man-Days)**: Bắt buộc xuất bản tại `architecture/quality_requirements.md` làm **Single Home** cho toàn bộ yêu cầu phi chức năng (NFR).
> * **Nguyên tắc Sắt**: Mọi `QR-<CAT>-NN` **bắt buộc có Target dạng số cụ thể** và **Phương pháp đo kiểm chứng** (`How it is checked`). Không chấp nhận chữ chung chung như *"Nhanh"*, *"An toàn"*, *"Ổn định"*. Mục chưa chốt gắn `Open (OI-NN)`.

---

# Quality Requirements — <TÊN_DỰ_ÁN>

*Trạng thái: `Documented` (đã chốt với khách hàng) · `Proposed` (Tech Lead đề xuất, chờ chốt) · `Open (OI-NN)` (chờ quyết định).*

*(Nếu dự án có phân hệ SaaS-hosted như SaaS Commerce Checkout/Admin/Storefront API, tách rõ các phần thuộc SLA của nền tảng SaaS với các phần do đội ngũ tự xây dựng).*

## 1. Performance & Capacity (`QR-PF`)

| ID | Requirement | Target (Numeric) | How It Is Checked (Measurement Method) | Status |
|---|---|---|---|---|
| `QR-PF-01` | API p95 latency (core read endpoints) | `<= 200 ms` dưới tải bình thường | k6 / Prometheus `http_request_duration_seconds` p95 | `Proposed` |
| `QR-PF-02` | Storefront / Web LCP | Desktop `<= 2.5 s`, Mobile LTE `<= 3.0 s` (75th pct) | Lighthouse / PageSpeed Insights trên 5 lần chạy | `Proposed` |
| `QR-PF-03` | Peak concurrency | `>= <N> CCU`, `<M> req/min`, error rate `< 0.5%` | Load test bằng k6 trên môi trường Staging trước Go-Live | `Open (OI-xx)` |
| `QR-PF-04` | Data growth & archival guardrails | Dự báo `<N> rows/năm`; đánh Partial Index & kích hoạt Partitioning/Archive job khi bảng vượt `<M>M` bản ghi | `EXPLAIN (ANALYZE, BUFFERS)` + kiểm tra retention/archive job trên Staging | `Proposed` |
| `QR-PF-05` | Payload size & Costly-endpoint quota guard | Upload tối đa `<X> MB`, JSON body `<= <Y> KB`; rate limit `<K> req/phút/IP\|actor` cho OTP/SMS/Email/3rd-party API | Integration test vượt ngưỡng trả `413`/`429` chuẩn RFC 7807 | `Proposed` |

## 2. Availability & Recovery (`QR-AV`)

| ID | Requirement | Target (Numeric) | How It Is Checked (Measurement Method) | Status |
|---|---|---|---|---|
| `QR-AV-01` | Core application uptime | `>= 99.9%` hàng tháng | Uptime probe (`/healthz`) + Alert logs | `Documented` |
| `QR-AV-02` | Emergency recovery (RTO / RPO) | `RTO <= 15 phút`, `RPO = 0` cho giao dịch | Diễn tập rollback staging theo Runbook (Rule 13) | `Documented` |
| `QR-AV-03` | Dead Letter Queue (DLQ) alerting | 100% message vào DLQ cảnh báo trong `<= 5 phút` | Đẩy 1 poison message trên Staging và kiểm tra alert | `Proposed` |

## 3. Security (`QR-SC`)

| ID | Requirement | Target (Numeric) | How It Is Checked (Measurement Method) | Status |
|---|---|---|---|---|
| `QR-SC-01` | Transport security | HTTPS only, HSTS, TLS 1.2+ | `curl -I` / SSL Labs check | `Documented` |
| `QR-SC-02` | Inbound webhook signature & replay guard | 100% webhook xác thực HMAC timing-safe + window `<= 300 s`; fail trả `401` | Integration test với chữ ký giả & timestamp quá hạn | `Documented` |
| `QR-SC-03` | Secret hygiene | 0 secret hardcoded trong Git | Secret scan CI (`gitleaks` / `trufflehog`) | `Documented` |

## 4. Privacy & Data Protection (`QR-PV`)

| ID | Requirement | Target (Numeric) | How It Is Checked (Measurement Method) | Status |
|---|---|---|---|---|
| `QR-PV-01` | PII redaction in logs | 0 bản ghi plaintext email/phone/token trong app logs | Log audit & regex check trên staging | `Documented` |
| `QR-PV-02` | Data retention & deletion | Tuân thủ luật sở tại (`<APPLICABLE_PRIVACY_LAW>` — vd: GDPR / APPs / CCPA / luật địa phương) | Schema & deletion job verification | `Open (OI-xx)` |

## 5. Accessibility, Compatibility & Localization (`QR-AX`)

| ID | Requirement | Target (Numeric) | How It Is Checked (Measurement Method) | Status |
|---|---|---|---|---|
| `QR-AX-01` | Accessibility & Touch Targets | WCAG 2.1 AA; touch targets `>= 44x44 px` | axe / Lighthouse accessibility audit + V-02 check | `Documented` |
| `QR-AX-02` | Viewport & Browser Matrix | Mobile `375-767 px`, Tablet `768-1023 px`, Desktop `>= 1024 px` | Browser V-02 matrix (Chrome, Safari iOS/macOS, Edge, Firefox) | `Documented` |
| `QR-AX-03` | Multi-language parity *(nếu có)* | 100% chuỗi giao diện & lỗi có đủ các ngôn ngữ cam kết | Language-switch walkthrough toàn bộ màn hình | `Proposed` |

## 6. Operations & Observability (`QR-OP`)

| ID | Requirement | Target (Numeric) | How It Is Checked (Measurement Method) | Status |
|---|---|---|---|---|
| `QR-OP-01` | Structured logging & Tracing | 100% request & async job mang `X-Correlation-ID` | Log inspection xuyên API → Queue → Worker | `Documented` |
| `QR-OP-02` | Health probes | `/healthz` & `/readyz` phản hồi `< 1 s` | Container orchestrator healthcheck | `Documented` |
