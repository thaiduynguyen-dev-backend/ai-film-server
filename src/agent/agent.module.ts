import { Module } from "@nestjs/common";
import { TypeOrmModule } from "@nestjs/typeorm";
import { AgentChat } from "../entities/agent-chat.entity";
import { UsageModule } from "../usage/usage.module";
import { AgentController } from "./agent.controller";
import { AgentService } from "./agent.service";
import { ChatService } from "./chat.service";

@Module({ imports: [UsageModule, TypeOrmModule.forFeature([AgentChat])], controllers: [AgentController], providers: [AgentService, ChatService] })
export class AgentModule {}
