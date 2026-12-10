# Mẫu Chuẩn: 02_wbs.md (Bảng Phân Rã Công Việc & Dự Toán Chi Phí 2 Tuyến)

---

# Bảng Phân Rã Công Việc & Dự Toán (2-Track WBS & Lead Time Estimation)
**Tên dự án**: [Tên dự án]  
**Hình thái**: [Greenfield (Mới 100%) / Brownfield (Kế thừa hệ thống cũ)]  
**Lĩnh vực**: [E-commerce / Fintech / SaaS / Logistics / Platform / Khác]  
**Khối lượng**: [Tổng Man-Days] Man-Days | **Thời gian thực tế (Calendar Timeline)**: [Số tuần] tuần  
**Tác giả**: Tech Lead / Project Manager | **Trạng thái**: [APPROVED / REVIEW]

---

## 0. ĐỐI SOÁT NGÂN SÁCH TỪ `project-et` / SOW (CONTRACTUAL BUDGET HANDOFF)

*(Bắt buộc khóa đầu vào từ báo giá đã duyệt bên `project-et` hoặc SOW trước khi chia task ở Chặng 4 — giữ 100% rạch ròi giờ Dev vs QA/PM.)*

| Chỉ số hợp đồng (`project-et` / SOW) | Giờ / Man-Days | Ghi chú đối chiếu |
|---|---:|---|
| **Tổng giờ Dev ký kết (`--dev-budget`)** | `<H_DEV>h` *(BE `<H_BE>h` + FE `<H_FE>h`)* | Dùng làm mẫu số cho [verify_backlog.py](../../scripts/verify_backlog.py) `--dev-budget` *(hoặc `project.json` `budget.devHours`)* |
| **Trần phân bổ Feature Tasks (`<DEV_CAP_PCT>%` Cap — cấu hình theo dự án)** | `<DEV_CAP_PCT% * H_DEV>h` | Cấu hình tại `project.json` (`budget.devCapPct`) hoặc `--max-cap-pct` (mặc định gợi ý `80%` để giữ `20%` cho UAT/Bugfix/Cutover; có thể đặt tới `100%` nếu ngân sách fix bug tách riêng) |
| **Tổng giờ Bottom-Up từ Blueprint** | `<H_BU>h` (`<PCT>%`) | Nếu `H_BU > DEV_CAP_PCT% * H_DEV`: dừng trình 3 lựa chọn Trade-off / Waiver (cấm tự nén) |
| **QA & PM (Tách riêng ngoài Dev Cap)** | `<H_QA>h QA + <H_PM>h PM` | Theo dõi riêng, không tính vào `--dev-budget` |

---

## 1. NGUYÊN TẮC PHÂN BỔ DỰ TOÁN 2 TUYẾN ĐỘC LẬP (THE 2-TRACK PRINCIPLE)

> [!IMPORTANT]
> **PHÂN BIỆT RÀNH MẠCH: MAN-DAYS KHÔNG PHẢI LÀ NGÀY BÀN GIAO THỰC TẾ**:
> 1. **Tuyến 1 - Công sức Thi công Kỹ thuật (Engineering Effort - Man-Days)**:
>    * Dùng để tính toán chi phí nhân sự và năng lực sản xuất của đội ngũ.
>    * Cân đối vai trò **linh hoạt theo Profile / Stack dự án** (tổng 100% — ví dụ Profile A Full-Stack: BE / FE / QA / DevOps-TL; Profile B Storefront: FE-Theme chủ đạo + QA + Setup/Ops).
>    * Dự phòng kỹ thuật Dev (`UAT/Bugfix/Cutover`): theo tỷ lệ đã cấu hình tại `project.json` (`budget.devCapPct`, mặc định gợi ý giữ `20%` khi không tách riêng quỹ fix bug).
> 2. **Tuyến 2 - Độ trễ Ngoại vi & Nút thắt Hành chính (External Lead Time - Calendar Days)**:
>    * Quyết định thời điểm bàn giao thực tế (Go-Live Date).
>    * Bao gồm các yếu tố ngoài tầm kiểm soát của Dev: Phê duyệt Apple/Google Store, Thẩm định KYC cổng thanh toán, Phê duyệt DNS/Cloudflare, Chờ đối tác cấp API Key.
>    * **Nguyên tắc**: Dù dự án chỉ tốn 20 Man-Days code, nhưng nếu chờ KYC cổng thanh toán mất 30 ngày thì thời gian giao hàng thực tế vẫn là 30+ ngày.

