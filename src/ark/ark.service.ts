import { BadRequestException, HttpException, Injectable, Logger, NotFoundException, ServiceUnavailableException } from "@nestjs/common";
import { InjectRepository } from "@nestjs/typeorm";
import { In, Repository } from "typeorm";
import { AssetLibService } from "./asset-lib.service";
import { env } from "../config/env";
import type { ModelKey, Resolution, TaskStatus } from "../domain/types";
import { ArkTask } from "../entities";
import { UsageService } from "../usage/usage.service";
import { StorageService } from "../storage/storage.service";
import { ArkClient, ArkError, buildCreateBody, buildFinalBody, DRAFT_TTL_MS, FINAL_RES, type ArkTaskInfo } from "./ark.client";
import { ARK_MODELS, costFromTokens, costOf, tokensOf } from "./ark.models";

const SLUG = /^[a-z0-9][a-z0-9-]{0,79}$/;
const CLIP = /^[A-Za-z0-9_-]{1,64}$/;
const NAME = /^[A-Za-z][A-Za-z0-9_]{0,63}$/;
/** Khóa tệp tài sản trên R2 (cùng quy tắc với assets.controller) */
const KEY = /^assets\/[a-z0-9][a-z0-9-]{0,79}\/[A-Za-z][A-Za-z0-9_]{0,63}\/\d{10,16}\.(png|jpg|webp|wav|mp3)$/;
/** Dịch các lỗi BytePlus hay gặp sang lời dễ hiểu; giữ nguyên văn gốc ở cuối để tra cứu. */
export function friendlyArkError(msg: string): string {
  const au = /audio total duration[^.]*?less than or equal to ([\d.]+)/i.exec(msg);
  if (au) return `Tổng thời lượng audio tham chiếu vượt giới hạn ${au[1]} giây của model này. Chỉ gọi giọng (@...Voice) của nhân vật có thoại trong clip, hoặc dùng file giọng ngắn hơn (vài giây mỗi giọng). (${msg})`;
  return msg;
}

/** Kích thước ảnh theo tỉ lệ cho Seedream 5.0 lite: tổng pixel phải từ 2560x1440 đến 4096x4096. */
const IMAGE_SIZE: Record<string, string> = {
  "16:9": "2560x1440", "9:16": "1440x2560", "1:1": "2048x2048", "4:3": "2304x1728", "3:4": "1728x2304", "21:9": "3136x1344",
};
/**
 * Các model Seedream chọn được, kèm giá mỗi ảnh (USD, bảng giá BytePlus; ảnh lỗi hoặc bị chặn không tính).
 * Mã model 5.0 lite lấy từ ARK_IMAGE_MODEL; mã 4.x ghi đè được bằng ARK_IMAGE_MODEL_4_5 / ARK_IMAGE_MODEL_4_0 nếu tài khoản dùng bản khác.
 */
export const IMAGE_MODELS: Record<string, { id: () => string; price: number }> = {
  "5.0-lite": { id: () => env().ark.imageModel, price: 0.035 },
  // Giá 0 = chưa rõ (tài liệu BytePlus chưa nêu), không ghi tiền vào sổ chi tiêu; đặt mã khác bằng ARK_IMAGE_MODEL_5_5 / _5_0_PRO / _5_0_FLASH
  "5.5": { id: () => process.env.ARK_IMAGE_MODEL_5_5 || "dola-seedream-5-5-261028", price: 0 },
  "5.0-pro": { id: () => process.env.ARK_IMAGE_MODEL_5_0_PRO || "dola-seedream-5-0-pro-260628", price: 0 },
  "5.0-flash": { id: () => process.env.ARK_IMAGE_MODEL_5_0_FLASH || "dola-seedream-5-0-flash-260915", price: 0 },
  "4.5": { id: () => process.env.ARK_IMAGE_MODEL_4_5 || "seedream-4-5-251128", price: 0.04 },
  "3.0": { id: () => process.env.ARK_IMAGE_MODEL_3_0 || "seedream-3-0-t2i-250415", price: 0 },
  "4.0": { id: () => process.env.ARK_IMAGE_MODEL_4_0 || "seedream-4-0-250828", price: 0.03 },
};
const OPEN: TaskStatus[] = ["local_queued", "queued", "running"];
const RATIOS = ["adaptive", "9:16", "16:9", "1:1", "4:3", "3:4", "21:9"];

