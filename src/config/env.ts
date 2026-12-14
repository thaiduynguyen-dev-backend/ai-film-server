/* Đọc cấu hình từ biến môi trường (file .env trên server). Không bao giờ ghi key vào mã nguồn. */

const str = (k: string, d = ""): string => (process.env[k] ?? d).trim();
const num = (k: string, d: number): number => {
  const v = Number(process.env[k]);
  return Number.isFinite(v) && process.env[k] !== undefined && process.env[k] !== "" ? v : d;
};
const bool = (k: string, d: boolean): boolean => {
  const v = process.env[k];
  if (v === undefined || v === "") return d;
  return ["1", "true", "yes", "on"].includes(v.toLowerCase());
};
const list = (k: string): string[] =>
  str(k).split(",").map((s) => s.trim().toLowerCase()).filter(Boolean);

export type AuthMode = "bypass" | "firebase";

export function env() {
  const production = str("NODE_ENV") === "production";
  return {
    production,
    port: num("PORT", 4000),
    corsOrigin: list("CORS_ORIGIN"),
    /** Địa chỉ công khai của backend (https://api.ten-mien), dùng làm callback_url cho BytePlus */
    publicBaseUrl: str("PUBLIC_BASE_URL").replace(/\/$/, ""),

    db: {
      type: (str("DB_TYPE", "postgres") === "sqljs" ? "sqljs" : "postgres") as "postgres" | "sqljs",
      url: str("DATABASE_URL"),
      host: str("DB_HOST", "localhost"),
      port: num("DB_PORT", 5432),
      user: str("DB_USER", "postgres"),
      password: str("DB_PASSWORD"),
      name: str("DB_NAME", "afs"),
      ssl: bool("DB_SSL", false),
      /** Mặc định TẮT: cấu trúc bảng do migration (src/migrations) quản, server tự chạy khi khởi động. Chỉ bật cho DB thử bỏ đi được. */
      sync: bool("DB_SYNC", false),
      /** Tự chạy các migration chưa chạy khi server khởi động (bỏ qua nếu DB_SYNC=true). Tắt bằng DB_MIGRATE=false. */
      migrate: bool("DB_MIGRATE", true),
    },

    auth: {
      mode: (str("AUTH_MODE", "firebase") === "bypass" ? "bypass" : "firebase") as AuthMode,
      bypassEmail: str("BYPASS_EMAIL", "dev@local").toLowerCase(),
      bypassName: str("BYPASS_NAME", "Dev (tự cho qua)"),
      adminEmails: list("ADMIN_EMAILS"),
      /** Các tên miền email được phép (ALLOWED_EMAIL_DOMAINS, cách nhau dấu phẩy). Mặc định aficaglobal.com. */
      allowedDomains: (list("ALLOWED_EMAIL_DOMAINS").length ? list("ALLOWED_EMAIL_DOMAINS") : list("ALLOWED_EMAIL_DOMAIN").length ? list("ALLOWED_EMAIL_DOMAIN") : ["aficaglobal.com"]).map((d) => d.replace(/^@/, "")),
      /** Khóa ký cookie phiên. Bắt buộc ở chế độ firebase, đặt chuỗi ngẫu nhiên dài (SESSION_SECRET). */
      sessionSecret: str("SESSION_SECRET"),
      cookieName: str("SESSION_COOKIE_NAME", "afs_session"),
      sessionDays: num("SESSION_DAYS", 5),
      /** Cờ Secure của cookie. Mặc định bật khi NODE_ENV=production; đặt COOKIE_SECURE=false nếu site chạy HTTP thường. */
      cookieSecure: bool("COOKIE_SECURE", production),
      firebase: {
        projectId: str("FIREBASE_PROJECT_ID"),
        clientEmail: str("FIREBASE_CLIENT_EMAIL"),
        privateKey: str("FIREBASE_PRIVATE_KEY").replace(/\\n/g, "\n"),
      },
    },

    r2: {
      accountId: str("R2_ACCOUNT_ID"),
      accessKeyId: str("R2_ACCESS_KEY_ID"),
      secretAccessKey: str("R2_SECRET_ACCESS_KEY"),
      /** Chấp nhận cả R2_BUCKET và R2_BUCKET_NAME */
      bucket: str("R2_BUCKET") || str("R2_BUCKET_NAME"),
      /** Tên miền công khai của bucket (ví dụ https://cdn.ten-mien.com). Có thì ảnh xem và đính kèm qua đây, không cần ký link. */
      publicDomain: str("R2_PUBLIC_DOMAIN").replace(/\/$/, ""),
      /** Tùy chọn: địa chỉ S3 khác (MinIO, máy chủ thử). Bỏ trống thì dùng địa chỉ R2 theo account id. */
      endpoint: str("R2_ENDPOINT").replace(/\/$/, ""),
    },

    /**
     * Thư viện asset của BytePlus (đăng ký ảnh thành asset-id, dùng `asset://ID` làm tham chiếu). API này chỉ nhận khóa IAM Access Key (AK/SK), không dùng ARK_API_KEY.
     * Nhóm asset tạo tự động ở lần đăng ký đầu; đặt BYTEPLUS_ASSET_GROUP_ID để dùng nhóm có sẵn.
     */
    byteplus: {
      accessKey: str("BYTEPLUS_ACCESS_KEY"),
      secretKey: str("BYTEPLUS_SECRET_KEY"),
      region: str("BYTEPLUS_REGION", "ap-southeast-1"),
      host: str("BYTEPLUS_OPENAPI_HOST", "ark.ap-southeast-1.byteplusapi.com"),
      groupId: str("BYTEPLUS_ASSET_GROUP_ID"),
      project: str("BYTEPLUS_PROJECT", "default"),
    },

    ark: {
      apiKey: str("ARK_API_KEY"),
      baseUrl: str("ARK_BASE_URL", "https://ark.ap-southeast.bytepluses.com/api/v3").replace(/\/$/, ""),
      /** Model tạo ảnh (Seedream). Mặc định 5.0 lite: ảnh có mặt người từ text-to-image của 5.0 lite/pro/flash được Seedance tin cậy, 5.5 thì chưa. */
      imageModel: str("ARK_IMAGE_MODEL", "seedream-5-0-lite-260128"),
      maxConcurrency: num("ARK_MAX_CONCURRENCY", 3),
      pollSeconds: num("ARK_POLL_SECONDS", 10),
      /** Chuỗi bí mật gắn vào callback_url để chặn người lạ gọi giả */
      callbackSecret: str("ARK_CALLBACK_SECRET"),
      /** Cách viết tên tài sản trong prompt khi gửi: "bracket" đổi @Mara thành [Image 1] (UNVERIFIED, cần thử thật), "keep" giữ nguyên @Mara */
      mentionStyle: (str("ARK_MENTION_STYLE", "bracket") === "keep" ? "keep" : "bracket") as "bracket" | "keep",
    },

    /**
     * Agent viết kịch bản: hai vai (viết, review) mỗi vai chọn một model của Anthropic hoặc OpenAI. Thiếu key thì chạy mô phỏng (không gọi API, không tốn tiền).
     * AGENT_MODELS thêm model vào danh sách chọn, cách nhau bằng dấu phẩy, dạng `nhà_cung_cấp:mã_model:giá_input:giá_output` (USD mỗi triệu token),
     * ví dụ `openai:ten-model:2:8`. Model Claude có sẵn giá mặc định. Không nhập giá thì không tính tiền.
     */
    agent: {
      anthropicKey: str("ANTHROPIC_API_KEY"),
      openaiKey: str("OPENAI_API_KEY"),
      models: str("AGENT_MODELS"),
      /** Vai mặc định, dạng `nhà_cung_cấp:mã_model` */
      writer: str("AGENT_WRITER", "anthropic:claude-opus-5-5"),
      reviewer: str("AGENT_REVIEWER"),
      /** Dừng khi tổng chi một lần chạy vượt mức này (USD). Chỉ có tác dụng khi đã nhập giá. */
      maxUsd: num("AGENT_MAX_USD", 3),
      maxRounds: num("AGENT_MAX_ROUNDS", 2),
    },

    tools: {
      pythonBin: str("PYTHON_BIN", process.platform === "win32" ? "python" : "python3"),
      ffmpegBin: str("FFMPEG_BIN", "ffmpeg"),
      /** Thư mục skill dựng phim mặc định (ver 35). Mặc định nằm trong repo: server/skills (tạm thời, sẽ tách riêng sau). */
      skillsDir: str("SKILLS_DIR") || "skills/dung-phim-seedance-ver-35",
    },
  };
}

export type Env = ReturnType<typeof env>;