---

## 2. TUYẾN 1: MA TRẬN PHÂN RÃ CÔNG VIỆC KỸ THUẬT (ENGINEERING EFFORT)

| Mã Hạng mục | Tên Hạng mục & Nội dung kỹ thuật | Role BE (MD) | Role FE (MD) | Role QA (MD) | Role DevOps/TL (MD) | Tổng Base (MD) | Milestone |
|:---:|---|:---:|:---:|:---:|:---:|:---:|:---:|
| **MOD-01** | **Khởi tạo Nền tảng & Hạ tầng (Foundation & Infra)** | | | | | | |
| `T-01` | Setup Repo/Monorepo, Docker Compose, CI/CD pipeline | `<BE_MD>` | `<FE_MD>` | `<QA_MD>` | `<TL_MD>` | `<ROW_MD>` | `M1` |
| `T-02` | Thiết lập Database Migrations, Seeds, ORM/ACL Layer | `<BE_MD>` | `<FE_MD>` | `<QA_MD>` | `<TL_MD>` | `<ROW_MD>` | `M1` |
| `T-03` | Thiết lập Frontend Shell, Design System & State Store | `<BE_MD>` | `<FE_MD>` | `<QA_MD>` | `<TL_MD>` | `<ROW_MD>` | `M1` |
| **MOD-02** | **Động cơ Nghiệp vụ Lõi & Luồng Người dùng (Core Domain & UI)** | | | | | | |
| `T-04` | `<Động cơ tính toán logic nghiệp vụ & Trạng thái khả dụng>` | `<BE_MD>` | `<FE_MD>` | `<QA_MD>` | `<TL_MD>` | `<ROW_MD>` | `M2` |
| `T-05` | `<Cơ chế khóa tài nguyên / chống xung đột đồng thời>` | `<BE_MD>` | `<FE_MD>` | `<QA_MD>` | `<TL_MD>` | `<ROW_MD>` | `M2` |
| `T-06` | `<Màn hình SCR-01 & SCR-02 danh mục & chi tiết>` | `<BE_MD>` | `<FE_MD>` | `<QA_MD>` | `<TL_MD>` | `<ROW_MD>` | `M2` |
| **MOD-03** | **Bảo mật, Định danh & Tích hợp Dịch vụ Ngoài (Auth & Integrations)** | | | | | | |
| `T-07` | `<Xác thực, Phân quyền & Rate Limiting>` | `<BE_MD>` | `<FE_MD>` | `<QA_MD>` | `<TL_MD>` | `<ROW_MD>` | `M2` |
| `T-08` | `<Giao dịch chính thức, Snapshot & Webhook>` | `<BE_MD>` | `<FE_MD>` | `<QA_MD>` | `<TL_MD>` | `<ROW_MD>` | `M2` |
| **MOD-04** | **Phân hệ Vận hành & Quản trị Hệ thống (Backoffice Portal)** | | | | | | |
| `T-09` | `<Dashboard vận hành, cấu hình & báo cáo>` | `<BE_MD>` | `<FE_MD>` | `<QA_MD>` | `<TL_MD>` | `<ROW_MD>` | `M3` |
| **MOD-05** | **Tối ưu Hóa, An Ninh & Nghiệm Thu (Hardening & Release)** | | | | | | |
| `T-10` | `<Kiểm thử bảo mật, Load test & Cutover>` | `<BE_MD>` | `<FE_MD>` | `<QA_MD>` | `<TL_MD>` | `<ROW_MD>` | `M4` |
| **TỔNG BASE** | **Tổng khối lượng công việc cơ sở** | **`<BASE_BE>`** | **`<BASE_FE>`** | **`<BASE_QA>`** | **`<BASE_TL>`** | **`<BASE_TOTAL>`** | |
| **BUFFER** | **Dự phòng rủi ro kỹ thuật & Hỗ trợ UAT (`<BUFFER_PCT>%`)** | **`<BUF_BE>`** | **`<BUF_FE>`** | **`<BUF_QA>`** | **`<BUF_TL>`** | **`<BUF_TOTAL>`** | |
| **TỔNG CÔNG SỨC**| **Tổng ngân sách Man-Days phê duyệt** | **`<TOT_BE>`** | **`<TOT_FE>`** | **`<TOT_QA>`** | **`<TOT_TL>`** | **`<TOTAL_MD> MD`** | |