export type SendInput = {
  project?: string; episode?: string; clip?: string; versionNo?: number;
  prompt?: string; model?: string; res?: string; draft?: boolean; dur?: number; ratio?: string; generateAudio?: boolean;
  images?: { name?: string; key?: string }[]; audios?: { name?: string; key?: string }[];
};

/** Gửi clip lên BytePlus thật, theo dõi tiến độ, và lưu video về R2. */
@Injectable()
export class ArkService {
  private readonly log = new Logger("Ark");
  private readonly refreshing = new Set<string>();

  constructor(@InjectRepository(ArkTask) private readonly tasks: Repository<ArkTask>, private readonly storage: StorageService, private readonly usage: UsageService, private readonly lib: AssetLibService) {}

  private client() {
    const e = env().ark;
    return new ArkClient({ apiKey: e.apiKey, baseUrl: e.baseUrl });
  }

  status() {
    const e = env().ark;
    return { configured: !!e.apiKey, storage: this.storage.enabled, maxConcurrency: e.maxConcurrency, mentionStyle: e.mentionStyle };
  }

  /** @Tên trong prompt thành [Image n] hoặc [Audio n] theo thứ tự đính kèm (tên không có trong danh sách thì giữ nguyên). */
  static mapMentions(prompt: string, images: string[], audios: string[]): string {
    return prompt.replace(/@([A-Za-z][A-Za-z0-9_]*)/g, (m, n: string) => {
      const i = images.indexOf(n);
      if (i >= 0) return `[Image ${i + 1}]`;
      const a = audios.indexOf(n);
      return a >= 0 ? `[Audio ${a + 1}]` : m;
    });
  }

