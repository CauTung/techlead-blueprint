# Mẫu Chuẩn: ADR (Architecture Decision Record Phi Dự Án)

---

# Hồ Sơ Quyết Định Kiến Trúc (ADR-[MÃ SỐ])
**Tiêu đề**: [Tên quyết định kỹ thuật - ví dụ: Lựa chọn Kiến trúc Hệ thống / Cơ sở Dữ liệu / Cơ chế Xử lý Hàng đợi / Chiến lược Khóa]  
**Ngày lập**: YYYY-MM-DD | **Tác giả**: Tech Lead / Principal Architect  
**Trạng thái**: [PROPOSED / ACCEPTED / SUPERSEDED / REJECTED] | **Độ tin cậy (Epistemic Tag)**: [VERIFIED / SPIKE_REQUIRED / PROVISIONAL]  
**Thay thế / Bị thay thế (Superseded by)**: [N/A hoặc ADR-NNNN]

---

## 1. BỐI CẢNH & PHÁT BIỂU VẤN ĐỀ (CONTEXT & PROBLEM STATEMENT)
* **Vấn đề kỹ thuật**: [Mô tả chi tiết bài toán cần giải quyết, bối cảnh tải, yêu cầu nghiệp vụ và các ràng buộc kỹ thuật]
* **Yêu cầu phi chức năng (NFRs)**:
  * [NFR 1: Hiệu năng / Thời gian phản hồi - ví dụ: Latency < 50ms cho các thao tác thời gian thực]
  * [NFR 2: Khả năng chịu tải - ví dụ: Chịu tải đồng thời tối thiểu N requests/second]
  * [NFR 3: Chi phí & Độ phức tạp vận hành - ví dụ: Tối ưu chi phí hạ tầng Cloud trong giai đoạn MVP]

---

## 2. CÁC PHƯƠNG ÁN ĐÃ CÂN NHẮC (OPTIONS CONSIDERED)

### Phương án A: [Tên phương án A - Phương án được đề xuất chính]
* **Mô tả kỹ thuật**: [Cách thức triển khai, công nghệ hoặc mô hình kiến trúc đề xuất]
* **Ưu điểm**:
  * [Ưu điểm 1: ví dụ Tốc độ xử lý cao, độ trễ cực thấp]
  * [Ưu điểm 2: ví dụ Cộng đồng hỗ trợ mạnh, hệ sinh thái phong phú]
  * [Ưu điểm 3: ví dụ Tương thích cao với định hướng mở rộng của hệ thống]
* **Nhược điểm & Đánh đổi (Trade-offs)**:
  * [Đánh đổi 1: ví dụ Đòi hỏi thêm chi phí hạ tầng hoặc tài nguyên máy chủ]
  * [Đánh đổi 2: ví dụ Cần kiểm soát rủi ro về tính nhất quán dữ liệu]

### Phương án B: [Tên phương án B - Phương án thay thế / đối trọng]
* **Mô tả kỹ thuật**: [Cách thức triển khai của phương án thay thế]
* **Ưu điểm**:
  * [Ưu điểm 1: ví dụ Tận dụng hạ tầng hiện có, không phát sinh dịch vụ mới]
  * [Ưu điểm 2: ví dụ Đơn giản trong giai đoạn ban đầu]
* **Nhược điểm & Đánh đổi (Trade-offs)**:
  * [Đánh đổi 1: ví dụ Khó scale khi lưu lượng tăng đột biến]
  * [Đánh đổi 2: ví dụ Tiềm ẩn nguy cơ thắt cổ chai tài nguyên]

---

## 3. QUYẾT ĐỊNH CUỐI CÙNG & LÝ DO (DECISION & RATIONALE)
* **Phương án được chọn**: **Phương án [A / B]**.
* **Lý do quyết định**: [Giải thích rõ ràng tại sao phương án này tối ưu nhất dựa trên các tiêu chí kỹ thuật, nguồn lực team và mục tiêu dài hạn của dự án].

---

## 4. HỆ QUẢ KỸ THUẬT (CONSEQUENCES)
* **Tác động tích cực**:
  * [Lợi ích cụ thể đối với hệ thống, đội ngũ phát triển và người dùng cuối].
* **Biện pháp phòng ngừa rủi ro phát sinh**:
  * [Các giải pháp thiết kế hoặc cơ chế bảo vệ bổ sung để triệt tiêu các nhược điểm của phương án được chọn].
