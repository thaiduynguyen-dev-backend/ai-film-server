import { Body, Controller, Delete, Get, Put, Query } from "@nestjs/common";
import { CurrentUser, Roles } from "../auth/auth.decorators";
import type { User } from "../entities";
import { DocsService } from "./docs.service";

/** Đồng bộ dữ liệu làm việc của dự án lên máy chủ (thay cho chỉ lưu trong trình duyệt). */
@Controller("docs")
export class DocsController {
  constructor(private readonly docs: DocsService) {}

  @Get()
  list(@Query("prefix") prefix = "afs-", @Query("meta") meta?: string) {
    return this.docs.list(prefix, meta === "1");
  }

  @Get("one")
  get(@Query("scope") scope: string) {
    return this.docs.get(scope);
  }

  @Roles("editor")
  @Put()
  put(@Body() body: { scope: string; data: string }, @CurrentUser() user: User) {
    return this.docs.put(body?.scope, body?.data, user?.id ?? null);
  }

  @Roles("editor")
  @Delete()
  remove(@Query("scope") scope: string) {
    return this.docs.remove(scope);
  }
}