  async send(input: SendInput, userId: string | null) {
    const e = env().ark;
    if (!e.apiKey) throw new ServiceUnavailableException("Máy chủ chưa có ARK_API_KEY nên chưa gửi thật được.");
    if (!this.storage.enabled) throw new ServiceUnavailableException("R2 chưa cấu hình: BytePlus cần link ảnh và audio tham chiếu từ R2.");

    const project = input.project ?? "";
    const clip = input.clip ?? "";
    if (!SLUG.test(project)) throw new BadRequestException("Mã dự án không hợp lệ.");
    if (!CLIP.test(clip)) throw new BadRequestException("Mã clip không hợp lệ.");
    const prompt = (input.prompt ?? "").trim();
    if (!prompt) throw new BadRequestException("Prompt trống.");
    if (prompt.length > 15000) throw new BadRequestException("Prompt dài quá 15.000 ký tự.");

    const model = (input.model ?? "2.5") as ModelKey;
    const m = ARK_MODELS[model];
    if (!m) throw new BadRequestException("Model không hợp lệ.");
    const draft = !!input.draft;
    if (draft && !m.draft) throw new BadRequestException("Chế độ thử (draft) chỉ có ở Seedance 2.5.");
    const res = (draft ? "480p" : input.res ?? "720p") as Resolution;
    if (!m.resolutions.includes(res)) throw new BadRequestException(`${m.label} không có độ phân giải ${res}.`);
    const dur = Math.round(Number(input.dur));
    if (!Number.isFinite(dur) || dur < 1 || dur > m.dur[1]) throw new BadRequestException(`${m.label} nhận thời lượng tối đa ${m.dur[1]} giây (thử được từ 1 giây).`);
    const ratio = input.ratio ?? "9:16";
    if (!RATIOS.includes(ratio)) throw new BadRequestException("Tỉ lệ khung hình không hợp lệ.");

    const images = (input.images ?? []).map((x) => ({ name: x.name ?? "", key: x.key ?? "" }));
    const audios = (input.audios ?? []).map((x) => ({ name: x.name ?? "", key: x.key ?? "" }));
    for (const x of [...images, ...audios]) {
      if (!NAME.test(x.name) || !KEY.test(x.key)) throw new BadRequestException(`Tài sản đính kèm không hợp lệ: ${x.name || "(không tên)"}.`);
    }
    if (images.length > m.maxImages) throw new BadRequestException(`${m.label} nhận tối đa ${m.maxImages} ảnh tham chiếu, đang có ${images.length}.`);
    if (audios.length > m.maxAudio) throw new BadRequestException(`${m.label} nhận tối đa ${m.maxAudio} audio tham chiếu, đang có ${audios.length}.`);

    // Giới hạn số clip chạy cùng lúc của cả máy chủ (tài khoản BytePlus có trần riêng)
    const open = await this.tasks.count({ where: { status: In(OPEN) } });
    if (open >= e.maxConcurrency) throw new HttpException(`Đang có ${open} clip chạy, tối đa ${e.maxConcurrency} cùng lúc. Chờ một clip xong rồi gửi tiếp.`, 429);

    const text = e.mentionStyle === "bracket" ? ArkService.mapMentions(prompt, images.map((x) => x.name), audios.map((x) => x.name)) : prompt;
    // Ảnh/audio đã có asset-id (Active) thì gửi asset://ID, còn lại gửi link ký R2
    // TẠM TẮT asset-id (chưa xác thực doanh nghiệp BytePlus): luôn gửi link ký R2. Bật lại bằng dòng comment bên dưới.
    // const ids = await this.lib.activeIds([...images, ...audios].map((x) => x.key));
    const ids = new Map<string, string>();
    const sign = (k: string) => (ids.has(k) ? Promise.resolve(`asset://${ids.get(k)}`) : this.storage.urlFor(k, 24 * 3600));
    const body = buildCreateBody({
      model, prompt: text, ratio, resolution: res, duration: dur, draft, generateAudio: input.generateAudio ?? true,
      imageUrls: await Promise.all(images.map((x) => sign(x.key))),
      audioUrls: await Promise.all(audios.map((x) => sign(x.key))),
    });

    const est = costOf(model, res, ratio, dur);
    const row = this.tasks.create({
      projectId: project, clipId: clip, versionId: null, versionNo: Math.max(1, Math.round(Number(input.versionNo) || 1)),
      arkTaskId: null, modelKey: model, model: m.apiId, resolution: res, draft, generateAudio: input.generateAudio ?? true, durationSec: dur,
      status: "local_queued", tokens: tokensOf(dur, res, ratio), costUsd: est,
      // Không lưu link đã ký (chứa chữ ký): chỉ lưu khóa tệp và prompt đã gửi
      request: { ...body, content: [{ type: "text", text }, ...images.map((x) => ({ image: x.key, name: x.name })), ...audios.map((x) => ({ audio: x.key, name: x.name }))] },
      response: null, createdBy: userId, submittedAt: null, finishedAt: null, videoKey: null, lastFrameKey: null, errorCode: null, errorMessage: null,
    });
    await this.tasks.save(row);

    try {
      const r = await this.client().createTask(body);
      row.arkTaskId = r.id;
      row.status = "queued";
      row.submittedAt = new Date();
    } catch (err) {
      const ae = err as ArkError;
      row.status = "failed";
      row.errorCode = ae.code ?? "Error";
      row.errorMessage = friendlyArkError(ae.message);
      row.costUsd = 0;
      row.finishedAt = new Date();
      this.log.warn(`Gửi ${project}/${clip} lỗi: ${ae.code} ${ae.message}`);
    }
    await this.tasks.save(row);
    return this.view(row);
  }

