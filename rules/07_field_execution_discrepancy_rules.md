# Quy Chuẩn 07: Tác Chiến Thực Địa, Xử Lý Biến Động & Quản Lý Dữ Liệu (Field Execution & Reality Protocol)

Tài liệu này định nghĩa các quy tắc thực thi thực tế khi **Tech Lead tạo Task** và khi **Developer / AI Agent triển khai Task** theo Blueprint. Mọi task kỹ thuật trong `docs/tasks/` bắt buộc phải tích hợp và tuân thủ các quy tắc này.

---

## 1. NGUYÊN TẮC QUẢN TRỊ DỮ LIỆU KIỂM THỬ (TEST DATA HYGIENE & PRECONDITIONS)

1. **Vệ sinh dữ liệu kiểm thử (Test Data Cleanup Mandate)**:
   * Mọi dữ liệu do Dev tạo ra trên môi trường (Local, Staging, Preview, UAT) để phục vụ việc kiểm thử (Tài khoản test, Đơn hàng test, Sản phẩm test, Voucher test) **sau khi nghiệm thu xong BẮT BUỘC phải được dọn dẹp**:
     - **Xóa vĩnh viễn (Hard delete / Soft delete)** nếu môi trường cho phép.
     - **Hoặc chuyển về trạng thái `Draft` / `Inactive` / `Archived`** để không hiển thị ra ngoài Storefront / giao diện người dùng cuối.
   * **Nghiêm cấm tuyệt đối**: Để lại dữ liệu rác (*"Test 123"*, *"asdfgh"*, hình ảnh linh tinh) trên môi trường Staging/Live của khách hàng.

2. **Bàn giao điều kiện tiên quyết từ phía Khách hàng (Action Required from Client)**:
   * Nếu tính năng phụ thuộc vào dữ liệu nghiệp vụ thật hoặc cấu hình mà chỉ Khách hàng / Quản trị viên mới có thẩm quyền tạo (Metafields, Cấu hình cổng thanh toán live, Phân quyền đặc thù, Sản phẩm có thuộc tính X):
     - **Không được tự tiện mock cứng trong code** để cho qua bài test.
     - **Bắt buộc khởi tạo mục `Action Required from Client` trong Task**:
       1. Hướng dẫn từng bước cách tạo dữ liệu.
       2. Đường dẫn URL trực tiếp tới trang cấu hình Admin.
       3. Mẫu dữ liệu chuẩn (JSON schema hoặc bảng giá trị hợp lệ).
       4. Lý do kỹ thuật tại sao tính năng cần dữ liệu này để hiển thị.

---

## 2. QUY TẮC KHAI BÁO ĐIỂM NGHẼN NGOẠI VI (BLOCKER ESCALATION PROTOCOL)

1. **Khái niệm Blocker Ngoại vi**:
   * Khi tiến độ của Task bị đình trệ bởi các yếu tố nằm ngoài tầm kiểm soát trực tiếp của Dev:
     - **Do Bên thứ ba (External App / API)**: API đối tác sập, rate limit, schema chưa hoàn thiện, webhook không gửi về.
     - **Do Con người / Quyền hạn (Human / Permission)**: Chưa được cấp API Key, tài khoản Sandbox chưa được kích hoạt, chờ khách hàng phê duyệt nghiệp vụ.

2. **Hành vi bắt buộc khi bị Blocker**:
   * **CẤM IM LẶNG CHỜ ĐỢI** hoặc âm thầm chuyển sang việc khác mà không báo cáo.
   * **CẤM TỰ Ý MOCK DỮ LIỆU ĐỂ BÁO PASS (ZERO FAKE-PASS)** khi môi trường thật chưa chạy được.
   * **Quy trình kích hoạt Blocker**:
     1. Chuyển `Readiness` của task sang `BLOCKED_BY_TASK` / `BLOCKED_BY_CLIENT (OI-xx)` / `BLOCKED_BY_SPIKE`.
     2. Ghi rõ vào `Blocker Escalation Log` trong file task:
        * **Nguồn chặn (Blocker Source)**: App nào hoặc Ai đang chặn.
        * **Bằng chứng kỹ thuật (Machine Evidence)**: Log lỗi cURL, mã HTTP 401/403/500, ảnh chụp màn hình bị chặn.
        * **Hành động cần mở khóa (Action Required)**: Nêu rõ ai cần làm gì để unblock.
        * **Phương án làm song song (Unblock Workaround)**: Đề xuất module/task độc lập khác có thể triển khai trước trong lúc chờ.

---

## 3. CÔ LẬP LỖI TIỀN THÂN & BẢO VỆ VÙNG ẢNH HƯỞNG (PRE-EXISTING DEFECTS & BLAST RADIUS)

