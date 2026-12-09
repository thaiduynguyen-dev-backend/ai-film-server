import { Injectable, Logger, UnauthorizedException } from "@nestjs/common";
import { createPublicKey, createVerify, type KeyObject } from "node:crypto";
import { env } from "../config/env";

export type GoogleClaims = { uid: string; email: string; name?: string; picture?: string };

const CERTS_URL = "https://www.googleapis.com/robot/v1/metadata/x509/securetoken@system.gserviceaccount.com";
const SKEW_S = 60; // cho phép lệch đồng hồ 60 giây

const b64json = (s: string): Record<string, unknown> => JSON.parse(Buffer.from(s, "base64url").toString("utf8"));
const bad = (why: string) => new UnauthorizedException(`Token Google không hợp lệ (${why}).`);

/**
 * Kiểm ID token Firebase (đăng nhập Google) hoàn toàn ở server, không tin client:
 *  - chữ ký RS256 phải khớp khóa công khai hiện hành của Google (chọn theo `kid`);
 *  - `aud` phải đúng project Firebase của mình, `iss` đúng nơi phát hành của project đó;
 *  - còn hạn (`exp`), thời điểm phát hành hợp lệ (`iat`, `auth_time` không nằm ở tương lai);
 *  - phải đăng nhập bằng google.com và email đã được Google xác minh.
 * Domain công ty và việc email đã có tài khoản do AuthService kiểm tiếp.
 */
@Injectable()
export class GoogleVerifierService {
  private readonly log = new Logger("GoogleVerifier");
  private keys = new Map<string, KeyObject>();
  private keysExpire = 0;
  private lastRefetch = 0;

  async verify(idToken: string): Promise<GoogleClaims> {
    const projectId = env().auth.firebase.projectId;
    if (!projectId) throw new UnauthorizedException("Server chưa cấu hình Firebase (FIREBASE_PROJECT_ID).");

    const parts = typeof idToken === "string" ? idToken.split(".") : [];
    if (parts.length !== 3) throw bad("sai định dạng");
    let header: Record<string, unknown>, p: Record<string, unknown>;
    try {
      header = b64json(parts[0]);
      p = b64json(parts[1]);
    } catch {
      throw bad("sai định dạng");
    }

    if (header.alg !== "RS256") throw bad("thuật toán ký không đúng");
    if (typeof header.kid !== "string" || !header.kid) throw bad("thiếu kid");

    const key = await this.keyFor(header.kid);
    if (!key) throw bad("không có khóa công khai khớp");
    const ok = createVerify("RSA-SHA256").update(`${parts[0]}.${parts[1]}`).verify(key, Buffer.from(parts[2], "base64url"));
    if (!ok) throw bad("chữ ký sai");

    const now = Math.floor(Date.now() / 1000);
    if (p.aud !== projectId) throw bad("không cấp cho project này");
    if (p.iss !== `https://securetoken.google.com/${projectId}`) throw bad("nơi phát hành không đúng");
    if (typeof p.exp !== "number" || p.exp <= now) throw bad("đã hết hạn");
    if (typeof p.iat !== "number" || p.iat > now + SKEW_S) throw bad("thời điểm phát hành không hợp lệ");
    if (typeof p.auth_time !== "number" || p.auth_time > now + SKEW_S) throw bad("thời điểm đăng nhập không hợp lệ");
    if (typeof p.sub !== "string" || !p.sub || p.sub.length > 128) throw bad("thiếu người dùng");

    const fb = p.firebase as { sign_in_provider?: unknown } | undefined;
    if (fb?.sign_in_provider !== "google.com") throw bad("không phải đăng nhập bằng Google");
    if (typeof p.email !== "string" || !p.email) throw bad("thiếu email");
    if (p.email_verified !== true) throw bad("email chưa được Google xác minh");

    return {
      uid: p.sub,
      email: p.email,
      name: typeof p.name === "string" ? p.name : undefined,
      picture: typeof p.picture === "string" ? p.picture : undefined,
    };
  }

  /** Lấy khóa công khai theo kid. Khóa được nhớ theo thời hạn Google cho; kid lạ thì tải lại (tối đa 1 lần mỗi phút). */
  protected async keyFor(kid: string): Promise<KeyObject | null> {
    if (Date.now() > this.keysExpire) await this.refresh();
    let k = this.keys.get(kid);
    if (!k && Date.now() - this.lastRefetch > 60_000) {
      await this.refresh();
      k = this.keys.get(kid);
    }
    return k ?? null;
  }

  private async refresh() {
    this.lastRefetch = Date.now();
    try {
      const res = await fetch(CERTS_URL, { signal: AbortSignal.timeout(8000) });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const certs = (await res.json()) as Record<string, string>;
      const next = new Map<string, KeyObject>();
      for (const [kid, pem] of Object.entries(certs)) next.set(kid, createPublicKey(pem));
      this.keys = next;
      const maxAge = /max-age=(\d+)/.exec(res.headers.get("cache-control") ?? "")?.[1];
      this.keysExpire = Date.now() + (maxAge ? Number(maxAge) : 3600) * 1000;
    } catch (e) {
      this.log.warn(`Không tải được khóa công khai của Google: ${(e as Error).message}`);
      if (!this.keys.size) throw new UnauthorizedException("Không kiểm được token Google lúc này. Vui lòng thử lại.");
    }
  }
}
