import { Module } from "@nestjs/common";
import { PythonService } from "../python/python.service";
import { ImportsController } from "./imports.controller";
import { ImportsService } from "./imports.service";

@Module({ controllers: [ImportsController], providers: [ImportsService, PythonService], exports: [PythonService] })
export class ImportsModule {}
