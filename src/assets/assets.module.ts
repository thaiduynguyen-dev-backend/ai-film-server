import { Module } from "@nestjs/common";
import { ArkModule } from "../ark/ark.module";
import { AssetsController } from "./assets.controller";

@Module({ imports: [ArkModule], controllers: [AssetsController] })
export class AssetsModule {}
