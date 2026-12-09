import { BadRequestException, ConflictException, Injectable, Logger, NotFoundException, OnModuleInit } from "@nestjs/common";
import { InjectRepository } from "@nestjs/typeorm";
import { Repository } from "typeorm";
import { env } from "../config/env";
import type { Role } from "../domain/types";
import { User } from "../entities";
import { isAllowedEmail, normalizeEmail } from "../auth/email";
import { generatePassword, hashPassword, passwordProblem } from "../auth/password";

@Injectable()
export class UsersService implements OnModuleInit {
  private readonly log = new Logger("Users");

  constructor(@InjectRepository(User) private readonly repo: Repository<User>) {}

  /** Khi khởi động: tạo admin từ ADMIN_EMAILS nếu chưa có. */
  async onModuleInit() {
    const e = env().auth;
    for (const email of e.adminEmails) {
      const found = await this.repo.findOne({ where: { email } });
      if (!found) {
        await this.repo.save(this.repo.create({ email, role: "admin", active: true, name: null, photoUrl: null, firebaseUid: null, lastLoginAt: null }));
        this.log.log(`Đã tạo admin ${email}`);
      } else if (found.role !== "admin") {
        found.role = "admin";
        await this.repo.save(found);
        this.log.log(`Đã nâng ${email} lên admin`);
      }
    }
  }

  findById(id: string) {
    return this.repo.findOne({ where: { id } });
  }

  /** Dạng trả ra API: không bao giờ kèm hash mật khẩu. */
  view(u: User) {
    return { id: u.id, email: u.email, name: u.name, photoUrl: u.photoUrl, role: u.role, active: u.active, hasPassword: !!u.passwordHash, lastLoginAt: u.lastLoginAt, createdAt: u.createdAt };
  }

  /** Đặt mật khẩu mới (kiểm luật mật khẩu) và tăng sessionVersion: mọi phiên cũ của người này bị đăng xuất. */
  async setPassword(user: User, plain: string): Promise<User> {
    const problem = passwordProblem(plain);
    if (problem) throw new BadRequestException(problem);
    user.passwordHash = await hashPassword(plain);
    user.sessionVersion = (user.sessionVersion ?? 0) + 1;
    return this.repo.save(user);
  }

  /** Admin reset mật khẩu cho người khác. Không nhập mật khẩu thì sinh ngẫu nhiên và trả về đúng một lần. */
  async resetPassword(id: string, password?: string) {
    const u = await this.findById(id);
    if (!u) throw new NotFoundException("Không thấy người dùng.");
    const plain = password || generatePassword();
    await this.setPassword(u, plain);
    return { user: this.view(u), ...(password ? {} : { generatedPassword: plain }) };
  }

  findByEmail(email: string) {
    return this.repo.findOne({ where: { email: email.toLowerCase() } });
  }

  /** Người dùng giả cho chế độ tự cho qua. Luôn là admin. */
  async ensureBypassUser(): Promise<User> {
    const e = env().auth;
    let u = await this.findByEmail(e.bypassEmail);
    if (!u) {
      u = await this.repo.save(this.repo.create({ email: e.bypassEmail, name: e.bypassName, role: "admin", active: true, photoUrl: null, firebaseUid: null, lastLoginAt: new Date() }));
    } else if (u.role !== "admin" || !u.active) {
      u.role = "admin";
      u.active = true;
      u = await this.repo.save(u);
    }
    return u;
  }

  async touchLogin(user: User, info: { uid?: string; name?: string; photo?: string }) {
    user.lastLoginAt = new Date();
    if (info.uid && user.firebaseUid !== info.uid) user.firebaseUid = info.uid;
    if (info.name && !user.name) user.name = info.name;
    if (info.photo) user.photoUrl = info.photo;
    await this.repo.save(user);
  }

  list() {
    return this.repo.find({ order: { createdAt: "ASC" } });
  }

  async create(input: { email: string; name?: string; role: Role; password?: string }) {
    const email = normalizeEmail(input.email);
    if (!email) throw new BadRequestException("Email không hợp lệ.");
    if (!isAllowedEmail(email)) throw new BadRequestException(`Chỉ thêm được email thuộc: ${env().auth.allowedDomains.map((d) => "@" + d).join(", ")}.`);
    if (await this.findByEmail(email)) throw new ConflictException("Email này đã có trong danh sách.");
    const problem = input.password ? passwordProblem(input.password) : null;
    if (problem) throw new BadRequestException(problem);
    const u = await this.repo.save(this.repo.create({ email, name: input.name ?? null, role: input.role, active: true, photoUrl: null, firebaseUid: null, passwordHash: input.password ? await hashPassword(input.password) : null, lastLoginAt: null }));
    return u;
  }

  async update(id: string, patch: { name?: string; role?: Role; active?: boolean }) {
    const u = await this.repo.findOne({ where: { id } });
    if (!u) throw new NotFoundException("Không thấy người dùng.");
    if (patch.name !== undefined) u.name = patch.name;
    if (patch.role !== undefined) u.role = patch.role;
    if (patch.active !== undefined) u.active = patch.active;
    return this.repo.save(u);
  }
}
