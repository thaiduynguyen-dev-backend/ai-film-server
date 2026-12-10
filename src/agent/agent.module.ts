import { Module } from "@nestjs/common";
import { UsageModule } from "../usage/usage.module";
import { AgentController } from "./agent.controller";
import { AgentService } from "./agent.service";

@Module({ imports: [UsageModule], controllers: [AgentController], providers: [AgentService] })
export class AgentModule {}