---

## 3. TUYẾN 2: LỊCH TRÌNH ĐỘ TRỄ NGOẠI VI & NÚT THẮT HÀNH CHÍNH (LEAD TIME BOTTLENECKS)

| # | Hạng mục phụ thuộc ngoại vi | Bên chịu trách nhiệm | Thời gian chờ ước tính (Calendar Days) | Mức độ rủi ro | Biện pháp giảm thiểu (Mitigation Strategy) |
|:---:|---|---|:---:|:---:|---|
| 1 | **Thẩm định Doanh nghiệp & KYC Cổng thanh toán** | `<Khách hàng & Đối tác Payment>` | **`<X1 – Y1 ngày>`** | `<Cao / TB>` | Khách hàng nộp hồ sơ ngay ngày đầu M1; Dev dùng Mock/Sandbox trong M2. |
| 2 | **Cấp quyền Quản trị DNS / Cloudflare / Server** | `<IT Khách hàng>` | **`<X2 – Y2 ngày>`** | `<Cao / TB>` | Yêu cầu bàn giao credentials trước khi kick-off M1; không trễ qua M2. |
| 3 | **Đăng ký SMS Brandname / Email Domain / Webhook** | `<Nhà cung cấp>` | **`<X3 – Y3 ngày>`** | `<Cao / TB>` | Sử dụng kênh thông báo dự phòng nếu chưa kịp kích hoạt. |
| 4 | **Duyệt ứng dụng App Store / Google Play / Partner App** | `<Store Review>` | **`<X4 – Y4 ngày>`** | `<Cao / TB>` | Chuẩn bị tài khoản test sạch và submit sớm tối thiểu `<N ngày>` trước Go-Live. |
| 5 | **Đối soát & Chuyển đổi Dữ liệu Legacy (Brownfield)** | `<Khách hàng & Team>` | **`<X5 – Y5 ngày>`** | `<Cao / TB>` | Chạy backfill dữ liệu ngầm sớm, không dồn vào tuần Cutover. |

---

## 4. LỘ TRÌNH CỘT MỐC TRIỂN KHAI THỰC TẾ (CRITICAL PATH GANTT)

```mermaid
gantt
    title Lộ trình triển khai thực tế kết hợp Tuyến Kỹ thuật & Tuyến Ngoại vi
    dateFormat  YYYY-MM-DD
    section Ngoại vi (Track 2)
    Nộp hồ sơ KYC Payment & Đối tác       :crit, ext_1, <YYYY-MM-DD>, <N1>d
    IT Khách cấp quyền DNS & Server        :ext_2, <YYYY-MM-DD>, <N2>d
    Submit App Store / Partner Review      :crit, ext_3, <YYYY-MM-DD>, <N3>d
    section Kỹ thuật (Track 1)
    M1: Nền tảng & CSDL cơ sở             :m1, <YYYY-MM-DD>, <N4>d
    M2: Core Engine & Luồng Nghiệp vụ     :m2, after m1, <N5>d
    M3: Backoffice Portal & Báo cáo        :m3, after m2, <N6>d
    M4: Kiểm thử tải, UAT & Go-Live        :m4, after m3, <N7>d
```

* **Quy tắc nghiệm thu tiến độ**: Dự án chỉ được coi là sẵn sàng Go-Live khi **CẢ HAI TUYẾN đều hoàn thành (AND condition)**. Nếu kỹ thuật xong 100% nhưng cổng thanh toán chưa được ngân hàng kích hoạt, dự án chuyển sang trạng thái `PENDING EXTERNAL ACTIVATION`, không tính lỗi trễ hạn cho đội ngũ kỹ thuật.
