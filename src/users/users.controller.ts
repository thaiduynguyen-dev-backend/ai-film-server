import { Body, Controller, Get, Param, ParseUUIDPipe, Patch, Post } from "@nestjs/common";
import { IsBoolean, IsEmail, IsIn, IsOptional, IsString, MaxLength } from "class-validator";
import { Roles } from "../auth/auth.decorators";
import { ROLES, type Role } from "../domain/types";
import { UsersService } from "./users.service";

class CreateUserDto {
  @IsEmail()
  email: string;

  @IsOptional()
  @IsString()
  @MaxLength(120)
  name?: string;

  @IsIn(ROLES)
  role: Role;

  @IsOptional()
  @IsString()
  @MaxLength(200)
  password?: string;
}

class ResetPasswordDto {
  @IsOptional()
  @IsString()
  @MaxLength(200)
  password?: string;
}

class UpdateUserDto {
  @IsOptional()
  @IsString()
  @MaxLength(120)
  name?: string;

  @IsOptional()
  @IsIn(ROLES)
  role?: Role;

  @IsOptional()
  @IsBoolean()
  active?: boolean;
}

/** Quản lý danh sách email được phép đăng nhập. Chỉ admin. */
@Roles("admin")
@Controller("users")
export class UsersController {
  constructor(private readonly users: UsersService) {}

  @Get()
  async list() {
    return (await this.users.list()).map((u) => this.users.view(u));
  }

  @Post()
  async create(@Body() dto: CreateUserDto) {
    return this.users.view(await this.users.create(dto));
  }

  @Patch(":id")
  async update(@Param("id", ParseUUIDPipe) id: string, @Body() dto: UpdateUserDto) {
    return this.users.view(await this.users.update(id, dto));
  }

  /** Đặt lại mật khẩu cho người khác. Người đó bị đăng xuất khỏi mọi thiết bị. Bỏ trống password thì server sinh mật khẩu ngẫu nhiên. */
  @Post(":id/reset-password")
  resetPassword(@Param("id", ParseUUIDPipe) id: string, @Body() dto: ResetPasswordDto) {
    return this.users.resetPassword(id, dto.password);
  }
}