  /** Render bản cuối (1080p) từ một bản thử (draft) đã xong: bản cuối giữ đúng nội dung bản thử, tính tiền riêng theo 1080p. */
  async finalize(draftId: string, input: { versionNo?: number }, userId: string | null) {
    const e = env().ark;
    if (!e.apiKey) throw new ServiceUnavailableException("Máy chủ chưa có ARK_API_KEY nên chưa gửi thật được.");
    const d = await this.tasks.findOne({ where: { id: draftId } });
    if (!d) throw new NotFoundException("Không thấy bản thử này.");
    if (!d.draft) throw new BadRequestException("Tác vụ này không phải bản thử (draft).");
    if (d.status !== "succeeded" || !d.arkTaskId) throw new BadRequestException("Bản thử chưa xong, chờ nó chạy xong rồi render bản cuối.");
    const m = ARK_MODELS[d.modelKey];
    if (!m || !m.resolutions.includes(FINAL_RES)) throw new BadRequestException(`${m?.label ?? d.modelKey} không có ${FINAL_RES}.`);
    const born = (d.submittedAt ?? d.createdAt).getTime();
    if (Date.now() > born + DRAFT_TTL_MS) throw new BadRequestException("Bản thử đã quá hạn 14 ngày, không render bản cuối từ nó được nữa. Tạo bản thử mới.");
    const sibs = await this.tasks.find({ where: { projectId: d.projectId, clipId: d.clipId, draft: false, status: In([...OPEN, "succeeded"]) } });
    if (sibs.some((x) => (x.request as { draftOf?: string } | null)?.draftOf === d.id)) {
      throw new BadRequestException("Bản thử này đã được render bản cuối rồi (hoặc đang render).");
    }
    const open = await this.tasks.count({ where: { status: In(OPEN) } });
    if (open >= e.maxConcurrency) throw new HttpException(`Đang có ${open} clip chạy, tối đa ${e.maxConcurrency} cùng lúc. Chờ một clip xong rồi gửi tiếp.`, 429);

    const ratio = String((d.request as { ratio?: string })?.ratio ?? "9:16");
    const body = buildFinalBody({ model: d.modelKey, draftTaskId: d.arkTaskId });
    const row = this.tasks.create({
      projectId: d.projectId, clipId: d.clipId, versionId: null, versionNo: Math.max(1, Math.round(Number(input.versionNo) || d.versionNo)),
      arkTaskId: null, modelKey: d.modelKey, model: m.apiId, resolution: FINAL_RES, draft: false, generateAudio: d.generateAudio, durationSec: d.durationSec,
      status: "local_queued", tokens: tokensOf(d.durationSec, FINAL_RES, ratio), costUsd: costOf(d.modelKey, FINAL_RES, ratio, d.durationSec),
      request: { ...body, ratio, draftOf: d.id },
      response: null, createdBy: userId, submittedAt: null, finishedAt: null, videoKey: null, lastFrameKey: null, errorCode: null, errorMessage: null,
    });
    await this.tasks.save(row);
    try {
      const r = await this.client().createTask(body);
      row.arkTaskId = r.id;
      row.status = "queued";
      row.submittedAt = new Date();
    } catch (err) {
      const ae = err as ArkError;
      row.status = "failed";
      row.errorCode = ae.code ?? "Error";
      row.errorMessage = friendlyArkError(ae.message);
      row.costUsd = 0;
      row.finishedAt = new Date();
      this.log.warn(`Render bản cuối ${d.projectId}/${d.clipId} lỗi: ${ae.code} ${ae.message}`);
    }
    await this.tasks.save(row);
    return this.view(row);
  }