1. **Nhận diện Lỗi Tiền thân (Pre-existing Bug)**:
   * Lỗi xuất hiện trên cùng màn hình hoặc luồng người dùng của task hiện tại, nhưng nguyên nhân gốc rễ do mã nguồn cũ đã có từ trước, hoặc do script bên thứ ba chèn vào, **không phải do code mới của task gây ra**.

2. **Nguyên tắc xử lý**:
   * **Bảo toàn Blast Radius**: Không tự ý "tiện tay sửa luôn" nếu việc sửa đó chạm vào core logic toàn cục, gây nguy cơ hồi quy (regression) cho các màn hình khác.
   * **Chứng minh vô can (Proof of Innocence)**:
     - Kiểm tra trên commit trước (`git checkout HEAD~1`) hoặc trên môi trường Live/Production để xác thực lỗi đã tồn tại từ trước.
     - Chụp ảnh/quay log làm bằng chứng.
   * **Ghi nhận & Điều hướng**:
     - Ghi nhận vào mục `Pre-existing / Out-of-Scope Defects` trong file task.
     - Báo PM/Tech Lead mở một ticket riêng biệt để xử lý độc lập.

---

## 4. PHÒNG VỆ CHUẨN MỰC HIỂN NHIÊN (BASELINE COMMON-SENSE GUARDRAILS)

1. **Quy tắc Chuẩn Mực Cao Hơn Spec Cứng (Common Sense Trumps Blind Spec)**:
   * Bản Blueprint hay Spec dù chi tiết đến mấy cũng không thể liệt kê từng dòng lệnh cơ bản. Dev **bắt buộc phải tự giác tuân thủ các chuẩn mực cơ bản của ngành**, ngay cả khi Blueprint không nhắc tới:
     * **Validation dữ liệu**: Kiểm tra rỗng, định dạng email, phone, số âm, độ dài ký tự hợp lệ.
     * **Trạng thái giao diện (4 UI States)**: Luôn có Loading skeleton, Empty state, Error retry, và Success feedback. Phải disable nút submit khi đang gửi để chống bấm đúp.
     * **Bảo mật cơ bản**: Không log mật khẩu, token, thông tin thẻ; escape đầu vào chống XSS/SQLi.
     * **Xử lý mạng**: Bắt timeout và hiển thị thông báo thân thiện khi mất kết nối mạng.
2. **Cấm thoái thác trách nhiệm**:
   * Tuyệt đối nghiêm cấm việc lập luận: *"Tại Blueprint không vẽ Loading / không bảo validate nên tôi không làm"*. Senior Developer phải là người gác cổng chuẩn mực phần mềm.

---

## 5. CƠ CHẾ BÁO LỆCH & ĐỒNG BỘ BLUEPRINT (BLUEPRINT DISCREPANCY & ADR DELTA)

1. **Nhận diện Blueprint Sai lệch hoặc Không Khả Thi**:
   * Trong quá trình code thực tế, nếu phát hiện:
     - API bên thứ ba thực tế không khớp với payload mà Blueprint đã mô tả.
     - Thuật toán hoặc cấu trúc DB trong Blueprint gây nghẽn hiệu năng (Slow query, Deadlock).
     - Thư viện hoặc kiến trúc đề xuất không tương thích với phiên bản runtime thực tế.
2. **Quy trình xử lý Lệch Kiến trúc (ADR Delta Protocol)**:
   * **CẤM NHẮM MẮT LÀM THEO CÁI SAI**: Không được cố đấm ăn xôi viết code theo một bản thiết kế đã chứng minh là lỗi thời hoặc không khả thi.
   * **Lập biên bản `Architecture Discrepancy Note (ADR Delta)` trong Task**:
     1. *Mục Blueprint bị lệch*: Trích dẫn cụ thể Chương và Tiêu mục trong `00_master_architecture.md` / `domains/*.md` *(hoặc `03_blueprint.md` với Tier 1)*.
     2. *Bằng chứng thực nghiệm*: Log máy tính, HTTP response thực tế, hoặc kết quả đo đạc benchmark.
     3. *Đề xuất giải pháp khắc phục*: Trình bày phương án thay thế khả thi hơn.
   * **Đồng bộ ngược (Sync-back)**: Báo cáo Tech Lead phê duyệt, sau đó cập nhật trực tiếp nội dung sửa đổi vào `00_master_architecture.md` / `domains/*.md` *(hoặc `03_blueprint.md` với Tier 1)* để tài liệu luôn sống cùng dự án.
