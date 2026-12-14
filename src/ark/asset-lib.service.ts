import { Injectable, Logger } from "@nestjs/common";
import { InjectRepository } from "@nestjs/typeorm";
import { createHash, createHmac } from "node:crypto";
import { In, Not, Repository } from "typeorm";
import { env } from "../config/env";
import { ArkAsset } from "../entities";
import { StorageService } from "../storage/storage.service";

const SERVICE = "ark"; // UNVERIFIED: tên dịch vụ dùng để ký, cần thử thật với AK/SK
const hmac = (key: string | Buffer, data: string) => createHmac("sha256", key).update(data).digest();
const sha = (s: string) => createHash("sha256").update(s).digest("hex");

type ApiBody = { ResponseMetadata?: { Error?: { Code?: string; Message?: string } }; Result?: Record<string, unknown> } & Record<string, unknown>;

/** Thư viện asset của BytePlus: đăng ký ảnh/audio đã lưu trên R2 thành asset-id, theo dõi trạng thái, đổi sang `asset://ID` khi gửi video. */
@Injectable()
export class AssetLibService {
  private readonly log = new Logger("AssetLib");
  private groupPromise: Promise<string> | null = null;

  constructor(
    @InjectRepository(ArkAsset) private readonly repo: Repository<ArkAsset>,
    private readonly storage: StorageService,
  ) {}

  get enabled(): boolean {
    const b = env().byteplus;
    return !!(b.accessKey && b.secretKey) && this.storage.enabled;
  }

  /** Gọi OpenAPI của BytePlus (ký HMAC-SHA256 kiểu V4, khóa AK/SK). */
  private async call(action: string, body: Record<string, unknown>): Promise<Record<string, unknown>> {
    const b = env().byteplus;
    const payload = JSON.stringify(body);
    const now = new Date();
    const xdate = now.toISOString().replace(/[-:]/g, "").replace(/\.\d{3}/, "");
    const day = xdate.slice(0, 8);
    const query = `Action=${action}&Version=2024-01-01`;
    const hdrs: Record<string, string> = { "content-type": "application/json", host: b.host, "x-content-sha256": sha(payload), "x-date": xdate };
    const names = Object.keys(hdrs).sort();
    const canonical = ["POST", "/", query, names.map((n) => `${n}:${hdrs[n]}\n`).join(""), names.join(";"), hdrs["x-content-sha256"]].join("\n");
    const scope = `${day}/${b.region}/${SERVICE}/request`;
    const toSign = ["HMAC-SHA256", xdate, scope, sha(canonical)].join("\n");
    const key = hmac(hmac(hmac(hmac(b.secretKey, day), b.region), SERVICE), "request");
    const signature = createHmac("sha256", key).update(toSign).digest("hex");
    const res = await fetch(`https://${b.host}/?${query}`, {
      method: "POST",
      headers: { "Content-Type": "application/json", Host: b.host, "X-Date": xdate, "X-Content-Sha256": hdrs["x-content-sha256"], Authorization: `HMAC-SHA256 Credential=${b.accessKey}/${scope}, SignedHeaders=${names.join(";")}, Signature=${signature}` },
      body: payload,
      signal: AbortSignal.timeout(30_000),
    });
    const json = (await res.json().catch(() => null)) as ApiBody | null;
    const err = json?.ResponseMetadata?.Error;
    if (!res.ok || err) throw new Error(`${err?.Code ?? res.status}: ${err?.Message ?? "BytePlus từ chối yêu cầu"}`);
    return (json?.Result ?? json ?? {}) as Record<string, unknown>;
  }

  /** Nhóm asset dùng chung: lấy từ env, hoặc nhóm đã tạo trước đó, hoặc tạo mới ở lần đầu. */
  private groupId(): Promise<string> {
    if (!this.groupPromise) {
      this.groupPromise = (async () => {
        const b = env().byteplus;
        if (b.groupId) return b.groupId;
        const prev = await this.repo.findOne({ where: { groupId: Not("") }, order: { createdAt: "ASC" } });
        if (prev?.groupId) return prev.groupId;
        const r = await this.call("CreateAssetGroup", { Name: "affica-film-tool", Description: "Asset của Affica Film Tool", GroupType: "AIGC", ProjectName: b.project });
        const id = String(r.Id ?? "");
        if (!id) throw new Error("BytePlus không trả ID nhóm asset.");
        return id;
      })().catch((e) => { this.groupPromise = null; throw e; });
    }
    return this.groupPromise;
  }

