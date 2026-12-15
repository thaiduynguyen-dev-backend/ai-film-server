import { BadRequestException, Body, Controller, Delete, Get, Param, Patch, Post } from "@nestjs/common";
import { CurrentUser, Roles } from "../auth/auth.decorators";
import type { User } from "../entities";
import { AgentService, type AgentInput } from "./agent.service";
import { CHAT_SKILLS, ChatService } from "./chat.service";
import { ClipWriterService, type ClipInput } from "./clip-writer.service";

/** Agent viết kịch bản từ ý tưởng. Gọi API trả phí nên chỉ editor trở lên. */
@Roles("editor")
@Controller("agent")
export class AgentController {
  constructor(private readonly agent: AgentService, private readonly chat: ChatService, private readonly clips: ClipWriterService) {}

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

  /** Agent viết prompt video cho các clip, tự kiểm bằng script của skill và tự sửa. Chạy nền, hỏi tiến độ bằng GET. */
  @Post("clip-runs")
  startClips(@Body() body: ClipInput, @CurrentUser() user: User) {
    return this.clips.start({ ...(body ?? {}), userId: user?.id ?? null });
  }

  @Get("clip-runs/:id")
  getClips(@Param("id") id: string) {
    return this.clips.get(id);
  }

  /** Agent viết prompt ảnh Seedream từ ý ngắn của người dùng (dùng ở hộp "Tạo ảnh từ..." trên canvas). Gọi một lần, rẻ (Haiku). */
  @Post("image-prompt")
  async imagePrompt(@Body() b: { name?: string; type?: string; desc?: string; context?: string; idea?: string; useRef?: boolean; replace?: boolean; ratio?: string }, @CurrentUser() user: User) {
    const idea = (b?.idea ?? "").trim().slice(0, 1500);
    const desc = (b?.desc ?? "").trim().slice(0, 1500);
    const context = (b?.context ?? "").trim().slice(0, 2500);
    if (!idea && !desc && !context) throw new BadRequestException("Gõ ý ngắn (ví dụ: áo khoác đỏ, nền xám) hoặc để tài sản có mô tả sẵn hoặc có đoạn kịch bản nhắc tới.");
    const system = [
      "Bạn viết prompt ảnh cho Seedream (tạo ảnh tham chiếu nhân vật, đạo cụ, địa điểm của phim ngắn dọc). Viết bằng tiếng Anh, 50 đến 120 từ, một đoạn liền, không xuống dòng, không giải thích, không dùng dấu ngoặc kép bao quanh.",
      "Nội dung: chủ thể, trang phục hoặc chất liệu, tư thế hoặc góc nhìn, ánh sáng, nền. Nhân vật: ảnh toàn thân hoặc nửa người rõ mặt, nền trơn. Đạo cụ: một vật, nền trơn, chi tiết chất liệu. Địa điểm: không có người.",
      "Không viết chữ hay logo trên ảnh, không nhắc tên thương hiệu, không bịa chi tiết người dùng không nói.",
    ].join("\n");
    const prompt = [
      `Tài sản: ${b?.name ?? ""}${b?.type ? ` (${b.type})` : ""}. Tỉ lệ ảnh: ${b?.ratio ?? "9:16"}.`,
      desc ? `Mô tả/prompt hiện có của tài sản: ${desc}` : "",
      context ? `Các đoạn kịch bản nhắc tới tài sản này (chỉ dùng chi tiết thật sự có, không bịa thêm):\n${context}` : "",
      b?.useRef ? "Có ảnh gốc làm tham chiếu: prompt chỉ cần nói rõ GIỮ gì (khuôn mặt, dáng, bố cục, phong cách) và ĐỔI gì theo ý người dùng." : "Không có ảnh tham chiếu: mô tả đầy đủ từ đầu.",
      b?.replace ? "Ảnh mới sẽ thay ảnh cũ của chính tài sản này." : "Ảnh mới ra node riêng, ảnh gốc giữ nguyên.",
      idea ? `Ý của người dùng: ${idea}` : "Người dùng chưa gõ ý, viết lại từ mô tả hiện có cho sát và rõ hơn.",
    ].filter(Boolean).join("\n");
    const r = await this.agent.complete({ system, user: prompt, maxTokens: 400, ref: `image-prompt:${b?.name ?? ""}`, userId: user?.id ?? null });
    return { prompt: r.text.replace(/^["'`]+|["'`]+$/g, "").replace(/\s*\n+\s*/g, " ").trim(), usd: r.usd, model: r.model };
  }

  // ----- Chat với Agent (lưu DB) -----

  @Get("chats")
  chats(@CurrentUser() user: User) {
    return this.chat.list(user?.id ?? null);
  }

  @Post("chats")
  createChat(@Body() body: { idea?: string; ratio?: string; model?: string; mock?: boolean; skill?: string; files?: { name?: string; content?: string }[] }, @CurrentUser() user: User) {
    return this.chat.create({ ...(body ?? {}), userId: user?.id ?? null });
  }

  @Get("chats/:id")
  chatGet(@Param("id") id: string, @CurrentUser() user: User) {
    return this.chat.get(id, user?.id ?? null);
  }

  @Post("chats/:id/messages")
  chatSend(@Param("id") id: string, @Body() body: { text?: string; files?: { name?: string; content?: string }[] }, @CurrentUser() user: User) {
    return this.chat.send(id, user?.id ?? null, body?.text ?? "", body?.files);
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
