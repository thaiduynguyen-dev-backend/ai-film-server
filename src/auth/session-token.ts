import { createHmac, randomBytes, timingSafeEqual } from "node:crypto";
import { Logger } from "@nestjs/common";
import { env } from "../config/env";

/**
 * Cookie phiên do server tự ký (HMAC-SHA256): "<payload base64url>.<chữ ký base64url>".
 * payload = { u: id người dùng, v: sessionVersion lúc cấp, e: hạn (ms) }.
 * Đổi hoặc reset mật khẩu làm sessionVersion tăng lên nên mọi cookie cũ của người đó mất hiệu lực.
 */
export type SessionPayload = { u: string; v: number; e: number };

let secret: Buffer | null = null;
function key(): Buffer {
  if (secret) return secret;
  const s = env().auth.sessionSecret;
  if (s.length >= 32) secret = Buffer.from(s);
  else {
    secret = randomBytes(32);
    new Logger("Auth").warn("SESSION_SECRET chưa đặt (hoặc ngắn hơn 32 ký tự): dùng khóa tạm, mọi người sẽ bị đăng xuất mỗi lần server khởi động lại. Hãy đặt SESSION_SECRET là chuỗi ngẫu nhiên dài.");
  }
  return secret;
}

const sign = (body: string) => createHmac("sha256", key()).update(body).digest("base64url");

export function signSession(p: SessionPayload): string {
  const body = Buffer.from(JSON.stringify(p)).toString("base64url");
  return `${body}.${sign(body)}`;
}

export function readSession(token: string | undefined): SessionPayload | null {
  if (!token || token.length > 1024) return null;
  const [body, sig, extra] = token.split(".");
  if (!body || !sig || extra !== undefined) return null;
  const want = Buffer.from(sign(body));
  const got = Buffer.from(sig);
  if (want.length !== got.length || !timingSafeEqual(want, got)) return null;
  try {
    const p = JSON.parse(Buffer.from(body, "base64url").toString("utf8")) as SessionPayload;
    if (typeof p.u !== "string" || !Number.isInteger(p.v) || typeof p.e !== "number" || p.e <= Date.now()) return null;
    return p;
  } catch {
    return null;
  }
}
