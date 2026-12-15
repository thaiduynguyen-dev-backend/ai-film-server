import { BadRequestException, Injectable, Logger, NotFoundException, ServiceUnavailableException } from "@nestjs/common";
import { InjectRepository } from "@nestjs/typeorm";
import { execFile } from "node:child_process";
import { randomUUID } from "node:crypto";
import { mkdir, readFile, rm, stat, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { Repository } from "typeorm";
import { env } from "../config/env";
import { ArkTask, ExportRecord } from "../entities";
import { StorageService } from "../storage/storage.service";
 
const SLUG = /^[a-z0-9][a-z0-9-]{0,79}$/;
const EP = /^[A-Za-z0-9_-]{1,32}$/;
const SIZES: Record<string, [number, number]> = {
  "9:16": [720, 1280], "16:9": [1280, 720], "1:1": [1024, 1024], "4:3": [1024, 768], "3:4": [768, 1024], "21:9": [1280, 548],
};

const SIZES_1080: Record<string, [number, number]> = {
  "9:16": [1080, 1920], "16:9": [1920, 1080], "1:1": [1080, 1080], "4:3": [1440, 1080], "3:4": [1080, 1440], "21:9": [1920, 822],
};

export type ExportInput = {
  project: string;
  episode: string;
  /** Tên tệp (không gồm đuôi) */
  name?: string;
  ratio?: string;
  /** native (mặc định): giữ độ phân giải gốc của clip, không phóng to. fixed: chuẩn hóa mọi clip về cỡ cố định theo tỉ lệ (720p). */
  size?: "native" | "fixed" | "1080";
  // Mặc định 1080p (khung lớn nhất tool hỗ trợ), mã hóa chất lượng cao (crf 16)
  /** Thứ tự ghép. taskId là mã lần gửi thật (ArkTask); trim = [bắt đầu, kết thúc] tính bằng giây */
  clips: { taskId: string; clip?: string; trim?: [number, number] | null }[];
};

export type ExportJob = {
  id: string;
  status: "running" | "done" | "failed";
  step: string;
  /** 0..1 */
  progress: number;
  fileName: string;
  url?: string;
  /** Mã bản ghi lịch sử xuất (có khi xong) */
  recordId?: string;
  error?: string;
  createdAt: number;
};

type Row = { key: string; trim: [number, number] | null; clip: string };

/** Đọc rộng và cao của video bằng ffprobe (cùng thư mục với ffmpeg); lỗi thì trả null. */
const probe = (ffmpegBin: string, file: string) =>
  new Promise<[number, number] | null>((resolve) => {
    const bin = /ffmpeg(\.exe)?$/i.test(ffmpegBin) ? ffmpegBin.replace(/ffmpeg(\.exe)?$/i, "ffprobe$1") : "ffprobe";
    execFile(bin, ["-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0:s=x", file], { windowsHide: true }, (err, out) => {
      const m = /^(\d+)x(\d+)/.exec(String(out).trim());
      resolve(err || !m ? null : [Number(m[1]), Number(m[2])]);
    });
  });

const run = (bin: string, args: string[]) =>
  new Promise<void>((resolve, reject) => {
    execFile(bin, args, { maxBuffer: 16 * 1024 * 1024, windowsHide: true }, (err, _out, stderr) => {
      if (err) reject(new Error(`ffmpeg lỗi: ${(stderr || err.message).split("\n").filter(Boolean).slice(-4).join(" | ")}`));
      else resolve();
    });
  });

/** Ghép các clip đã tạo thật thành một video bằng FFmpeg, lưu lên R2. Chạy nền, tiến độ hỏi qua get(). */
@Injectable()
export class ExportService {
  private readonly log = new Logger("Export");
  private readonly jobs = new Map<string, ExportJob>();

  constructor(@InjectRepository(ArkTask) private readonly tasks: Repository<ArkTask>, @InjectRepository(ExportRecord) private readonly records: Repository<ExportRecord>, private readonly storage: StorageService) {}

  async start(input: ExportInput, userId: string | null = null) {
    if (!this.storage.enabled) throw new ServiceUnavailableException("R2 chưa cấu hình nên chưa ghép và xuất được.");
    if (!SLUG.test(input.project ?? "")) throw new BadRequestException("Mã dự án không hợp lệ.");
    if (!EP.test(input.episode ?? "")) throw new BadRequestException("Mã tập không hợp lệ.");
    const list = input.clips ?? [];
    if (list.length < 1 || list.length > 40) throw new BadRequestException("Cần từ 1 đến 40 clip để ghép.");
    const name = (input.name ?? `${input.project}_${input.episode}`).toLowerCase().normalize("NFD").replace(/\p{M}/gu, "").replace(/đ/g, "d").replace(/[^a-z0-9_-]+/g, "_").slice(0, 80) || "tap";
    const [w, h] = SIZES[input.ratio ?? "9:16"] ?? SIZES["9:16"];

    const rows: Row[] = [];
    for (const c of list) {
      const t = await this.tasks.findOne({ where: { id: String(c.taskId) } });
      if (!t || t.projectId !== input.project) throw new NotFoundException(`Không thấy lần gửi của clip ${c.clip ?? c.taskId} trong dự án này.`);
      if (!t.videoKey) throw new BadRequestException(`Clip ${c.clip ?? t.clipId} chưa có video trên R2 (chưa chạy xong hoặc lỗi).`);
      const tr = c.trim && c.trim[0] >= 0 && c.trim[1] > c.trim[0] ? ([c.trim[0], c.trim[1]] as [number, number]) : null;
      rows.push({ key: t.videoKey, trim: tr, clip: c.clip ?? t.clipId });
    }

    const job: ExportJob = { id: randomUUID(), status: "running", step: "Bắt đầu", progress: 0, fileName: `${name}.mp4`, createdAt: Date.now() };
    this.jobs.set(job.id, job);
    for (const [k, j] of this.jobs) if (Date.now() - j.createdAt > 6 * 3600_000) this.jobs.delete(k); // dọn job cũ
    void this.work(job, input, name, rows, w, h, userId);
    return job;
  }

  get(id: string) {
    const j = this.jobs.get(id);
    if (!j) throw new NotFoundException("Không thấy lần ghép này (có thể máy chủ đã khởi động lại).");
    return j;
  }

  /** Các bản đã xuất của một tập, mới nhất trước. Liên kết tải được ký lại mỗi lần (24 giờ). */
  async list(project: string, episode: string) {
    if (!SLUG.test(project ?? "")) throw new BadRequestException("Mã dự án không hợp lệ.");
    const rows = await this.records.find({ where: { projectId: project, ...(episode ? { episode } : {}) }, order: { createdAt: "DESC" }, take: 50 });
    return Promise.all(rows.map(async (r) => ({ id: r.id, episode: r.episode, fileName: r.fileName, bytes: r.bytes, clipCount: r.clipCount, resolution: r.resolution, clips: r.clips, createdAt: r.createdAt, url: await this.storage.urlFor(r.key, 24 * 3600).catch(() => null) })));
  }

  private async work(job: ExportJob, input: ExportInput, name: string, rows: Row[], w: number, h: number, userId: string | null) {
    const ff = env().tools.ffmpegBin;
    const dir = join(tmpdir(), `afs-export-${job.id}`);
    try {
      await mkdir(dir, { recursive: true });
      const n = rows.length;
      const segs: string[] = [];
      // Tải hết trước để biết cỡ gốc của từng clip
      const dims: ([number, number] | null)[] = [];
      for (let i = 0; i < n; i++) {
        job.step = `Tải ${rows[i].clip} (${i + 1}/${n})`;
        job.progress = (i * 0.5) / (n + 0.5);
        await this.storage.downloadTo(rows[i].key, join(dir, `src${i}.mp4`));
        dims.push(await probe(ff, join(dir, `src${i}.mp4`)));
      }
      // Mặc định giữ cỡ gốc: lấy cỡ lớn nhất trong các clip (số chẵn), clip nhỏ hơn được đặt vào khung, không phóng to
      const even = (x: number) => Math.max(2, Math.round(x / 2) * 2);
      const known = dims.filter((d): d is [number, number] => !!d);
      const [W, H] = (input.size ?? "1080") === "1080" ? (SIZES_1080[input.ratio ?? "9:16"] ?? SIZES_1080["9:16"]) : input.size === "fixed" || known.length === 0 ? [w, h] : [even(Math.max(...known.map((d) => d[0]))), even(Math.max(...known.map((d) => d[1])))];
      this.log.log(`Ghép ${n} clip ở cỡ ${W}x${H} (${(input.size ?? "1080") === "1080" ? "1080p" : input.size === "fixed" ? "720p" : "giữ gốc"})`);
      for (let i = 0; i < n; i++) {
        const r = rows[i];
        const src = join(dir, `src${i}.mp4`);
        const seg = join(dir, `seg${i}.mp4`);
        job.step = `Chuẩn hóa ${r.clip} (${i + 1}/${n})`;
        job.progress = (n * 0.5 + i) / (n * 1.5 + 0.5);
        const cut = r.trim ? ["-ss", r.trim[0].toFixed(3), "-to", r.trim[1].toFixed(3)] : [];
        const own = dims[i];
        // Clip đúng cỡ đích thì không phóng; khác cỡ thì thu vào khung và đệm viền
        const vf = `scale=${W}:${H}:force_original_aspect_ratio=decrease${own && own[0] <= W && own[1] <= H ? ":flags=lanczos" : ""},pad=${W}:${H}:(ow-iw)/2:(oh-ih)/2,fps=24,setsar=1,format=yuv420p`;
        const enc = ["-c:v", "libx264", "-preset", "medium", "-crf", "16", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2", "-movflags", "+faststart", seg];
        try {
          await run(ff, ["-y", "-i", src, ...cut, "-vf", vf, "-af", "aresample=44100", ...enc]);
        } catch {
          // Clip không có tiếng: thêm đường tiếng im lặng để các đoạn khớp nhau khi ghép
          await run(ff, ["-y", "-i", src, ...cut, "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-map", "0:v:0", "-map", "1:a:0", "-shortest", "-vf", vf, ...enc]);
        }
        segs.push(seg);
        job.progress = (n * 0.5 + i + 1) / (n * 1.5 + 0.5);
      }

      job.step = "Ghép các đoạn";
      const list = join(dir, "list.txt");
      await writeFile(list, segs.map((s) => `file '${s.replace(/\\/g, "/").replace(/'/g, "'\\''")}'`).join("\n"));
      const out = join(dir, "out.mp4");
      await run(ff, ["-y", "-f", "concat", "-safe", "0", "-i", list, "-c", "copy", "-movflags", "+faststart", out]);

      job.step = "Tải lên R2";
      const key = `exports/${input.project}/${input.episode}/${name}-${Date.now()}.mp4`;
      const bytes = (await stat(out)).size;
      await this.storage.put(key, await readFile(out), "video/mp4", bytes);
      const res = (input.size ?? "1080") === "1080" ? "1080p" : input.size === "fixed" ? "720p" : "giữ gốc";
      const rec = await this.records.save(this.records.create({ projectId: input.project, episode: input.episode, fileName: job.fileName, key, bytes, clipCount: n, resolution: res, clips: input.clips.map((c, i) => ({ clip: rows[i].clip, taskId: String(c.taskId), trim: rows[i].trim })), createdBy: userId }));
      job.recordId = rec.id;
      job.url = await this.storage.urlFor(key, 24 * 3600);
      job.progress = 1;
      job.step = "Xong";
      job.status = "done";
      this.log.log(`Đã ghép ${n} clip thành ${key}`);
    } catch (err) {
      job.status = "failed";
      job.error = (err as Error).message;
      this.log.warn(`Ghép lỗi: ${job.error}`);
    } finally {
      await rm(dir, { recursive: true, force: true }).catch(() => undefined);
    }
  }
}
