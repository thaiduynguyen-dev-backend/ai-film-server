import { CanActivate, ExecutionContext, ForbiddenException, Injectable } from "@nestjs/common";
import { Reflector } from "@nestjs/core";
import type { Request } from "express";
import type { Role } from "../domain/types";
import type { User } from "../entities";
import { IS_PUBLIC, ROLES_KEY } from "./auth.decorators";
import { AuthService } from "./auth.service";

/** Guard toàn cục: mọi route phải đăng nhập, trừ route có @Public(). */
@Injectable()
export class AuthGuard implements CanActivate {
  constructor(private readonly reflector: Reflector, private readonly auth: AuthService) {}

  async canActivate(ctx: ExecutionContext): Promise<boolean> {
    const targets = [ctx.getHandler(), ctx.getClass()];
    if (this.reflector.getAllAndOverride<boolean>(IS_PUBLIC, targets)) return true;

    const req = ctx.switchToHttp().getRequest<Request & { user?: User }>();
    const user = await this.auth.authenticate(req);
    req.user = user;

    const roles = this.reflector.getAllAndOverride<Role[]>(ROLES_KEY, targets);
    if (roles?.length && user.role !== "admin" && !roles.includes(user.role)) {
      throw new ForbiddenException("Vai trò của bạn không được làm việc này.");
    }
    return true;
  }
}
