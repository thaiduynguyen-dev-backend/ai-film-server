import { ConflictException, Injectable, Logger, NotFoundException, OnModuleInit } from "@nestjs/common";
import { InjectRepository } from "@nestjs/typeorm";
import { Repository } from "typeorm";
import { env } from "../config/env";
import type { Role } from "../domain/types";
import { User } from "../entities";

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

  async create(input: { email: string; name?: string; role: Role }) {
    const email = input.email.toLowerCase();
    if (await this.findByEmail(email)) throw new ConflictException("Email này đã có trong danh sách.");
    return this.repo.save(this.repo.create({ email, name: input.name ?? null, role: input.role, active: true, photoUrl: null, firebaseUid: null, lastLoginAt: null }));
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
