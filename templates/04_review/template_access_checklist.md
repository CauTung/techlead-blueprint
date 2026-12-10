# Template: Access & Credentials Checklist (`tracking/access_checklist.md`)

> **ÁP DỤNG THEO QUY MÔ (COMPLEXITY TIERING)**:
> * **Tier 1 (< 20 Man-Days)**: Không bắt buộc.
> * **Tier 2 & Tier 3 (≥ 20 Man-Days)**: Lưu tại `docs/tracking/access_checklist.md` (tài liệu nội bộ, loại trừ khi xuất bản cho khách).
> * **QUY TẮC BẢO MẬT TUYỆT ĐỐI**: File này **CHỈ ghi trạng thái bàn giao và người giữ quyền** (`RECEIVED`, `PARTIAL`, `NOT_RECEIVED`). **NGHIÊM CẤM TUYỆT ĐỐI** dán bất kỳ mật khẩu, API key, token, private key hay secret thật nào vào tài liệu này.

---

# Access & Credentials Checklist — <TÊN_DỰ_ÁN>

*Cập nhật lần cuối: `YYYY-MM-DD`*

**Trạng thái**: `RECEIVED` (đã nhận đủ) · `PARTIAL` (thiếu quyền/môi trường) · `NOT_RECEIVED` (chưa có).

## 1. Hạ tầng Cloud & Hosting

| Hệ thống (System) | Quyền / Credential cần thiết | Status | Ngày nhận | Người giữ (Holder) | Ghi chú |
|---|---|---|---|---|---|
| `<AWS / GCP / Cloudflare>` | `<IAM Role deploy Staging/Prod, Secrets Manager read>` | `PARTIAL` | `YYYY-MM-DD` | `<Tech Lead>` | `<Chưa có quyền đọc DNS / Prod env>` |

## 2. Cơ sở dữ liệu & Mạng nội bộ

| Hệ thống (System) | Quyền / Credential cần thiết | Status | Ngày nhận | Người giữ (Holder) | Ghi chú |
|---|---|---|---|---|---|
| `<DB Staging / Prod / VPN>` | `<VPN profile, runtime DB role, migration role>` | `NOT_RECEIVED` | `—` | `<Client Infra>` | `<Cần mở firewall trước M2 (OI-xx)>` |

## 3. Dịch vụ Bên thứ ba / Nền tảng SaaS

| Hệ thống (System) | Quyền / Credential cần thiết | Status | Ngày nhận | Người giữ (Holder) | Ghi chú |
|---|---|---|---|---|---|
| `<Payment / ERP / SaaS Admin>` | `<Sandbox keys, Webhook signing secret, Admin staff access>` | `RECEIVED` | `YYYY-MM-DD` | `<Tech Lead>` | `<Lưu giá trị thật trong Secret Store>` |

## 4. Source Control & CI/CD

| Hệ thống (System) | Quyền / Credential cần thiết | Status | Ngày nhận | Người giữ (Holder) | Ghi chú |
|---|---|---|---|---|---|
| `<GitHub / GitLab>` | `<Repo push access, CI environment secrets permission>` | `RECEIVED` | `YYYY-MM-DD` | `<Team>` | `<Cấm nhúng PAT vào git remote>` |