3. **Phản Hồi Về Skill (`Skill Retro Feedback Protocol`)**:
   * Nếu sự cố hoặc phát hiện thực địa không chỉ thuộc dự án hiện tại mà là **lỗ hổng hệ thống của chính quy trình, script hoặc giới hạn nền tảng** (ví dụ: script CI guard hổng trên checkout sạch, thuộc tính nền tảng dễ hiểu nhầm, hoặc lỗi kiểm chứng ở [verify_backlog.py](../scripts/verify_backlog.py)):
   * Ghi 1 dòng ngắn `[SKILL RETRO]` trong mục `Blueprint Discrepancy` của ticket và đưa về cải tiến `techlead-blueprint` ([SKILL.md](../SKILL.md), `adapters/`, `scripts/`) + [CHANGELOG.md](../CHANGELOG.md) sau khi xong task.
4. **Cổng Đồng Bộ Giữa Sprint & Trước Cutover (`Mid-Sprint & Pre-Cutover Living-Blueprint Reconcile`)**:
   * Bất cứ khi nào đóng một `OI-*` / `CF-*`, thay thế thư viện/ứng dụng bên thứ ba giữa sprint, đổi tên file thực thi, hoặc cập nhật kiến trúc rollout (`ADR Supersede`), bắt buộc chạy lại `python3 <SKILL>/scripts/verify_backlog.py --backlog docs/tasks/backlog.md --repo-root . --check-all` *(hoặc `--partner-map docs/tasks/tracker_scope_map.md --repo-root . --check-all`)* để quét sạch mọi dòng `Provisional` cũ trong Hub/Spokes, trạng thái `DRAFT (OI-xx)` hết hạn và đường dẫn file bị trôi trước khi vào UAT/Cutover.

> *Xem thêm phương pháp luận gắn nhãn `[VERIFIED]` / `[SPIKE_REQUIRED]` và quy tắc `Readiness` thật tại [references/reasoning_slicing_rollout.md](../references/reasoning_slicing_rollout.md).*

---

## 6. QUY CHUẨN TRUY VẾT NGUỒN GỐC & PHÂN ĐỊNH TRÁCH NHIỆM (DECISION PROVENANCE & OWNERSHIP PROTOCOL)

Khi ghi nhận các vấn đề kỹ thuật chưa chốt hoặc các hạng mục đang mở (Open Items / Punch List), Tech Lead / AI **bắt buộc phải gắn nhãn quyền sở hữu và dẫn chứng nguồn gốc minh bạch**:

1. **Hệ thống Nhãn Phân định Sở hữu (Ownership Tagging)**:
   * **`WITH CLIENT`**: Hạng mục cần khách hàng ra quyết định, xác nhận phạm vi, cung cấp dữ liệu kinh doanh hoặc ký duyệt ngân sách/hợp đồng.
     - *Bắt buộc khai báo*: Đích danh người chịu trách nhiệm (Client Stakeholder), Ngày cần phản hồi (Deadline), và Rủi ro nếu trễ hạn (Impact).
   * **`WITH PARTNER`**: *(Dự án đa bên)* Hạng mục chờ đối tác triển khai/tích hợp bên ngoài bàn giao dữ liệu, mở quyền hệ thống, chốt ranh giới module hoặc cấp mã đồng bộ commit.
   * **`WITH TEAM` (hoặc `WITH TECHLEAD`)**: Hạng mục thuộc trách nhiệm nội bộ của đội ngũ kỹ thuật.
     - *Bắt buộc khai báo*: Kỹ sư phụ trách, Yêu cầu kỹ thuật cần làm rõ (Spike / Prototype / Schema check).

2. **Tiêu chuẩn Định nghĩa Hoàn tất (What "Done" Looks Like)**:
   * Nghiêm cấm mô tả mơ hồ kiểu: *"Thảo luận với khách"*, *"Kiểm tra lại xem sao"*.
   * Bắt buộc nêu rõ điều kiện máy kiểm tra được hoặc văn bản cụ thể xác nhận trạng thái hoàn tất:
     - Ví dụ: *"Khách hàng gửi văn bản xác nhận chọn Cổng thanh toán A qua email"*, *"Tech Lead chạy lệnh spike FTP thành công và ghi log vào ADR"*, *"Approved UI Design Component (Figma / Mockup / Design System) được cập nhật đủ các trạng thái"*.

3. **Truy vết Nguồn gốc Bằng chứng (Evidence Provenance)**:
   * Mọi quyết định kỹ thuật hoặc thay đổi phương án phải ghi rõ nguồn gốc thông tin:
     - Trích dẫn link cuộc họp (Fireflies / Zoom / Google Meet transcript kèm timestamp).
     - Link tin nhắn trao đổi (Slack / Teams / Telegram message link).
     - Mã ticket quản lý công việc (Jira / Teamwork / ClickUp task ID).
   * Tuyệt đối không ghi nhận các thông tin truyền miệng thiếu kiểm chứng (*"Nghe nói khách muốn thế"*). Nếu là thông tin truyền miệng, bắt buộc phải gắn cờ `UNVERIFIED — NEED WRITTEN CONFIRMATION` (hoặc `Verbal — written confirmation pending`).

