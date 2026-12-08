/* =====================================================================
   Client gọi API BytePlus ModelArk (tạo video). Dùng fetch có sẵn của Node.
   Endpoint theo tài liệu:
     POST   {base}/contents/generations/tasks
     GET    {base}/contents/generations/tasks/{id}
     GET    {base}/contents/generations/tasks?page_num&page_size&filter.status=...
   UNVERIFIED (chưa xác nhận được từ tài liệu, cần gọi thử thật):
     - header xác thực: dùng Authorization: Bearer <key>
     - hủy task: DELETE {base}/contents/generations/tasks/{id} (chỉ hủy được task đang queued)
   ===================================================================== */
import type { ModelKey, Resolution } from "../domain/types";
import { ARK_MODELS } from "./ark.models";

export class ArkError extends Error {
  constructor(
    readonly httpStatus: number,
    readonly code: string,
    message: string,
    readonly body?: unknown,
  ) {
    super(message);
  }
}

export type ArkStatus = "queued" | "running" | "succeeded" | "failed" | "expired" | "cancelled";

/** Phản hồi của GET task (các trường theo tài liệu "Retrieve a video generation task"). */
export type ArkTaskInfo = {
  id: string;
  model?: string;
  status: ArkStatus;
  error?: { code?: string; message?: string } | null;
  content?: { video_url?: string; last_frame_url?: string };
  usage?: { completion_tokens?: number; total_tokens?: number };
  created_at?: number;
  updated_at?: number;
  resolution?: string;
  ratio?: string;
  duration?: number;
  generate_audio?: boolean;
  draft?: boolean;
  [k: string]: unknown;
};

export type CreateInput = {
  model: ModelKey;
  prompt: string;
  /** Link ảnh tham chiếu theo thứ tự đính kèm (https://, data:image/..., hoặc asset://) */
  imageUrls?: string[];
  audioUrls?: string[];
  ratio: string;
  resolution: Resolution;
  duration: number;
  generateAudio?: boolean;
  draft?: boolean;
  returnLastFrame?: boolean;
  callbackUrl?: string;
};

/**
 * Ghép body gửi lên API. Dự án chỉ dùng Omni reference: ảnh role "reference_image",
 * audio role "reference_audio", không dùng first_frame/last_frame.
 */
export function buildCreateBody(i: CreateInput): Record<string, unknown> {
  const m = ARK_MODELS[i.model];
  const content: Record<string, unknown>[] = [{ type: "text", text: i.prompt }];
  for (const url of i.imageUrls ?? []) content.push({ type: "image_url", image_url: { url }, role: "reference_image" });
  for (const url of i.audioUrls ?? []) content.push({ type: "audio_url", audio_url: { url }, role: "reference_audio" });

  const body: Record<string, unknown> = {
    model: m.apiId,
    content,
    ratio: i.ratio,
    resolution: i.draft ? "480p" : i.resolution,
    duration: i.duration,
    generate_audio: i.generateAudio ?? true,
    return_last_frame: i.returnLastFrame ?? true,
    watermark: false,
  };
  if (i.draft) body.draft = true;
  if (i.callbackUrl) body.callback_url = i.callbackUrl;
  return body;
}

/** Độ phân giải của bản cuối render từ draft (theo tài liệu BytePlus: chỉ 1080p hoặc 4K; tool chỉ dùng 1080p). */
export const FINAL_RES: Resolution = "1080p";
/** Draft tạo từ 28/10/2026 dùng được 14 ngày (trước đó 7 ngày), tính từ lúc tạo. */
export const DRAFT_TTL_MS = 14 * 24 * 3600_000;

/**
 * Body render bản cuối từ một draft: chỉ có item draft_task, không gửi lại prompt, ảnh, audio, duration, ratio,
 * generate_audio, seed (BytePlus báo lỗi nếu gửi lại, dù giá trị giống). Model phải trùng model của draft.
 * Nguồn: docs.byteplus.com/docs/en/modelark/seedance-2-5 (mục Draft mode). Chưa gọi thử thật.
 */
export function buildFinalBody(i: { model: ModelKey; draftTaskId: string; returnLastFrame?: boolean; callbackUrl?: string }): Record<string, unknown> {
  const body: Record<string, unknown> = {
    model: ARK_MODELS[i.model].apiId,
    content: [{ type: "draft_task", draft_task: { id: i.draftTaskId } }],
    resolution: FINAL_RES,
    return_last_frame: i.returnLastFrame ?? true,
    watermark: false,
  };
  if (i.callbackUrl) body.callback_url = i.callbackUrl;
  return body;
}

export class ArkClient {
  constructor(private readonly cfg: { apiKey: string; baseUrl: string }) {}

  get configured() {
    return !!this.cfg.apiKey;
  }

  private async call<T>(method: string, path: string, body?: unknown, timeoutMs = 30_000): Promise<T> {
    if (!this.cfg.apiKey) throw new ArkError(0, "NoApiKey", "Chưa cấu hình ARK_API_KEY.");
    let res: Response;
    try {
      res = await fetch(this.cfg.baseUrl + path, {
        method,
        headers: { Authorization: `Bearer ${this.cfg.apiKey}`, "Content-Type": "application/json" },
        body: body === undefined ? undefined : JSON.stringify(body),
        signal: AbortSignal.timeout(timeoutMs),
      });
    } catch (e) {
      throw new ArkError(0, "NetworkError", `Không gọi được BytePlus: ${(e as Error).message}`);
    }
    const text = await res.text();
    let json: unknown = null;
    try { json = text ? JSON.parse(text) : null; } catch { /* không phải JSON */ }
    if (!res.ok) {
      const err = (json as { error?: { code?: string; message?: string } } | null)?.error;
      throw new ArkError(res.status, err?.code ?? `HTTP${res.status}`, err?.message ?? (text.slice(0, 300) || res.statusText), json);
    }
    return json as T;
  }

  /** Tạo task, trả về ID task (cgt-...). */
  async createTask(body: Record<string, unknown>): Promise<{ id: string }> {
    return this.call<{ id: string }>("POST", "/contents/generations/tasks", body);
  }

  /** Tạo ảnh (Seedream), trả về link ảnh có hạn 24 giờ. Đồng bộ, mất vài chục giây. */
  createImage(body: Record<string, unknown>): Promise<{ data?: { url?: string; size?: string }[]; usage?: { generated_images?: number } }> {
    return this.call("POST", "/images/generations", body, 120_000);
  }

  getTask(id: string): Promise<ArkTaskInfo> {
    return this.call<ArkTaskInfo>("GET", `/contents/generations/tasks/${encodeURIComponent(id)}`);
  }

  listTasks(q: { page?: number; size?: number; status?: ArkStatus } = {}) {
    const p = new URLSearchParams({ page_num: String(q.page ?? 1), page_size: String(q.size ?? 20) });
    if (q.status) p.set("filter.status", q.status);
    return this.call<{ items: ArkTaskInfo[]; total: number }>("GET", `/contents/generations/tasks?${p}`);
  }

  /** UNVERIFIED: chỉ hủy được task đang queued. */
  cancelTask(id: string): Promise<unknown> {
    return this.call("DELETE", `/contents/generations/tasks/${encodeURIComponent(id)}`);
  }
}
