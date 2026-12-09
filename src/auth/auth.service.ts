import { BadRequestException, ForbiddenException, Injectable, UnauthorizedException } from "@nestjs/common";
import type { Request } from "express";
import { env } from "../config/env";
import type { User } from "../entities";
import { UsersService } from "../users/users.service";
import { isAllowedEmail, normalizeEmail } from "./email";
import { GoogleVerifierService } from "./google-verifier.service";
import { verifyPassword } from "./password";
import { rateHit, tooMany } from "./rate-limit";
import { readSession, signSession } from "./session-token";

export type Issued = { cookie: string; maxAgeMs: number | undefined; user: User };

const GENERIC = "Email hoặc mật khẩu không đúng.";
const DAY = 24 * 60 * 60 * 1000;

@Injectable()
export class AuthService {
  constructor(private readonly users: UsersService, private readonly google: GoogleVerifierService) {}

  get mode() {
    return env().auth.mode;
  }

  /** Lấy người dùng từ cookie phiên, hoặc ném 401/403. Kiểm lại DB ở mỗi request nên khóa tài khoản hay đổi mật khẩu có hiệu lực ngay. */
  async authenticate(req: Request): Promise<User> {
    const e = env().auth;
    // Chế độ tạm thời: ai cũng được qua, coi như một admin dev.
    if (e.mode === "bypass") return this.users.ensureBypassUser();

    const token = (req as Request & { cookies?: Record<string, string> }).cookies?.[e.cookieName];
    const s = readSession(token);
    if (!s) throw new UnauthorizedException(token ? "Phiên đăng nhập không hợp lệ hoặc đã hết hạn." : "Chưa đăng nhập.");
    const user = await this.users.findById(s.u);
    if (!user || !user.active) throw new UnauthorizedException("Tài khoản không còn hoạt động.");
    if (user.sessionVersion !== s.v) throw new UnauthorizedException("Phiên đã bị đăng xuất (mật khẩu đã thay đổi). Hãy đăng nhập lại.");
    if (!isAllowedEmail(user.email)) throw new ForbiddenException(this.domainMsg());
    return user;
  }

  /** Email + mật khẩu. Thứ tự: domain → tìm user → còn hoạt động → so hash. Sai thì chỉ báo chung. */
  async loginWithPassword(rawEmail: unknown, password: string, remember: boolean): Promise<Issued> {
    const email = normalizeEmail(rawEmail);
    if (!email) throw new UnauthorizedException(GENERIC);
    if (!isAllowedEmail(email)) throw new ForbiddenException(this.domainMsg());
    // Thêm một giới hạn theo từng email để không ai dò mật khẩu của một tài khoản từ nhiều IP.
    if (!rateHit(`login:email:${email}`, 10)) throw tooMany();

    const user = await this.users.findByEmail(email);
    const usable = !!user && user.active && !!user.passwordHash;
    // Luôn chạy verify (kể cả khi không có user) để thời gian phản hồi không lộ email có tồn tại.
    const ok = await verifyPassword(password, usable ? user.passwordHash : null);
    if (!usable || !ok) throw new UnauthorizedException(GENERIC);

    await this.users.touchLogin(user, {});
    return this.issue(user, remember);
  }

  /** Google qua Firebase: kiểm token → domain công ty → email phải có sẵn tài khoản đang hoạt động (không tự tạo). */
  async loginWithGoogle(idToken: string): Promise<Issued> {
    if (this.mode === "bypass") throw new UnauthorizedException("Đang ở chế độ tự cho qua, không cần phiên.");
    const c = await this.google.verify(idToken);
    const email = normalizeEmail(c.email);
    if (!email) throw new ForbiddenException("Email không hợp lệ.");
    if (!isAllowedEmail(email)) throw new ForbiddenException(this.domainMsg());
    const user = await this.users.findByEmail(email);
    if (!user || !user.active) throw new ForbiddenException("Email này chưa được cấp quyền. Nhờ admin thêm vào danh sách.");
    await this.users.touchLogin(user, { uid: c.uid, name: c.name, photo: c.picture });
    return this.issue(user, true);
  }

  /** Đổi mật khẩu của chính mình. Xong thì các thiết bị khác bị đăng xuất, thiết bị này được cấp cookie mới. */
  async changePassword(user: User, current: string | undefined, next: string): Promise<Issued> {
    if (user.passwordHash) {
      if (!current || !(await verifyPassword(current, user.passwordHash))) throw new BadRequestException("Mật khẩu hiện tại không đúng.");
      if (current === next) throw new BadRequestException("Mật khẩu mới phải khác mật khẩu hiện tại.");
    }
    const updated = await this.users.setPassword(user, next);
    return this.issue(updated, true);
  }

  private issue(user: User, remember: boolean): Issued {
    const days = env().auth.sessionDays;
    // Không chọn "ghi nhớ": cookie sống theo trình duyệt, và token chỉ có hiệu lực tối đa 1 ngày.
    const ttl = remember ? days * DAY : Math.min(days, 1) * DAY;
    return { cookie: signSession({ u: user.id, v: user.sessionVersion, e: Date.now() + ttl }), maxAgeMs: remember ? ttl : undefined, user };
  }

  private domainMsg() {
    return `Chỉ chấp nhận email thuộc: ${env().auth.allowedDomains.map((d) => "@" + d).join(", ")}.`;
  }
}
