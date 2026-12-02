import { BadRequestException, Body, Controller, Get, Post, UploadedFile, UseInterceptors } from "@nestjs/common";
import { FileInterceptor } from "@nestjs/platform-express";
import { Roles } from "../auth/auth.decorators";
import { ImportKind, ImportsService } from "./imports.service";

const KINDS: ImportKind[] = ["kbtap", "xlsx", "text"];

/** Nhập kịch bản: gửi file KB-TAP, file xlsx hoặc văn bản dán vào. Chỉ đọc và kiểm, chưa ghi gì vào database. */
@Roles("editor")
@Controller("imports")
export class ImportsController {
  constructor(private readonly imports: ImportsService) {}

  /** Danh sách skill dựng phim đang có trên máy chủ, để giao diện cho chọn. */
  @Get("skills")
  skills() {
    return this.imports.listSkills();
  }

  /** Thêm một skill mới từ file .skill. Chỉ quản trị mới được thêm (mã bên trong skill sẽ được máy chủ chạy). */
  @Roles("admin")
  @Post("skills")
  @UseInterceptors(FileInterceptor("file", { limits: { fileSize: 60 * 1024 * 1024 } }))
  addSkill(@UploadedFile() file: Express.Multer.File | undefined, @Body() body: { replace?: string }) {
    return this.imports.addSkill(file, body.replace === "1");
  }

  @Post("script")
  @UseInterceptors(FileInterceptor("file", { limits: { fileSize: 20 * 1024 * 1024 } }))
  script(
    @UploadedFile() file: Express.Multer.File | undefined,
    @Body() body: { kind?: string; text?: string; tap?: string; skill?: string },
  ) {
    const kind = (body.kind ?? "") as ImportKind;
    if (!KINDS.includes(kind)) throw new BadRequestException("kind phải là kbtap, xlsx hoặc text.");
    const tap = body.tap ? Number(body.tap) : undefined;
    if (tap !== undefined && (!Number.isInteger(tap) || tap < 1 || tap > 999)) throw new BadRequestException("tap không hợp lệ.");
    return this.imports.importScript({ kind, file, text: body.text, tap, skill: body.skill });
  }
}
