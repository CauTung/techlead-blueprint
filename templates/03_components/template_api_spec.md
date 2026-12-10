# Template Đặc Tả API Endpoint Chuẩn (API Specification Template Phi Dự Án)

> **QUY TẮC SẮT**: Bắt buộc có đầy đủ JSON schema cho cả **Request** và **Response 2xx/4xx/5xx**. Cấm tuyệt đối việc chỉ ghi đường dẫn URL mà không cung cấp cấu trúc body hoặc bỏ qua ma trận mã lỗi.

---

### `<HTTP_METHOD>` `/api/v1/<ENDPOINT_PATH>`

* **Tên nghiệp vụ**: `<TÊN_CHỨC_NĂNG>`
* **Mã Function**: `<FUNCTION_CODE>` (VD: `F-01`, `F-04`)
* **Yêu cầu xác thực**: `Public` | `Token Header (Bearer / API Key)` | `Cookie JWT (User)` | `Cookie JWT (Admin)`
* **Mô tả kỹ thuật**: 1-2 câu giải thích endpoint này làm gì, tác động đến bảng nào trong database hoặc khóa nào trên Redis/Cache.

#### 1. Headers & Parameters
* **Headers**:
  * `Content-Type: application/json`
  * `Authorization: Bearer <token>` *(nếu có)*
  * `X-Correlation-ID: <UUIDv7 / UUIDv4>` *(bắt buộc để truy vết log đầu-cuối)*
  * `Accept-Language: <PROJECT_LOCALE>`
  * `Idempotency-Key: <uuid-v4>` *(bắt buộc với API tạo/biến đổi giao dịch chống double-submit)*
* **Path Parameters**:
  * `{id}`: Mã định danh tài nguyên (UUIDv7 hoặc ULID).
* **Query Parameters**:
  * `limit` (integer, optional, default: 20, max: 100): Số lượng bản ghi trên một trang.
  * `cursor` (string, optional): Con trỏ phân trang Keyset.
  * `filter` (string, optional): Điều kiện lọc tài nguyên.

#### 2. Request Body Schema (JSON)
```json
{
  "field1": "giá_trị_chuỗi",
  "field2": 12345,
  "nestedObject": {
    "subField": true
  }
}
```

#### 3. Response Thành Công (200 OK hoặc 201 Created)
```json
{
  "code": "SUCCESS",
  "data": {
    "id": "<UUID_V7>",
    "status": "COMPLETED",
    "createdAt": "<ISO8601_UTC_TIMESTAMP>"
  }
}
```

#### 4. Ma Trận Mã Lỗi (Error Response Matrix - RFC 7807)

Mọi phản hồi lỗi đều tuân thủ cấu trúc chuẩn Problem Details RFC 7807:

```json
{
  "type": "https://api.domain.com/errors/<ERROR_CODE>",
  "title": "<Short Error Title>",
  "status": 409,
  "code": "ERR_<RESOURCE>_CONFLICT",
  "detail": "<Localized user-facing message per <PROJECT_LOCALE>>",
  "instance": "/api/v1/<endpoint_path>",
  "timestamp": "<ISO8601_UTC_TIMESTAMP>",
  "invalid_params": []
}
```

| Mã HTTP | Mã định danh lỗi (Code) | Nguyên nhân phát sinh | Thông báo hiển thị cho người dùng (`<PROJECT_LOCALE>`) | Dữ liệu chi tiết (Invalid Params) |
|:---:|---|---|---|---|
| **400** | `ERR_VALIDATION_FAILED` | Payload không vượt qua Schema validation | `"<Localized validation error message>"` | `[{ "field": "<field>", "reason": "invalid_format" }]` |
| **401** | `ERR_UNAUTHENTICATED` | Thiếu hoặc hết hạn Access Token | `"<Localized session expired / login required message>"` | `[]` |
| **403** | `ERR_FORBIDDEN_ACCESS` | Người dùng không đủ quyền hạn trên tài nguyên | `"<Localized forbidden access message>"` | `[]` |
| **404** | `ERR_RESOURCE_NOT_FOUND` | Không tìm thấy bản ghi theo ID | `"<Localized resource not found message>"` | `[{ "resource": "entity", "id": "..." }]` |
| **409** | `ERR_RESOURCE_CONFLICT` | Tranh chấp tài nguyên hoặc xung đột trạng thái | `"<Localized conflict retry message>"` | `[{ "conflictField": "status" }]` |
| **422** | `ERR_BUSINESS_RULE_VIOLATED` | Vi phạm quy tắc logic nghiệp vụ `BR-xx` | `"<Localized business rule violation message>"` | `[{ "rule": "BR-xx" }]` |
| **429** | `ERR_RATE_LIMIT_EXCEEDED` | Tần suất gọi API vượt quá hạn mức cho phép | `"<Localized rate limit message>"` | `[{ "retryAfterSeconds": 60 }]` |
| **503** | `ERR_SERVICE_UNAVAILABLE` | Mất kết nối CSDL, Cache hoặc Dịch vụ bên thứ ba | `"<Localized service unavailable retry message>"` | `[]` |
