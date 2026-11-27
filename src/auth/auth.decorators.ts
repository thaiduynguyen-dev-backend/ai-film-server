import { createParamDecorator, ExecutionContext, SetMetadata } from "@nestjs/common";
import type { Role } from "../domain/types";
import type { User } from "../entities";

export const IS_PUBLIC = "isPublic";
/** Cho phép gọi không cần đăng nhập (ví dụ /health, callback của BytePlus đã có chuỗi bí mật riêng). */
export const Public = () => SetMetadata(IS_PUBLIC, true);

export const ROLES_KEY = "roles";
/** Giới hạn theo vai trò. admin luôn được qua. */
export const Roles = (...roles: Role[]) => SetMetadata(ROLES_KEY, roles);

export const CurrentUser = createParamDecorator((_: unknown, ctx: ExecutionContext): User => {
  return ctx.switchToHttp().getRequest().user;
});
