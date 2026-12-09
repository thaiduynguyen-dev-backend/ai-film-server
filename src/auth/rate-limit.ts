import { CanActivate, ExecutionContext, HttpException, HttpStatus, Injectable, SetMetadata } from "@nestjs/common";
import { Reflector } from "@nestjs/core";
import type { Request } from "express";

const hits = new Map<string, number[]>();
const WINDOW = 60_000;

/** Ghi một lần gọi. Trả false nếu trong 1 phút qua đã đủ `limit` lần (lần này bị chặn, không tính thêm). */
export function rateHit(key: string, limit: number, now = Date.now()): boolean {
  const arr = (hits.get(key) ?? []).filter((t) => now - t < WINDOW);
  if (arr.length >= limit) {
    hits.set(key, arr);
    return false;
  }
  arr.push(now);
  hits.set(key, arr);
  if (hits.size > 5000) for (const [k, v] of hits) if (!v.some((t) => now - t < WINDOW)) hits.delete(k);
  return true;
}

export const tooMany = () => new HttpException("Thử quá nhiều lần. Vui lòng đợi một phút rồi thử lại.", HttpStatus.TOO_MANY_REQUESTS);

const KEY = "rateLimit";
/** Giới hạn số lần gọi mỗi phút (theo địa chỉ IP) cho một route. */
export const RateLimit = (name: string, perMinute: number) => SetMetadata(KEY, { name, perMinute });

@Injectable()
export class RateLimitGuard implements CanActivate {
  constructor(private readonly reflector: Reflector) {}
  canActivate(ctx: ExecutionContext): boolean {
    const cfg = this.reflector.get<{ name: string; perMinute: number }>(KEY, ctx.getHandler());
    if (!cfg) return true;
    const req = ctx.switchToHttp().getRequest<Request>();
    if (!rateHit(`${cfg.name}:ip:${req.ip}`, cfg.perMinute)) throw tooMany();
    return true;
  }
}
