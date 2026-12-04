import { BadRequestException, Injectable, Logger, NotFoundException, ServiceUnavailableException } from "@nestjs/common";
import { InjectRepository } from "@nestjs/typeorm";
import { execFile } from "node:child_process";
import { randomUUID } from "node:crypto";
import { mkdir, readFile, rm, stat, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { Repository } from "typeorm";
import { env } from "../config/env";
import { ArkTask } from "../entities";
import { StorageService } from "../storage/storage.service";

const SLUG = /^[a-z0-9][a-z0-9-]{0,79}$/;
const EP = /^[A-Za-z0-9_-]{1,32}$/;
const SIZES: Record<string, [number, number]> = {
  "9:16": [720, 1280], "16:9": [1280, 720], "1:1": [1024, 1024], "4:3": [1024, 768], "3:4": [768, 1024], "21:9": [1280, 548],
};

export type ExportInput = {
  project: string;
  episode: string;
  /** Tên tệp (không gồm đuôi) */
  name?: string;
  ratio?: string;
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
  error?: string;
  createdAt: number;
};

type Row = { key: string; trim: [number, number] | null; clip: string };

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

  constructor(@InjectRepository(ArkTask) private readonly tasks: Repository<ArkTask>, private readonly storage: StorageService) {}

  async start(input: ExportInput) {
    if (!this.storage.enabled) throw new ServiceUnavailableException("R2 chưa cấu hình nên chưa ghép và xuất được.");
    if (!SLUG.test(input.project ?? "")) throw new BadRequestException("Mã dự án không hợp lệ.");
    if (!EP.test(input.episode ?? "")) throw new BadRequestException("Mã tập không hợp lệ.");
    const list = input.clips ?? [];
    if (list.length < 1 || list.length > 40) throw new BadRequestException("Cần từ 1 đến 40 clip để ghép.");
    const name = (input.name ?? `${input.project}_${input.episode}`).replace(/[^A-Za-z0-9_-]/g, "_").slice(0, 80) || "tap";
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
    void this.work(job, input, name, rows, w, h);
    return job;
  }

  get(id: string) {
    const j = this.jobs.get(id);
    if (!j) throw new NotFoundException("Không thấy lần ghép này (có thể máy chủ đã khởi động lại).");
    return j;
  }

  private async work(job: ExportJob, input: ExportInput, name: string, rows: Row[], w: number, h: number) {
    const ff = env().tools.ffmpegBin;
    const dir = join(tmpdir(), `afs-export-${job.id}`);
    try {
      await mkdir(dir, { recursive: true });
      const n = rows.length;
      const segs: string[] = [];
      for (let i = 0; i < n; i++) {
        const r = rows[i];
        const src = join(dir, `src${i}.mp4`);
        const seg = join(dir, `seg${i}.mp4`);
        job.step = `Tải ${r.clip} (${i + 1}/${n})`;
        job.progress = (i * 2) / (n * 2 + 1);
        await this.storage.downloadTo(r.key, src);

        job.step = `Chuẩn hóa ${r.clip} (${i + 1}/${n})`;
        const cut = r.trim ? ["-ss", r.trim[0].toFixed(3), "-to", r.trim[1].toFixed(3)] : [];
        const vf = `scale=${w}:${h}:force_original_aspect_ratio=decrease,pad=${w}:${h}:(ow-iw)/2:(oh-ih)/2,fps=24,setsar=1,format=yuv420p`;
        const enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-ar", "44100", "-ac", "2", "-movflags", "+faststart", seg];
        try {
          await run(ff, ["-y", "-i", src, ...cut, "-vf", vf, "-af", "aresample=44100", ...enc]);
        } catch {
          // Clip không có tiếng: thêm đường tiếng im lặng để các đoạn khớp nhau khi ghép
          await run(ff, ["-y", "-i", src, ...cut, "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-map", "0:v:0", "-map", "1:a:0", "-shortest", "-vf", vf, ...enc]);
        }
        segs.push(seg);
        job.progress = (i * 2 + 2) / (n * 2 + 1);
      }

      job.step = "Ghép các đoạn";
      const list = join(dir, "list.txt");
      await writeFile(list, segs.map((s) => `file '${s.replace(/\\/g, "/").replace(/'/g, "'\\''")}'`).join("\n"));
      const out = join(dir, "out.mp4");
      await run(ff, ["-y", "-f", "concat", "-safe", "0", "-i", list, "-c", "copy", "-movflags", "+faststart", out]);

      job.step = "Tải lên R2";
      const key = `exports/${input.project}/${input.episode}/${name}-${Date.now()}.mp4`;
      await this.storage.put(key, await readFile(out), "video/mp4", (await stat(out)).size);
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
