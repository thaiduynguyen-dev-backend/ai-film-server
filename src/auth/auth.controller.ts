import { Body, Controller, Get, HttpCode, Post, Res, UseGuards } from "@nestjs/common";
import { IsBoolean, IsOptional, IsString, MaxLength, MinLength } from "class-validator";
import type { Response } from "express";
import { env } from "../config/env";
import type { User } from "../entities";
import { CurrentUser, Public } from "./auth.decorators";
import { AuthService, type Issued } from "./auth.service";
import { RateLimit, RateLimitGuard } from "./rate-limit";

class SessionDto {
  @IsString()
  @MinLength(20)
  @MaxLength(8192)
  idToken: string;
}

class LoginDto {
  @IsString()
  @MaxLength(300)
  email: string;

  @IsString()
  @MinLength(1)
  @MaxLength(200)
  password: string;

  @IsOptional()
  @IsBoolean()
  remember?: boolean;
}

class ChangePasswordDto {
  @IsOptional()
  @IsString()
  @MaxLength(200)
  currentPassword?: string;

  @IsString()
  @MaxLength(200)
  newPassword: string;
}

const publicUser = (u: User) => ({ id: u.id, email: u.email, name: u.name, photoUrl: u.photoUrl, role: u.role, hasPassword: !!u.passwordHash });

@Controller("auth")
@UseGuards(RateLimitGuard)
export class AuthController {
  constructor(private readonly auth: AuthService) {}

  /** Client dùng để biết đang ở chế độ nào (tự cho qua hay đăng nhập thật). */
  @Public()
  @Get("mode")
  mode() {
    return { mode: this.auth.mode };
  }

  @Get("me")
  me(@CurrentUser() user: User) {
    return { user: publicUser(user), mode: this.auth.mode };
  }

  /** Email + mật khẩu. Tối đa 10 lần mỗi phút. */
  @Public()
  @RateLimit("login", 10)
  @Post("login")
  @HttpCode(200)
  async login(@Body() dto: LoginDto, @Res({ passthrough: true }) res: Response) {
    const r = await this.auth.loginWithPassword(dto.email, dto.password, dto.remember !== false);
    this.setCookie(res, r);
    return { user: publicUser(r.user) };
  }

  /** Đăng nhập Google: client gửi ID token Firebase. Tối đa 20 lần mỗi phút. */
  @Public()
  @RateLimit("session", 20)
  @Post("session")
  @HttpCode(200)
  async session(@Body() dto: SessionDto, @Res({ passthrough: true }) res: Response) {
    const r = await this.auth.loginWithGoogle(dto.idToken);
    this.setCookie(res, r);
    return { user: publicUser(r.user) };
  }

  /** Đổi mật khẩu của chính mình; các thiết bị khác bị đăng xuất. */
  @RateLimit("password", 10)
  @Post("password")
  @HttpCode(200)
  async password(@CurrentUser() user: User, @Body() dto: ChangePasswordDto, @Res({ passthrough: true }) res: Response) {
    const r = await this.auth.changePassword(user, dto.currentPassword, dto.newPassword);
    this.setCookie(res, r);
    return { ok: true };
  }

  @Public()
  @Post("logout")
  @HttpCode(200)
  logout(@Res({ passthrough: true }) res: Response) {
    res.clearCookie(env().auth.cookieName, { path: "/" });
    return { ok: true };
  }

  private setCookie(res: Response, r: Issued) {
    const e = env();
    res.cookie(e.auth.cookieName, r.cookie, {
      ...(r.maxAgeMs ? { maxAge: r.maxAgeMs } : {}),
      httpOnly: true,
      secure: e.auth.cookieSecure,
      sameSite: "lax",
      path: "/",
    });
  }
}
