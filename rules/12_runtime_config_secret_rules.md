# Quy Chuẩn 12: Quản Trị Cấu Hình Runtime & Quản Lý Secret (Runtime Configuration & Crash-Fast Secret Validation)

Tài liệu này định nghĩa các quy chuẩn bắt buộc nhằm xóa bỏ 100% lỗi runtime do cấu hình môi trường gây ra (lệch biến, sai kiểu dữ liệu, thiếu secret) và bảo vệ tuyệt đối an toàn thông tin khi triển khai hệ thống.

> [!NOTE]
> **Phạm vi áp dụng theo Archetype**: Áp dụng cho **Profile A** và tầng Backend/Middleware của **Profile C** (Node/Python/Go/... tùy tech stack). Dự án **Profile B (Storefront thuần)** áp dụng phần Secret Hygiene (§3) cho CI/CD secrets & theme tokens.

---

## 1. NGUYÊN TẮC THIẾT KẾ CẤU HÌNH (THE 12-FACTOR APP PRINCIPLES)

1. **Phân Tách Tuyệt Đối Giữa Code Và Config (Strict Separation)**:
   * Mã nguồn ứng dụng (Codebase) phải hoàn toàn trung lập với môi trường. Bắt buộc có thể build một Docker Image duy nhất và chạy trơn tru trên cả `Local`, `Staging`, và `Production` chỉ bằng cách thay đổi Biến Môi Trường (Environment Variables).
   * Nghiêm cấm hardcode URL, Database connection string, Port, hoặc API Key bên trong code logic.

2. **Nguyên Tắc "Sập Nhanh Để Tự Vệ" (Crash-Fast at Boot)**:
   * Khi ứng dụng khởi động (Boot phase), việc đầu tiên trước khi kết nối Database hay lắng nghe HTTP Port là **Thẩm định toàn bộ biến môi trường qua Schema Validation**.
   * Nếu thiếu bất kỳ biến bắt buộc nào hoặc giá trị sai định dạng (ví dụ: `PORT` không phải là số nguyên, `JWT_SECRET` quá ngắn $< 32\text{ ký tự}$): **ỨNG DỤNG BẮT BUỘC PHẢI THOÁT NGAY LẬP TỨC (non-zero exit code / `process.exit(1)`)** kèm thông báo lỗi rõ ràng. Tuyệt đối không để ứng dụng chạy dở dang rồi crash ngẫu nhiên giữa chừng khi phục vụ người dùng.

---

## 2. QUY CHUẨN VALIDATION BIẾN MÔI TRƯỜNG BẰNG SCHEMA

Mọi dịch vụ Backend và Worker bắt buộc phải có file validation schema khi boot (`<ENV_SCHEMA_FILE>` — ví dụ Zod, Pydantic Settings, Envalid tùy tech stack) định nghĩa kiểu dữ liệu chặt chẽ:

```typescript
// Minh họa TypeScript + Zod (điều chỉnh tương đương cho Python/Go/PHP/...)
import { z } from 'zod';

export const EnvSchema = z.object({
  NODE_ENV: z.enum(['development', 'test', 'staging', 'production']).default('development'),
  PORT: z.coerce.number().int().positive().default(3000),
  DATABASE_URL: z.string().url(),        // Khớp protocol CSDL dự án (<DB_PROTOCOL>)
  CACHE_URL: z.string().url().optional(),
  JWT_ACCESS_SECRET: z.string().min(32, 'JWT_ACCESS_SECRET must be >= 32 characters'),
  THIRD_PARTY_API_KEY: z.string().min(1, 'Missing required third-party API key'),
  THIRD_PARTY_WEBHOOK_SECRET: z.string().min(16, 'Webhook secret too short'),
  LOG_LEVEL: z.enum(['debug', 'info', 'warn', 'error']).default('info'),
});

export type Env = z.infer<typeof EnvSchema>;

export function validateEnv(): Env {
  const result = EnvSchema.safeParse(process.env);
  if (!result.success) {
    console.error('[FATAL] Invalid runtime environment configuration:');
    console.error(JSON.stringify(result.error.format(), null, 2));
    process.exit(1);
  }
  return result.data;
}
```

---

## 3. QUY CHUẨN AN TOÀN VÀ VỆ SINH SECRET (SECRET HYGIENE)

1. **Quy Tắc Quản Lý File `.env`**:
   * File `.env`, `.env.local`, `.env.production` **BẮT BUỘC PHẢI NẰM TRONG `.gitignore`**. Nghiêm cấm commit file chứa secret thật lên git repository dưới mọi hình thức.
   * Dự án bắt buộc phải có file **`.env.example`** lưu trên git: Chứa đầy đủ danh mục tất cả các biến môi trường kèm giá trị mẫu an toàn và mô tả ngắn gọn.
2. **Quản Lý Secret Trên Production & CI/CD**:
   * Không lưu secret trong file text trên server. Sử dụng các dịch vụ quản lý secret chuyên dụng:
     - Cloud Native: AWS Secrets Manager, Google Secret Manager, HashiCorp Vault.
     - CI/CD & Hosting: GitHub Secrets, Doppler, Infisical, hoặc Docker Secrets.
3. **Quy Chuẩn Che Dấu Thông Tin Nhạy Cảm (Redaction)**:
   * Khi ứng dụng in cấu hình khi khởi động (để debug): Toàn bộ trường chứa từ khóa `SECRET`, `PASSWORD`, `TOKEN`, `KEY` bắt buộc phải được che giấu:
     ```
     DATABASE_URL: postgresql://admin:******@db.prod.internal:5432/main_db
     JWT_ACCESS_SECRET: [REDACTED]
     ```