  /**
   * Tạo ảnh tài sản bằng Seedream (text-to-image) rồi lưu nguyên bản về R2 như ảnh tải lên.
   * Ảnh mặt người do Seedream 5.0 tạo (cùng tài khoản, trong 30 ngày) được Seedance tin cậy; bản chép sang R2 chưa kiểm chứng
   * là có được tin cậy không (BytePlus cảnh báo nén hoặc chuyển tiếp có thể làm mất tin cậy), nên lưu byte gốc, không xử lý lại.
   */
  async generateImage(input: { project?: string; name?: string; prompt?: string; ratio?: string; model?: string; refs?: string[] }, userId: string | null = null) {
    const e = env().ark;
    if (!e.apiKey) throw new ServiceUnavailableException("Máy chủ chưa có ARK_API_KEY nên chưa tạo ảnh được.");
    if (!this.storage.enabled) throw new ServiceUnavailableException("R2 chưa cấu hình nên chưa lưu được ảnh.");
    const project = input.project ?? "";
    const name = input.name ?? "";
    if (!SLUG.test(project)) throw new BadRequestException("Mã dự án không hợp lệ.");
    if (!NAME.test(name)) throw new BadRequestException("Tên tài sản không hợp lệ.");
    const prompt = (input.prompt ?? "").trim();
    if (!prompt) throw new BadRequestException("Tài sản này chưa có prompt ảnh.");
    if (prompt.length > 4000) throw new BadRequestException("Prompt ảnh dài quá 4.000 ký tự.");
    const size = IMAGE_SIZE[input.ratio ?? "16:9"] ?? IMAGE_SIZE["16:9"];
    const pick = IMAGE_MODELS[input.model ?? "5.0-lite"];
    if (!pick) throw new BadRequestException("Model ảnh không hợp lệ.");
    const modelId = pick.id();
    // Ảnh tham chiếu (tạo ảnh từ ảnh): chỉ nhận ảnh của chính dự án này trên R2, tối đa 4
    const refs = Array.isArray(input.refs) ? input.refs : [];
    if (refs.length > 4) throw new BadRequestException("Tối đa 4 ảnh tham chiếu.");
    for (const k of refs) {
      if (typeof k !== "string" || !k.startsWith(`assets/${project}/`) || k.includes("..")) throw new BadRequestException("Ảnh tham chiếu không hợp lệ.");
    }
    const refUrls = await Promise.all(refs.map((k) => this.storage.urlFor(k, 900)));
    const body: Record<string, unknown> = { model: modelId, prompt, size, response_format: "url", watermark: false };
    if (refUrls.length) body.image = refUrls.length === 1 ? refUrls[0] : refUrls;
    let url: string | undefined;
    try {
      const r = await this.client().createImage(body);
      url = r.data?.[0]?.url;
    } catch (err) {
      const ae = err as ArkError;
      this.log.warn(`Tạo ảnh ${project}/${name} lỗi: ${ae.code} ${ae.message}`);
      throw new BadRequestException(friendlyArkError(ae.message));
    }
    if (!url) throw new BadRequestException("BytePlus không trả ảnh nào (có thể bị chặn kiểm duyệt). Không bị tính phí.");
    const rr = await fetch(url, { signal: AbortSignal.timeout(60_000) });
    if (!rr.ok) throw new BadRequestException(`Không tải được ảnh vừa tạo (HTTP ${rr.status}).`);
    const buf = Buffer.from(await rr.arrayBuffer());
    const png = buf.length > 8 && buf.subarray(0, 4).equals(Buffer.from([0x89, 0x50, 0x4e, 0x47]));
    const key = `assets/${project}/${name}/${Date.now()}.${png ? "png" : "jpg"}`;
    await this.storage.put(key, buf, png ? "image/png" : "image/jpeg", buf.length);
    await this.usage.record({ kind: "image", model: modelId, usd: pick.price, ref: `${project}/${name}`, userId });
    return { key, url: await this.storage.urlFor(key), size, model: modelId, costUsd: pick.price };
  }

  /**
   * Lưu khung cuối do BytePlus trả về của một clip thành ảnh tài sản (nguyên byte gốc, không chụp lại từ video).
   * BytePlus chỉ tin "khung cuối của video Seedance tạo ra" khi đó đúng là ảnh gốc; ảnh chụp lại từ video đã nén thì bị coi là ảnh mặt người thật.
   */
  async lastFrameAsset(id: string, input: { project?: string; name?: string }) {
    const t = await this.tasks.findOne({ where: { id } });
    if (!t) throw new NotFoundException("Không thấy tác vụ này.");
    if (t.status !== "succeeded" || !t.lastFrameKey) throw new BadRequestException("Clip này chưa có khung cuối do BytePlus trả về.");
    const project = input.project ?? "";
    const name = input.name ?? "";
    if (!SLUG.test(project) || project !== t.projectId) throw new BadRequestException("Mã dự án không hợp lệ.");
    if (!NAME.test(name)) throw new BadRequestException("Tên tài sản không hợp lệ.");
    const r = await fetch(await this.storage.urlFor(t.lastFrameKey, 600), { signal: AbortSignal.timeout(60_000) });
    if (!r.ok) throw new BadRequestException(`Không đọc được khung cuối trên R2 (HTTP ${r.status}).`);
    const buf = Buffer.from(await r.arrayBuffer());
    const key = `assets/${project}/${name}/${Date.now()}.png`;
    await this.storage.put(key, buf, "image/png", buf.length);
    return { key, url: await this.storage.urlFor(key), size: buf.length };
  }

  async get(id: string) {
    const row = await this.tasks.findOne({ where: { id } });
    if (!row) throw new NotFoundException("Không thấy tác vụ này.");
    return this.view(await this.refresh(row));
  }

