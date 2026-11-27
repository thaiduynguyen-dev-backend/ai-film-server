import { Body, Controller, Get, HttpCode, Post, Res } from "@nestjs/common";
import { IsString, MinLength } from "class-validator";
import type { Response } from "express";
import { env } from "../config/env";
import type { User } from "../entities";
import { CurrentUser, Public } from "./auth.decorators";
import { AuthService } from "./auth.service";

class SessionDto {
  @IsString()
  @MinLength(20)
  idToken: string;
}

const publicUser = (u: User) => ({ id: u.id, email: u.email, name: u.name, photoUrl: u.photoUrl, role: u.role });

@Controller("auth")
export class AuthController {
  constructor(private readonly auth: AuthService) {}

  /** Client dùng để biết đang ở chế độ nào (tự cho qua hay Google/Firebase). */
  @Public()
  @Get("mode")
  mode() {
    return { mode: this.auth.mode };
  }

  @Get("me")
  me(@CurrentUser() user: User) {
    return { user: publicUser(user), mode: this.auth.mode };
  }

  /** Sau khi đăng nhập Google ở client, gửi ID token vào đây để lấy cookie phiên httpOnly. */
  @Public()
  @Post("session")
  @HttpCode(200)
  async session(@Body() dto: SessionDto, @Res({ passthrough: true }) res: Response) {
    const { cookie, maxAgeMs, user } = await this.auth.createSession(dto.idToken);
    const e = env();
    res.cookie(e.auth.cookieName, cookie, {
      maxAge: maxAgeMs,
      httpOnly: true,
      secure: e.production,
      sameSite: "lax",
      path: "/",
    });
    return { user: publicUser(user) };
  }

  @Public()
  @Post("logout")
  @HttpCode(200)
  logout(@Res({ passthrough: true }) res: Response) {
    res.clearCookie(env().auth.cookieName, { path: "/" });
    return { ok: true };
  }
}
