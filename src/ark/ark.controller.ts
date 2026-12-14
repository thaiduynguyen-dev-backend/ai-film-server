import { Body, Controller, Get, Param, Post, Query, UploadedFile, UseInterceptors } from "@nestjs/common";
import { FileInterceptor } from "@nestjs/platform-express";
import { CurrentUser, Roles } from "../auth/auth.decorators";
import type { User } from "../entities";
import { AssetLibService } from "./asset-lib.service";
import { ArkService, type SendInput } from "./ark.service";
import { ExportService, type ExportInput } from "./export.service";
import { VideoOpsService } from "./video-ops.service";

/** Gửi clip lên BytePlus thật. Mỗi lần gửi tốn tiền thật, nên chỉ editor trở lên. */
@Roles("editor")
@Controller("ark")
export class ArkController {
  constructor(private readonly ark: ArkService, private readonly exporter: ExportService, private readonly ops: VideoOpsService, private readonly lib: AssetLibService) {}

  /** Thư viện asset BytePlus: các ảnh/audio đã tải lên và asset-id của chúng (tự hỏi lại trạng thái những cái còn đang xử lý). */
  @Get("assets")
  async assetLib(@Query("project") project?: string) {
    return { enabled: this.lib.enabled, items: this.lib.enabled ? await this.lib.list(project || undefined) : [] };
  }

  /** Đăng ký lại một asset bị lỗi. */
  @Post("assets/:id/retry")
  retryAsset(@Param("id") id: string) {
    return this.lib.retry(id);
  }

  @Get("status")
  status() {
    return this.ark.status();
  }

  @Post("tasks")
  send(@Body() body: SendInput, @CurrentUser() user: User) {
    return this.ark.send(body, user?.id ?? null);
  }

  /** Tạo ảnh tài sản bằng Seedream từ prompt ảnh, lưu về R2. Tốn tiền thật (khoảng $0,035 mỗi ảnh). */
  @Post("images")
  generateImage(@Body() body: { project?: string; name?: string; prompt?: string; ratio?: string; model?: string; refs?: string[] }, @CurrentUser() user: User) {
    return this.ark.generateImage(body ?? {}, user?.id ?? null);
  }

  /** Render bản cuối (1080p) từ bản thử đã xong. Tốn tiền thật theo giá 1080p. */
  @Post("tasks/:id/final")
  finalize(@Param("id") id: string, @Body() body: { versionNo?: number }, @CurrentUser() user: User) {
    return this.ark.finalize(id, body ?? {}, user?.id ?? null);
  }

  /** Lưu khung cuối gốc của clip thật thành ảnh tài sản (dùng làm tham chiếu cho clip sau). */
  @Post("tasks/:id/last-frame")
  lastFrame(@Param("id") id: string, @Body() body: { project?: string; name?: string }) {
    return this.ark.lastFrameAsset(id, body ?? {});
  }

  @Get("tasks/:id")
  get(@Param("id") id: string) {
    return this.ark.get(id);
  }

  /** Ghép các clip thật thành một video (chạy nền, hỏi tiến độ bằng GET export/:id) */
  @Post("export")
  startExport(@Body() body: ExportInput, @CurrentUser() user: User) {
    return this.exporter.start(body, user?.id ?? null);
  }

  /** Lịch sử các bản đã xuất của một tập (hoặc cả dự án nếu bỏ trống episode) */
  @Get("exports")
  listExports(@Query("project") project: string, @Query("episode") episode?: string) {
    return this.exporter.list(project, episode ?? "");
  }

  @Get("export/:id")
  getExport(@Param("id") id: string) {
    return this.exporter.get(id);
  }

  /** Tách âm thanh của video clip thành MP3 (FFmpeg), lưu R2. Không tốn tiền BytePlus. */
  @Post("tasks/:id/extract-audio")
  extractAudio(@Param("id") id: string, @Body() body: { project?: string; name?: string; trim?: [number, number] | null }) {
    return this.ops.extractAudio(id, body ?? {});
  }

  /** Thay video clip bằng tệp tải lên (MP4, MOV, WebM, tối đa 100 MB). */
  @Post("videos")
  @UseInterceptors(FileInterceptor("file", { limits: { fileSize: 100 * 1024 * 1024 } }))
  uploadVideo(@UploadedFile() file: Express.Multer.File | undefined, @Body() body: { project?: string; clip?: string; versionNo?: string; ratio?: string }, @CurrentUser() user: User) {
    return this.ops.uploadVideo(file, body ?? {}, user?.id ?? null);
  }

  @Post("tasks/:id/cancel")
  cancel(@Param("id") id: string) {
    return this.ark.cancel(id);
  }
}
