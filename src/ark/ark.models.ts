/* =====================================================================
   BYTEPLUS MODELARK (SEEDANCE): thông số và giá, theo tài liệu chính thức kiểm ngày 27/11/2026.
   Giữ khớp với client/src/lib/ark.ts. Chỗ chưa xác nhận ghi UNVERIFIED.
   ===================================================================== */
import type { ModelKey, Resolution } from "../domain/types";

export type ArkModel = {
  key: ModelKey;
  label: string;
  apiId: string;
  resolutions: Resolution[];
  /** USD cho mỗi 1 triệu token, đầu vào không có video */
  price: Partial<Record<Resolution, number>>;
  dur: [number, number];
  maxImages: number;
  maxAudio: number;
  /** Có chế độ thử (draft) 480p */
  draft: boolean;
};

export const ARK_MODELS: Record<ModelKey, ArkModel> = {
  "2.5": {
    key: "2.5", label: "Seedance 2.5", apiId: "dreamina-seedance-2-5-260628",
    resolutions: ["480p", "720p", "1080p"], price: { "480p": 10.7, "720p": 10.7, "1080p": 11.7 },
    dur: [4, 30], maxImages: 30, maxAudio: 10, draft: true,
  },
  "2.5-flash": {
    key: "2.5-flash", label: "Seedance 2.5 Flash", apiId: "dreamina-seedance-2-5-flash-261115",
    resolutions: ["480p", "720p"], price: { "480p": 7, "720p": 7 },
    dur: [4, 30], maxImages: 10, maxAudio: 5, draft: false,
  },
  "2.0": {
    key: "2.0", label: "Seedance 2.0", apiId: "dreamina-seedance-2-0-260128",
    resolutions: ["480p", "720p", "1080p"], price: { "480p": 7, "720p": 7, "1080p": 7.7 },
    dur: [4, 15], maxImages: 9, maxAudio: 3, draft: false,
  },
};

/** Cạnh rộng và cao (px) của video đầu ra. Ước tính từ độ phân giải và tỉ lệ. 720p và 480p 16:9 đã khớp thực tế; các tỉ lệ khác chưa đối chiếu (UNVERIFIED). */
export function dims(res: Resolution, ratio: string): { w: number; h: number } {
  const short = res === "480p" ? 480 : res === "720p" ? 720 : 1080;
  const [a, b] = ratio.split(":").map(Number);
  const r = a && b ? a / b : 9 / 16;
  // Video luôn có cạnh chẵn: 480p 16:9 thật là 854x480 (đã đối chiếu với video do BytePlus tạo)
  const even = (x: number) => Math.round(x / 2) * 2;
  return r < 1 ? { w: short, h: even(short / r) } : { w: even(short * r), h: short };
}

const FPS = 24;
/** token = thời lượng × rộng × cao × fps / 1024 (đầu vào không có video) */
export function tokensOf(dur: number, res: Resolution, ratio: string): number {
  const { w, h } = dims(res, ratio);
  return Math.round((dur * w * h * FPS) / 1024);
}

export const costFromTokens = (model: ModelKey, res: Resolution, tokens: number): number =>
  (tokens * (ARK_MODELS[model].price[res] ?? 0)) / 1_000_000;

export const costOf = (model: ModelKey, res: Resolution, ratio: string, dur: number): number =>
  costFromTokens(model, res, tokensOf(dur, res, ratio));

/** Mã lỗi nào là kiểm duyệt (video bị chặn, không tính phí) */
export const isModeration = (code?: string | null): boolean => !!code && /SensitiveContentDetected/.test(code);