  /** Đăng ký một tệp R2 thành asset BytePlus. Không ném lỗi: kết quả (kể cả lỗi) ghi vào dòng asset để giao diện hiện. */
  async register(input: { projectId: string; name: string; r2Key: string; assetType: "Image" | "Audio" | "Video"; userId?: string | null }): Promise<ArkAsset | null> {
    if (!this.enabled) return null;
    const old = await this.repo.findOne({ where: { r2Key: input.r2Key } });
    if (old) return old;
    const row = await this.repo.save(this.repo.create({
      projectId: input.projectId, name: input.name, r2Key: input.r2Key, assetType: input.assetType,
      groupId: "", assetId: "", status: "Processing", error: "", createdBy: input.userId ?? null,
    }));
    try {
      const group = await this.groupId();
      row.groupId = group;
      const url = await this.storage.signedGetUrl(input.r2Key, 6 * 3600);
      const r = await this.call("CreateAsset", { GroupId: group, URL: url, AssetType: input.assetType, Name: input.name.slice(0, 64), ProjectName: env().byteplus.project, Moderation: { Strategy: "Default" } });
      row.assetId = String(r.Id ?? "");
      if (!row.assetId) throw new Error("BytePlus không trả asset-id.");
    } catch (e) {
      row.status = "Error";
      row.error = (e as Error).message.slice(0, 500);
      this.log.warn(`Đăng ký ${input.r2Key} lỗi: ${row.error}`);
    }
    return this.repo.save(row);
  }

  /** Hỏi lại trạng thái các asset còn Processing. */
  async refresh(rows: ArkAsset[]): Promise<void> {
    if (!this.enabled) return;
    await Promise.all(rows.filter((r) => r.assetId && r.status === "Processing").slice(0, 20).map(async (r) => {
      try {
        const x = await this.call("GetAsset", { Id: r.assetId, ProjectName: env().byteplus.project });
        const st = String(x.Status ?? "");
        if (st === "Active" || st === "Failed" || st === "Processing") r.status = st;
        const er = x.Error as { Code?: string; Message?: string } | undefined;
        if (st === "Failed") r.error = `${er?.Code ?? "Failed"}: ${er?.Message ?? "BytePlus xử lý asset thất bại"}`.slice(0, 500);
        await this.repo.save(r);
      } catch (e) {
        this.log.warn(`GetAsset ${r.assetId} lỗi: ${(e as Error).message}`);
      }
    }));
  }

  async list(project?: string): Promise<ArkAsset[]> {
    const rows = await this.repo.find({ where: project ? { projectId: project } : {}, order: { createdAt: "DESC" }, take: 500 });
    await this.refresh(rows);
    return rows;
  }

  /** Thử đăng ký lại một asset bị lỗi. */
  async retry(id: string): Promise<ArkAsset | null> {
    const row = await this.repo.findOne({ where: { id } });
    if (!row) return null;
    await this.repo.remove(row);
    return this.register({ projectId: row.projectId, name: row.name, r2Key: row.r2Key, assetType: row.assetType as "Image", userId: row.createdBy });
  }

  /** Các khóa R2 đã có asset-id dùng được (Active): khóa -> asset-id. Dùng để gửi `asset://ID` thay link ký. */
  async activeIds(keys: string[]): Promise<Map<string, string>> {
    const out = new Map<string, string>();
    if (!keys.length || !this.enabled) return out;
    const rows = await this.repo.find({ where: { r2Key: In(keys), status: "Active" } });
    for (const r of rows) if (r.assetId) out.set(r.r2Key, r.assetId);
    return out;
  }
}

