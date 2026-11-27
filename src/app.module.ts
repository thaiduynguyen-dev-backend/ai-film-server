import { Module } from "@nestjs/common";
import { TypeOrmModule } from "@nestjs/typeorm";
import { AuthModule } from "./auth/auth.module";
import { dbOptions } from "./db/options";
import { HealthModule } from "./health/health.module";
import { StorageModule } from "./storage/storage.module";
import { UsersModule } from "./users/users.module";

@Module({
  imports: [TypeOrmModule.forRoot(dbOptions()), StorageModule, UsersModule, AuthModule, HealthModule],
})
export class AppModule {}
