import { Module } from "@nestjs/common";
import { TypeOrmModule } from "@nestjs/typeorm";
import { ArkTask } from "../entities";
import { ArkController } from "./ark.controller";
import { ArkService } from "./ark.service";
import { ExportService } from "./export.service";

@Module({ imports: [TypeOrmModule.forFeature([ArkTask])], controllers: [ArkController], providers: [ArkService, ExportService] })
export class ArkModule {}
