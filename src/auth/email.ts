import { env } from "../config/env";

/** Độ dài tối đa của một địa chỉ email theo chuẩn (RFC 5321). */
export const MAX_EMAIL = 254;

/**
 * Chuẩn hóa email: bỏ khoảng trắng hai đầu, chữ thường.
 * Trả null nếu không hợp lệ: không phải chuỗi, rỗng, dài quá 254 ký tự, có khoảng trắng bên trong,
 * hoặc không có đúng một dấu @ với hai phần không rỗng.
 */
export function normalizeEmail(raw: unknown): string | null {
  if (typeof raw !== "string") return null;
  const e = raw.trim().toLowerCase();
  if (!e || e.length > MAX_EMAIL || /\s/.test(e)) return null;
  const parts = e.split("@");
  if (parts.length !== 2 || !parts[0] || !parts[1]) return null;
  return e;
}

/**
 * So khớp NGUYÊN phần sau dấu @ với danh sách domain được phép (ALLOWED_EMAIL_DOMAINS).
 * Nên a@aficaglobal.com.evil.com, a@sub.aficaglobal.com, email có hai dấu @ đều không qua.
 * Email phải đã qua normalizeEmail.
 */
export function isAllowedEmail(email: string, domains: string[] = env().auth.allowedDomains): boolean {
  const parts = email.split("@");
  if (parts.length !== 2) return false;
  return domains.includes(parts[1]);
}