4. **Sổ Đăng Ký Câu Hỏi Mở Duy Nhất (`OI-NN`) & Cơ Chế `Provisional` / `NEEDS_CLARIFICATION`**:
   * Mọi điểm chưa chốt phát sinh xuyên suốt Design → Dev → UAT (lệch giữa code hiện tại và spec, câu hỏi chờ khách hàng, điều kiện chưa xác nhận) **bắt buộc đăng ký 1 lần** theo [template_open_items.md](../templates/04_review/template_open_items.md) với mã bất biến `OI-NN` (Tier 1: bảng gọn trong `01_spec.md`; Tier 2–3: `docs/tracking/open_items.md`).
   * Trong `01_spec.md`, `00_master_architecture.md`, `domains/*.md`: **cấm tự bịa giá trị để che khoảng trống** và **cấm chép lại nguyên văn câu hỏi**. Chỉ ghi hành vi tạm thời kèm ID:
     `Provisional: <hành vi tạm thời đang áp dụng> (OI-NN).`
   * Khi `OI-NN` chuyển sang `DECIDED`: ghi ngày + nguồn (`Written` / `Verbal — written confirmation pending`) và thay thế câu `Provisional ... (OI-NN)` bằng quy tắc chính thức trong cùng đợt cập nhật.
   * **Quy tắc cho QA / Testing Agent**: Gặp bất kỳ mục nào còn gắn `(OI-NN)`, bắt buộc đánh dấu test case là `NEEDS_CLARIFICATION (OI-NN)` — cấm tự suy diễn kết quả kỳ vọng.


---

## 7. KIỂM CHỨNG TỰ CHỦ, THỰC DỤNG NON-TECH & BẢO MẬT TÀI LIỆU REPO

1. **Tự Kiểm Chứng Trước Khi Hỏi (`Self-Verifiable First Gate`)**:
   * Trước khi gắn nhãn `WITH CLIENT` cho bất kỳ câu hỏi nào (font, app đang cài, cấu hình DNS/currency hiển thị, `robots.txt` / `/llms.txt`, trang đang 404 hay lỗi JS): Tech Lead / AI **bắt buộc tự kiểm chứng** qua website live, Google Fonts/CDN, Inspect DOM hoặc mã nguồn cũ.
   * Mọi quyết định chọn app kỹ thuật, cấu hình tối ưu hiệu năng hay font công khai đều phân loại **`WITH TEAM`** (đề xuất phương án tối ưu rồi xác nhận một lượt) — **cấm đẩy bài toán kỹ thuật sang khách hàng**. Chỉ giữ `WITH CLIENT` cho **dữ liệu kinh doanh hoặc tài nguyên độc quyền** (bảng giá, email nhận form, số đo nghiệp vụ, media gốc).

2. **Thẩm Định Khả Năng Vận Hành Cho Khách Non-Tech (`Non-Tech Merchant Operability`)**:
   * Với dự án có đội ngũ vận hành phi kỹ thuật (Non-Tech Merchant): **nghiêm cấm** thiết kế quy trình bắt khách lặp tay >= 10 sản phẩm/bản ghi hoặc phụ thuộc quy ước đặt tên file kỹ thuật dễ sai (vd `[SKU]_[Color]_[Index]`).
   * Thay vào đó, **bắt buộc** đề xuất: (a) batch script chuẩn hóa dữ liệu 1 lần do đội ngũ dev thực thi giúp khách, (b) field/cài đặt trực quan trong Admin (`UI Fallback`), và (c) tài liệu SOP 1 trang theo `<PROJECT_LOCALE>` kèm ảnh minh họa.

3. **Bảo Mật Ngữ Cảnh & Đường Dẫn Tương Đối (`Repo Confidentiality & Local-Link Iron Law`)**:
   * **Cấm tuyệt đối** ghi tên dự án/khách hàng khác (kể cả khi dùng để đối chiếu kỹ thuật nội bộ) hoặc đường dẫn tuyệt đối trên máy dev (`/var/www/...`, `/home/...`, `file:///...`) vào bất kỳ file tài liệu hay code nào thuộc git repository bàn giao.
   * Toàn bộ liên kết giữa các file tài liệu trong `docs/` **bắt buộc** dùng relative path (vd `./<TASK_ID>-foundation.md`, `../01_spec.md`) để render sạch trên GitHub/GitLab và không lộ hạ tầng nội bộ.
