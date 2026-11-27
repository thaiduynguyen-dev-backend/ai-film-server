import { ForbiddenException, Injectable, Logger, UnauthorizedException } from "@nestjs/common";
import type { Request } from "express";
import { env } from "../config/env";
import type { User } from "../entities";
import { UsersService } from "../users/users.service";

type FbClaims = { uid: string; email?: string; email_verified?: boolean; name?: string; picture?: string };

@Injectable()
export class AuthService {
  private readonly log = new Logger("Auth");
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  private fbAuth: any;

  constructor(private readonly users: UsersService) {}

  get mode() {
    return env().auth.mode;
  }

  /** Có khóa service account (client email + private key) thì dùng cookie phiên thật và kiểm thu hồi token. */
  private get hasAdminCreds(): boolean {
    const f = env().auth.firebase;
    return !!(f.clientEmail && f.privateKey);
  }

  /** Lấy người dùng từ request, hoặc ném 401/403. */
  async authenticate(req: Request): Promise<User> {
    const e = env().auth;

    // Chế độ tạm thời: ai cũng được qua, coi như một admin dev.
    if (e.mode === "bypass") return this.users.ensureBypassUser();

    const claims = await this.verifyFromRequest(req);
    return this.userFromClaims(claims);
  }

  /** Đổi ID token Firebase (client gửi sau khi đăng nhập Google) lấy cookie phiên. */
  async createSession(idToken: string): Promise<{ cookie: string; maxAgeMs: number; user: User }> {
    const e = env().auth;
    if (e.mode === "bypass") throw new UnauthorizedException("Đang ở chế độ tự cho qua, không cần phiên.");
    const auth = await this.fb();
    let claims: FbClaims & { exp?: number };
    try {
      claims = await auth.verifyIdToken(idToken, this.hasAdminCreds);
    } catch {
      throw new UnauthorizedException("Token Google không hợp lệ hoặc đã hết hạn.");
    }
    const user = await this.userFromClaims(claims);

    if (this.hasAdminCreds) {
      // Có khóa service account: cookie phiên thật của Firebase, sống nhiều ngày.
      const maxAgeMs = e.sessionDays * 24 * 60 * 60 * 1000;
      const cookie = await auth.createSessionCookie(idToken, { expiresIn: maxAgeMs });
      return { cookie, maxAgeMs, user };
    }
    // Chưa có khóa service account: cookie giữ chính ID token (hết hạn sau khoảng 1 giờ).
    // Client (AuthSync) tự gửi lại token mới mỗi khi Firebase làm mới.
    const left = claims.exp ? claims.exp * 1000 - Date.now() : 55 * 60 * 1000;
    return { cookie: idToken, maxAgeMs: Math.max(60_000, left), user };
  }

  private async verifyFromRequest(req: Request): Promise<FbClaims> {
    const e = env().auth;
    const auth = await this.fb();
    const header = req.headers.authorization;
    const cookie = (req as Request & { cookies?: Record<string, string> }).cookies?.[e.cookieName];
    try {
      if (header?.startsWith("Bearer ")) return await auth.verifyIdToken(header.slice(7), this.hasAdminCreds);
      if (cookie) {
        return this.hasAdminCreds ? await auth.verifySessionCookie(cookie, true) : await auth.verifyIdToken(cookie, false);
      }
    } catch {
      throw new UnauthorizedException("Phiên đăng nhập không hợp lệ hoặc đã hết hạn.");
    }
    throw new UnauthorizedException("Chưa đăng nhập.");
  }

  private async userFromClaims(c: FbClaims): Promise<User> {
    const e = env().auth;
    const email = (c.email ?? "").toLowerCase();
    if (!email || !c.email_verified) throw new ForbiddenException("Email Google chưa được xác minh.");
    if (e.allowedDomain && !email.endsWith("@" + e.allowedDomain)) {
      throw new ForbiddenException(`Chỉ chấp nhận email @${e.allowedDomain}.`);
    }
    const user = await this.users.findByEmail(email);
    if (!user || !user.active) throw new ForbiddenException("Email này chưa được cấp quyền. Nhờ admin thêm vào danh sách.");
    await this.users.touchLogin(user, { uid: c.uid, name: c.name, photo: c.picture });
    return user;
  }

  /** Khởi tạo Firebase Admin khi cần (chế độ bypass không cần Firebase). */
  private async fb() {
    if (this.fbAuth) return this.fbAuth;
    const f = env().auth.firebase;
    if (!f.projectId) throw new UnauthorizedException("Server chưa cấu hình Firebase (FIREBASE_PROJECT_ID).");
    const { initializeApp, getApps, cert } = await import("firebase-admin/app");
    const { getAuth } = await import("firebase-admin/auth");
    const app =
      getApps()[0] ??
      initializeApp({
        projectId: f.projectId,
        // Không có khóa thì chỉ kiểm chữ ký token (đủ dùng), không dùng được cookie phiên thật và kiểm thu hồi.
        ...(this.hasAdminCreds ? { credential: cert({ projectId: f.projectId, clientEmail: f.clientEmail, privateKey: f.privateKey }) } : {}),
      });
    this.fbAuth = getAuth(app);
    this.log.log(`Firebase Admin sẵn sàng (project ${f.projectId})`);
    return this.fbAuth;
  }
}
