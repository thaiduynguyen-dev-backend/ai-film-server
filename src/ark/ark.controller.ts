import { Body, Controller, Get, Param, Post } from "@nestjs/common";
import { CurrentUser, Roles } from "../auth/auth.decorators";
import type { User } from "../entities";
import { ArkService, type SendInput } from "./ark.service";
import { ExportService, type ExportInput } from "./export.service";

/** Gửi clip lên BytePlus thật. Mỗi lần gửi tốn tiền thật, nên chỉ editor trở lên. */
@Roles("editor")
@Controller("ark")
export class ArkController {
  constructor(private readonly ark: ArkService, private readonly exporter: ExportService) {}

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
  generateImage(@Body() body: { project?: string; name?: string; prompt?: string; ratio?: string }) {
    return this.ark.generateImage(body ?? {});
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
  startExport(@Body() body: ExportInput) {
    return this.exporter.start(body);
  }

  @Get("export/:id")
  getExport(@Param("id") id: string) {
    return this.exporter.get(id);
  }

  @Post("tasks/:id/cancel")
  cancel(@Param("id") id: string) {
    return this.ark.cancel(id);
  }
}
