import { BadRequestException, Injectable, NotFoundException, PayloadTooLargeException } from "@nestjs/common";
import { InjectRepository } from "@nestjs/typeorm";
import { Like, Repository } from "typeorm";
import { Doc } from "../entities";

/** Chỉ nhận các nhóm dữ liệu của tool, tên có dạng nhóm:mã-dự-án:mã-tập */
const SCOPE = /^afs-(workspace|import|runs|canvas|store|trims|skill)(:[A-Za-z0-9_-]{1,80}){0,2}$/;
const MAX_BYTES = 8 * 1024 * 1024;

export type DocView = { scope: string; rev: number; updatedAt: string; data?: string };

@Injectable()
export class DocsService {
  constructor(@InjectRepository(Doc) private readonly docs: Repository<Doc>) {}

  /** Danh sách tài liệu theo tiền tố; meta=true chỉ trả tên và số rev (nhẹ, dùng để hỏi có gì mới không) */
  async list(prefix: string, meta: boolean): Promise<DocView[]> {
    if (!/^afs-[a-z]*[:\-A-Za-z0-9_]*$/.test(prefix)) throw new BadRequestException("Tiền tố không hợp lệ.");
    const rows = await this.docs.find({ where: { scope: Like(`${prefix.replace(/[%_]/g, "")}%`) }, take: 1000, order: { scope: "ASC" } });
    return rows.map((r) => ({ scope: r.scope, rev: r.rev, updatedAt: r.updatedAt.toISOString(), ...(meta ? {} : { data: r.data }) }));
  }

  async get(scope: string): Promise<DocView> {
    const r = await this.docs.findOne({ where: { scope } });
    if (!r) throw new NotFoundException("Không có dữ liệu này.");
    return { scope: r.scope, rev: r.rev, updatedAt: r.updatedAt.toISOString(), data: r.data };
  }

  /** Ghi đè (bản ghi sau cùng thắng). Trả về rev mới. */
  async put(scope: string, data: string, userId: string | null): Promise<DocView> {
    if (!SCOPE.test(scope ?? "")) throw new BadRequestException("Tên dữ liệu không hợp lệ.");
    if (typeof data !== "string") throw new BadRequestException("Dữ liệu phải là chuỗi.");
    if (Buffer.byteLength(data) > MAX_BYTES) throw new PayloadTooLargeException("Dữ liệu quá lớn (tối đa 8MB).");
    let r = await this.docs.findOne({ where: { scope } });
    if (r) {
      r.data = data;
      r.rev += 1;
      r.updatedBy = userId;
    } else {
      r = this.docs.create({ scope, data, rev: 1, updatedBy: userId });
    }
    await this.docs.save(r);
    return { scope: r.scope, rev: r.rev, updatedAt: r.updatedAt.toISOString() };
  }

  async remove(scope: string) {
    if (!SCOPE.test(scope ?? "")) throw new BadRequestException("Tên dữ liệu không hợp lệ.");
    await this.docs.delete({ scope });
    return { ok: true };
  }
}
