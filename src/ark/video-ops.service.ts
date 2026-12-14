import { BadRequestException, Injectable, NotFoundException, ServiceUnavailableException } from "@nestjs/common";
import { InjectRepository } from "@nestjs/typeorm";
import { execFile } from "node:child_process";
import { randomUUID } from "node:crypto";
import { mkdir, readFile, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { Repository } from "typeorm";
import { env } from "../config/env";
import { ArkTask } from "../entities";
import { StorageService } from "../storage/storage.service";

const SLUG = /^[a-z0-9][a-z0-9-]{0,79}$/;
const NAME = /^[A-Za-z][A-Za-z0-9_]{0,63}$/;
const CLIP = /^[A-Za-z0-9_-]{1,64}$/;

/** MP4/MOV: có hộp "ftyp" ở byte 4..8. WebM: mở đầu bằng 1A 45 DF A3. */
function sniffVideo(b: Buffer): { ext: "mp4" | "webm"; type: string } | null {
  if (b.length > 12 && b.subarray(4, 8).toString("latin1") === "ftyp") return { ext: "mp4", type: "video/mp4" };
  if (b.length > 4 && b[0] === 0x1a && b[1] === 0x45 && b[2] === 0xdf && b[3] === 0xa3) return { ext: "webm", type: "video/webm" };
  return null;
}

const run = (bin: string, args: string[]) =>
  new Promise<void>((resolve, reject) => {
    execFile(bin, args, { maxBuffer: 8 * 1024 * 1024, timeout: 180_000 }, (err, _o, stderr) => (err ? reject(new Error(String(stderr || err.message).slice(-400))) : resolve()));
  });

/** Thao tác trên video của clip: tách audio (FFmpeg) và thay bằng video do người dùng tải lên. */
@Injectable()
export class VideoOpsService {
  constructor(@InjectRepository(ArkTask) private readonly tasks: Repository<ArkTask>, private readonly storage: StorageService) {}

  private need() {
    if (!this.storage.enabled) throw new ServiceUnavailableException("R2 chưa cấu hình nên chưa xử lý được video.");
  }

  /** Tách âm thanh của video thành MP3, lưu R2 như một audio tài sản. */
  async extractAudio(taskId: string, input: { project?: string; name?: string; trim?: [number, number] | null }) {
    this.need();
    const t = await this.tasks.findOne({ where: { id: taskId } });
    if (!t) throw new NotFoundException("Không thấy lần gửi này.");
    const project = input.project ?? "";
    const name = input.name ?? "";
    if (!SLUG.test(project) || project !== t.projectId) throw new BadRequestException("Mã dự án không hợp lệ.");
    if (!NAME.test(name)) throw new BadRequestException("Tên audio phải là CamelCase không dấu (chỉ chữ và số, bắt đầu bằng chữ).");
    if (!t.videoKey) throw new BadRequestException("Clip này chưa có video trên R2.");
    const dir = join(tmpdir(), `afs-audio-${randomUUID()}`);
    try {
      await mkdir(dir, { recursive: true });
      const src = join(dir, "in.mp4");
      const out = join(dir, "out.mp3");
      await this.storage.downloadTo(t.videoKey, src);
      const tr = input.trim && input.trim[0] >= 0 && input.trim[1] > input.trim[0] ? input.trim : null;
      const args = ["-y", "-v", "error", ...(tr ? ["-ss", String(tr[0]), "-t", String(tr[1] - tr[0])] : []), "-i", src, "-vn", "-ac", "2", "-ar", "44100", "-c:a", "libmp3lame", "-q:a", "2", out];
      try {
        await run(env().tools.ffmpegBin, args);
      } catch (err) {
        const m = (err as Error).message;
        throw new BadRequestException(/does not contain any stream|matches no streams/i.test(m) ? "Video này không có âm thanh để tách." : `Không tách được audio: ${m}`);
      }
      const buf = await readFile(out).catch(() => null);
      if (!buf || buf.length < 256) throw new BadRequestException("Video này không có âm thanh để tách.");
      const key = `assets/${project}/${name}/${Date.now()}.mp3`;
      await this.storage.put(key, buf, "audio/mpeg", buf.length);
      return { key, url: await this.storage.urlFor(key), size: buf.length };
    } finally {
      await rm(dir, { recursive: true, force: true }).catch(() => undefined);
    }
  }

  /** Thay video của clip bằng tệp người dùng: tạo một lần chạy "đã xong" giá 0 để Ghép và xuất dùng như video thường. */
  async uploadVideo(file: Express.Multer.File | undefined, body: { project?: string; clip?: string; versionNo?: string; ratio?: string }, userId: string | null) {
    this.need();
    if (!file) throw new BadRequestException("Chưa chọn video.");
    const project = body.project ?? "";
    const clip = body.clip ?? "";
    if (!SLUG.test(project)) throw new BadRequestException("Mã dự án không hợp lệ.");
    if (!CLIP.test(clip)) throw new BadRequestException("Mã clip không hợp lệ.");
    const kind = sniffVideo(file.buffer);
    if (!kind) throw new BadRequestException("Chỉ nhận video MP4, MOV hoặc WebM.");
    const versionNo = Math.max(1, Math.round(Number(body.versionNo) || 1));
    const row = await this.tasks.save(
      this.tasks.create({
        projectId: project, clipId: clip, versionId: null, versionNo, arkTaskId: null,
        modelKey: "upload" as never, model: "upload", resolution: "720p" as never, draft: false, generateAudio: true, durationSec: 0,
        status: "succeeded", tokens: 0, costUsd: 0, videoKey: null, lastFrameKey: null, errorCode: null, errorMessage: null,
        request: { uploaded: true, fileName: file.originalname?.slice(0, 120) ?? "", ratio: body.ratio ?? "9:16" }, response: null,
        submittedAt: new Date(), finishedAt: new Date(), createdBy: userId,
      }),
    );
    const key = `videos/${project}/${clip}/${row.id}.${kind.ext}`;
    try {
      await this.storage.put(key, file.buffer, kind.type, file.size);
    } catch (err) {
      await this.tasks.delete({ id: row.id });
      throw err;
    }
    row.videoKey = key;
    await this.tasks.save(row);
    return { id: row.id, status: "succeeded", costUsd: 0, videoUrl: await this.storage.urlFor(key, 3600), lastFrameUrl: null, errorCode: null, errorMessage: null };
  }
}
