# Template: Risk Register (`tracking/risk_register.md`)

> **ÁP DỤNG THEO QUY MÔ (COMPLEXITY TIERING)**:
> * **Tier 1 (< 20 Man-Days)**: Không cần tạo file riêng.
> * **Tier 2 & Tier 3 (≥ 20 Man-Days)**: Lưu tại `docs/tracking/risk_register.md` (tài liệu vận hành nội bộ, loại trừ khi xuất bản tài liệu gửi khách hàng).
> * **Phân biệt với Open Items (`OI-NN`)**: `OI-NN` là câu hỏi cần quyết định; `R-NN` là điều có thể gây hỏng tiến độ/hệ thống/pháp lý. Một rủi ro cần quyết định bắt buộc link tới `OI-NN` tương ứng.

---

# Risk Register — <TÊN_DỰ_ÁN>

*Cập nhật lần cuối: `YYYY-MM-DD`*

**Mức độ (Severity)**: `HIGH` (ảnh hưởng Go-Live / Tiền bạc / Pháp lý) · `MEDIUM` (cần xử lý có lộ trình) · `LOW` (theo dõi) · `CLOSED` (đã xử lý xong).

| ID | Severity | Rủi ro (Risk & Description) | Tác động (Impact) | Biện pháp giảm thiểu (Mitigation) | Owner | Hạn chót (Deadline) | Linked `OI-NN` / `ADR` |
|:---:|:---:|---|---|---|---|---|---|
| `R-01` | `HIGH` | `<Ví dụ: Bên thứ 3 chưa cấp credentials Production / Sandbox>` | `<Không test được thanh toán E2E trước Go-Live>` | `<Dùng Mock Contract First (Rule 11), chốt mốc cấp trước M3>` | `<Client PM / Tech Lead>` | `<Trước M3 / Go-Live>` | `OI-01` |
| `R-02` | `MEDIUM` | `<Ví dụ: Lệch dữ liệu khi đồng bộ 2 chiều giữa ERP cũ và hệ thống mới>` | `<Sai lệch tồn kho hoặc trạng thái đơn>` | `<Áp dụng ACL + đối soát định kỳ (Rule 08)>` | `<Tech Lead>` | `<Trước UAT>` | `ADR-0002` |
