import { BadRequestException, Body, Controller, Get, Post, Query, UploadedFile, UseInterceptors } from "@nestjs/common";
import { FileInterceptor } from "@nestjs/platform-express";
import { AssetLibService } from "../ark/asset-lib.service";
import { CurrentUser, Roles } from "../auth/auth.decorators";
import type { User } from "../entities";
import { StorageService } from "../storage/storage.service";

const MAX_BYTES = 30 * 1024 * 1024; // giới hạn của BytePlus: mỗi ảnh dưới 30 MB
const MAX_AUDIO_BYTES = 15 * 1024 * 1024; // giới hạn của BytePlus: mỗi audio tham chiếu tối đa 15 MB (wav hoặc mp3)
const SLUG = /^[a-z0-9][a-z0-9-]{0,79}$/;
const NAME = /^[A-Za-z][A-Za-z0-9_]{0,63}$/;           // CamelCase không dấu, trùng tên file (quy ước skill)
const KEY = /^assets\/[a-z0-9][a-z0-9-]{0,79}\/[A-Za-z][A-Za-z0-9_]{0,63}\/\d{10,16}\.(png|jpg|webp|wav|mp3)$/;

/** Nhận dạng định dạng ảnh theo nội dung tệp (không tin vào tên hay Content-Type do client gửi). */
function sniff(b: Buffer): { ext: "png" | "jpg" | "webp"; type: string } | null {
  if (b.length > 12 && b.subarray(0, 8).equals(Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]))) return { ext: "png", type: "image/png" };
  if (b.length > 3 && b[0] === 0xff && b[1] === 0xd8 && b[2] === 0xff) return { ext: "jpg", type: "image/jpeg" };
  if (b.length > 12 && b.subarray(0, 4).toString("latin1") === "RIFF" && b.subarray(8, 12).toString("latin1") === "WEBP") return { ext: "webp", type: "image/webp" };
  return null;
}

/** Nhận dạng audio theo nội dung: WAV (RIFF....WAVE) hoặc MP3 (thẻ ID3 hoặc khung đồng bộ MPEG). */
function sniffAudio(b: Buffer): { ext: "wav" | "mp3"; type: string } | null {
  if (b.length > 12 && b.subarray(0, 4).toString("latin1") === "RIFF" && b.subarray(8, 12).toString("latin1") === "WAVE") return { ext: "wav", type: "audio/wav" };
  if (b.length > 3 && b.subarray(0, 3).toString("latin1") === "ID3") return { ext: "mp3", type: "audio/mpeg" };
  if (b.length > 4 && b[0] === 0xff && (b[1] & 0xe0) === 0xe0 && (b[1] & 0x18) !== 0x08 && (b[1] & 0x06) !== 0) return { ext: "mp3", type: "audio/mpeg" };
  return null;
}

/** Ảnh tài sản (nhân vật, địa điểm, đạo cụ...) lưu trên R2. */
@Roles("editor")
@Controller("assets")
export class AssetsController {
  constructor(private readonly storage: StorageService, private readonly lib: AssetLibService) {}

  /** Ảnh/audio vừa tải lên tự vào thư viện asset BytePlus (chạy nền, kết quả xem ở Thư viện). */
  private toLibrary(projectId: string, name: string, r2Key: string, assetType: "Image" | "Audio", user: User | undefined) {
    // TẠM TẮT: chưa xác thực doanh nghiệp BytePlus nên chưa đăng ký asset-id. Muốn bật lại thì bỏ comment ba dòng dưới.
    // if (!this.lib.enabled || name === "Logo") return false; // logo dự án không phải tài sản phim
    // void this.lib.register({ projectId, name, r2Key, assetType, userId: user?.id ?? null }).catch(() => undefined);
    // return true;
    void projectId; void name; void r2Key; void assetType; void user;
    return false;
  }

  @Post("upload")
  @UseInterceptors(FileInterceptor("file", { limits: { fileSize: MAX_BYTES } }))
  async upload(@UploadedFile() file: Express.Multer.File | undefined, @Body() body: { project?: string; name?: string }, @CurrentUser() user?: User) {
    if (!file) throw new BadRequestException("Chưa chọn ảnh.");
    const project = body.project ?? "";
    const name = body.name ?? "";
    if (!SLUG.test(project)) throw new BadRequestException("Mã dự án không hợp lệ.");
    if (!NAME.test(name)) throw new BadRequestException("Tên tài sản phải không dấu (chữ, số, gạch dưới, bắt đầu bằng chữ).");
    const kind = sniff(file.buffer);
    if (!kind) throw new BadRequestException("Chỉ nhận ảnh PNG, JPG hoặc WEBP.");
    const key = `assets/${project}/${name}/${Date.now()}.${kind.ext}`;
    await this.storage.put(key, file.buffer, kind.type, file.size);
    const library = this.toLibrary(project, name, key, "Image", user);
    return { key, url: await this.storage.urlFor(key), size: file.size, contentType: kind.type, library };
  }

  /** Audio giọng tham chiếu (tạo ngoài tool, ví dụ ElevenLabs): WAV hoặc MP3, tối đa 15 MB. */
  @Post("upload-audio")
  @UseInterceptors(FileInterceptor("file", { limits: { fileSize: MAX_AUDIO_BYTES } }))
  async uploadAudio(@UploadedFile() file: Express.Multer.File | undefined, @Body() body: { project?: string; name?: string }, @CurrentUser() user?: User) {
    if (!file) throw new BadRequestException("Chưa chọn file audio.");
    const project = body.project ?? "";
    const name = body.name ?? "";
    if (!SLUG.test(project)) throw new BadRequestException("Mã dự án không hợp lệ.");
    if (!NAME.test(name)) throw new BadRequestException("Tên audio phải không dấu (chữ, số, gạch dưới, bắt đầu bằng chữ).");
    const kind = sniffAudio(file.buffer);
    if (!kind) throw new BadRequestException("Chỉ nhận audio WAV hoặc MP3.");
    const key = `assets/${project}/${name}/${Date.now()}.${kind.ext}`;
    await this.storage.put(key, file.buffer, kind.type, file.size);
    const library = this.toLibrary(project, name, key, "Audio", user);
    return { key, url: await this.storage.urlFor(key), size: file.size, contentType: kind.type, library };
  }

  /** Link xem ảnh có hạn 1 giờ (bucket riêng tư). */
  @Get("url")
  async url(@Query("key") key?: string) {
    if (!key || !KEY.test(key)) throw new BadRequestException("Khóa ảnh không hợp lệ.");
    return { url: await this.storage.urlFor(key) };
  }
}
