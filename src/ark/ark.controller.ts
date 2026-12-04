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