  async cancel(id: string) {
    const row = await this.tasks.findOne({ where: { id } });
    if (!row) throw new NotFoundException("Không thấy tác vụ này.");
    if (row.status !== "queued" || !row.arkTaskId) throw new BadRequestException("Chỉ hủy được tác vụ đang xếp hàng ở BytePlus (chưa chạy).");
    try {
      await this.client().cancelTask(row.arkTaskId);
    } catch (err) {
      throw new BadRequestException(`BytePlus không cho hủy: ${(err as Error).message}`);
    }
    row.status = "cancelled";
    row.costUsd = 0;
    row.finishedAt = new Date();
    await this.tasks.save(row);
    return this.view(row);
  }

  /** Hỏi BytePlus trạng thái mới nhất của một tác vụ đang mở; xong thì tải video và khung cuối về R2. */
  private async refresh(row: ArkTask): Promise<ArkTask> {
    if (!OPEN.includes(row.status) || !row.arkTaskId || this.refreshing.has(row.id)) return row;
    this.refreshing.add(row.id);
    try {
      let info: ArkTaskInfo;
      try {
        info = await this.client().getTask(row.arkTaskId);
      } catch (err) {
        this.log.warn(`Hỏi trạng thái ${row.arkTaskId} lỗi: ${(err as Error).message}`);
        return row; // lỗi mạng thoáng qua: giữ trạng thái cũ, lần hỏi sau sẽ thử lại
      }
      row.response = info as Record<string, unknown>;
      if (info.status === "queued" || info.status === "running") {
        row.status = info.status;
      } else if (info.status === "succeeded") {
        const tokens = info.usage?.completion_tokens ?? row.tokens;
        row.tokens = tokens;
        row.costUsd = costFromTokens(row.modelKey, row.resolution, tokens);
        const base = `videos/${row.projectId}/${row.clipId}/${row.id}`;
        try {
          if (info.content?.video_url) row.videoKey = await this.copyToR2(info.content.video_url, `${base}.mp4`, "video/mp4");
          if (info.content?.last_frame_url) row.lastFrameKey = await this.copyToR2(info.content.last_frame_url, `${base}-last.png`, "image/png");
          row.status = "succeeded";
          row.finishedAt = new Date();
        } catch (err) {
          // Link của BytePlus chỉ sống 24 giờ: chưa lưu được thì để mở và thử lại ở lần hỏi sau
          this.log.warn(`Chưa lưu được video ${row.id} về R2: ${(err as Error).message}`);
        }
      } else {
        row.status = info.status as TaskStatus;
        row.errorCode = info.error?.code ?? null;
        row.errorMessage = info.error?.message ?? null;
        row.costUsd = 0; // theo tài liệu: tác vụ lỗi hoặc bị chặn kiểm duyệt không tính phí
        row.finishedAt = new Date();
      }
      await this.tasks.save(row);
      return row;
    } finally {
      this.refreshing.delete(row.id);
    }
  }

  private async copyToR2(url: string, key: string, type: string): Promise<string> {
    const r = await fetch(url, { signal: AbortSignal.timeout(120_000) });
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    const buf = Buffer.from(await r.arrayBuffer());
    await this.storage.put(key, buf, type, buf.length);
    return key;
  }

  private async view(t: ArkTask) {
    const url = async (k: string | null) => (k ? this.storage.urlFor(k, 3600).catch(() => null) : null);
    return {
      id: t.id, status: t.status, clip: t.clipId, project: t.projectId, version: t.versionNo, draft: t.draft,
      model: t.modelKey, res: t.resolution, dur: t.durationSec, tokens: t.tokens, costUsd: t.costUsd,
      videoUrl: await url(t.videoKey), lastFrameUrl: await url(t.lastFrameKey),
      errorCode: t.errorCode, errorMessage: t.errorMessage,
      createdAt: t.createdAt, finishedAt: t.finishedAt,
      /** Bản thử: hạn dùng để render bản cuối. Bản cuối: id bản thử gốc. */
      expiresAt: t.draft ? new Date((t.submittedAt ?? t.createdAt).getTime() + DRAFT_TTL_MS) : null,
      draftOf: (t.request as { draftOf?: string } | null)?.draftOf ?? null,
    };
  }
}
