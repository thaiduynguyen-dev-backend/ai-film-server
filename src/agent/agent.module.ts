import { Module } from "@nestjs/common";
import { TypeOrmModule } from "@nestjs/typeorm";
import { AgentChat } from "../entities/agent-chat.entity";
import { UsageModule } from "../usage/usage.module";
import { AgentController } from "./agent.controller";
import { PythonService } from "../python/python.service";
import { AgentService } from "./agent.service";
import { ClipWriterService } from "./clip-writer.service";
import { ChatService } from "./chat.service";

@Module({ imports: [UsageModule, TypeOrmModule.forFeature([AgentChat])], controllers: [AgentController], providers: [AgentService, ChatService, ClipWriterService, PythonService] })
export class AgentModule {}
