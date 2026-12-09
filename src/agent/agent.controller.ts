import { Body, Controller, Get, Param, Post } from "@nestjs/common";
import { Roles } from "../auth/auth.decorators";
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
  start(@Body() body: AgentInput) {
    return this.agent.start(body ?? {});
  }

  @Get("runs/:id")
  get(@Param("id") id: string) {
    return this.agent.get(id);
  }
}
