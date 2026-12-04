import { Module } from "@nestjs/common";
import { TypeOrmModule } from "@nestjs/typeorm";
import { ArkModule } from "./ark/ark.module";
import { AssetsModule } from "./assets/assets.module";
import { AuthModule } from "./auth/auth.module";
import { dbOptions } from "./db/options";
import { DocsModule } from "./docs/docs.module";
import { HealthModule } from "./health/health.module";
import { ImportsModule } from "./imports/imports.module";
import { StorageModule } from "./storage/storage.module";
import { UsersModule } from "./users/users.module";

@Module({
  imports: [TypeOrmModule.forRoot(dbOptions()), StorageModule, UsersModule, AuthModule, HealthModule, ImportsModule, AssetsModule, ArkModule, DocsModule],
})
export class AppModule {}
