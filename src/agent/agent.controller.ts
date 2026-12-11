import { Body, Controller, Delete, Get, Param, Patch, Post } from "@nestjs/common";
import { CurrentUser, Roles } from "../auth/auth.decorators";
import type { User } from "../entities";
import { AgentService, type AgentInput } from "./agent.service";
import { CHAT_SKILLS, ChatService } from "./chat.service";

/** Agent viết kịch bản từ ý tưởng. Gọi API trả phí nên chỉ editor trở lên. */
@Roles("editor")
@Controller("agent")
export class AgentController {
  constructor(private readonly agent: AgentService, private readonly chat: ChatService) {}

  @Get("status")
  status() {
    return { ...this.agent.status(), skills: CHAT_SKILLS };
  }

  @Post("runs")
  start(@Body() body: AgentInput, @CurrentUser() user: User) {
    return this.agent.start({ ...(body ?? {}), userId: user?.id ?? null });
  }

  @Get("runs/:id")
  get(@Param("id") id: string) {
    return this.agent.get(id);
  }

  // ----- Chat với Agent (lưu DB) -----

  @Get("chats")
  chats(@CurrentUser() user: User) {
    return this.chat.list(user?.id ?? null);
  }

  @Post("chats")
  createChat(@Body() body: { idea?: string; ratio?: string; model?: string; mock?: boolean; skill?: string }, @CurrentUser() user: User) {
    return this.chat.create({ ...(body ?? {}), userId: user?.id ?? null });
  }

  @Get("chats/:id")
  chatGet(@Param("id") id: string, @CurrentUser() user: User) {
    return this.chat.get(id, user?.id ?? null);
  }

  @Post("chats/:id/messages")
  chatSend(@Param("id") id: string, @Body() body: { text?: string }, @CurrentUser() user: User) {
    return this.chat.send(id, user?.id ?? null, body?.text ?? "");
  }

  @Patch("chats/:id")
  chatPatch(@Param("id") id: string, @Body() body: Parameters<ChatService["patch"]>[2], @CurrentUser() user: User) {
    return this.chat.patch(id, user?.id ?? null, body ?? {});
  }

  @Delete("chats/:id")
  chatRemove(@Param("id") id: string, @CurrentUser() user: User) {
    return this.chat.remove(id, user?.id ?? null);
  }
}
