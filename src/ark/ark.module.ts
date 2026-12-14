import { Module } from "@nestjs/common";
import { TypeOrmModule } from "@nestjs/typeorm";
import { ArkAsset, ArkTask, ExportRecord } from "../entities";
import { AssetLibService } from "./asset-lib.service";
import { UsageModule } from "../usage/usage.module";
import { ArkController } from "./ark.controller";
import { ArkService } from "./ark.service";
import { ExportService } from "./export.service";
import { VideoOpsService } from "./video-ops.service";

@Module({ imports: [TypeOrmModule.forFeature([ArkTask, ExportRecord, ArkAsset]), UsageModule], controllers: [ArkController], providers: [ArkService, ExportService, VideoOpsService, AssetLibService], exports: [AssetLibService] })
export class ArkModule {}
