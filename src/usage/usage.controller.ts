import { Controller, Get, Query } from "@nestjs/common";
import { UsageService } from "./usage.service";

/** Thống kê chi tiêu BytePlus (video, ảnh) và agent. Mọi người dùng đã đăng nhập xem được. */
@Controller("usage")
export class UsageController {
  constructor(private readonly usage: UsageService) {}

  @Get()
  summary(@Query("days") days?: string) {
    return this.usage.summary(Number(days) || 30);
  }
}
