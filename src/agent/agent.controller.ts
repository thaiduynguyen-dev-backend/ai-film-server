import { Body, Controller, Get, Param, Post } from "@nestjs/common";
import { CurrentUser, Roles } from "../auth/auth.decorators";
import type { User } from "../entities";
import { AgentService, type AgentInput } from "./agent.service";

/** Agent viết kịch bản từ ý tưởng. Gọi API trả phí nên chỉ editor trở lên. */
@Roles("editor")
@Controller("agent")
export class AgentController {
  constructor(private readonly agent: AgentService) {}

  @Get("status")
  status() {
    return this.agent.status();
  }

  @Post("runs")
  start(@Body() body: AgentInput, @CurrentUser() user: User) {
    return this.agent.start({ ...(body ?? {}), userId: user?.id ?? null });
  }

  @Get("runs/:id")
  get(@Param("id") id: string) {
    return this.agent.get(id);
  }
}
