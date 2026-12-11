import { BadRequestException, ConflictException, Injectable, Logger, NotFoundException } from "@nestjs/common";
import { InjectRepository } from "@nestjs/typeorm";
import { randomUUID } from "node:crypto";
import { Repository } from "typeorm";
import { env } from "../config/env";
import { AgentChat, type ChatMsg, type StageState } from "../entities/agent-chat.entity";
import { UsageService } from "../usage/usage.service";
import { AgentService } from "./agent.service";

const STAGE_KEYS = ["script", "assets", "images", "clips", "video", "export"] as const;
const HISTORY_MAX = 40;
const IDEA_MAX = 4000;
const TEXT_MAX = 6000;

const SYSTEM_CHAT = [
  "Bạn là Agent biên kịch phim ngắn dọc (microdrama) để dựng bằng AI Seedance, trò chuyện trực tiếp với người làm phim trong một công cụ nội bộ.",
  "Việc của bạn ở khâu này: hỏi đáp để định hướng, rồi đề xuất premise, rồi cùng người dùng chốt trước khi viết kịch bản.",
  "Quy tắc trò chuyện:",
  "- Viết tiếng Việt, ngắn gọn, mỗi lượt chỉ hỏi MỘT câu. Không tự bịa chỗ mơ hồ, chỗ nào chưa rõ thì hỏi hoặc ghi CẦN XÁC NHẬN.",
  "- Thứ tự hỏi khởi động: số tập, phim dài mở hay mini-series kết đóng, thị trường. Bỏ qua câu người dùng đã trả lời rồi.",
  "- Khi đủ thông tin thì đề xuất đúng 3 hướng premise khác nhau, chờ người dùng chọn hoặc sửa. Chưa chốt thì chưa viết bản đồ tập.",
  "- Thoại trong kịch bản bằng tiếng Anh Mỹ, mỗi câu tối đa 12 từ. Không viết prompt ảnh hay prompt video ở khâu này.",
  "Định dạng đặc biệt (giao diện đọc được), đặt ở CUỐI tin, mỗi dòng một thẻ, không giải thích thẻ:",
  "- Gợi ý trả lời nhanh khi câu hỏi có vài đáp án ngắn: [[chips: đáp án 1 | đáp án 2 | đáp án 3]] (tối đa 5 đáp án, mỗi đáp án dưới 40 ký tự).",
  "- Khi đề xuất premise: ba dòng [[premise: Tiêu đề ngắn || Một câu hook]] và không dùng chips.",
].join("\n");

type Usage = { inTok: number; outTok: number; usd: number | null };

/** Chat với Agent: lưu hội thoại vào DB, gọi Claude có prompt cache, ghi chi tiêu vào sổ. */
@Injectable()
export class ChatService {
  private readonly log = new Logger("AgentChat");
  private readonly busy = new Set<string>();

  constructor(
    @InjectRepository(AgentChat) private readonly repo: Repository<AgentChat>,
    private readonly agent: AgentService,
    private readonly usage: UsageService,
  ) {}

  private fresh(): Record<string, StageState> {
    return Object.fromEntries(STAGE_KEYS.map((k, i) => [k, { status: i === 0 ? "running" : "todo", auto: false } as StageState]));
  }

  /** Model mặc định cho chat: Haiku nếu có (rẻ nhất), không thì model đã sẵn sàng rẻ nhất, không thì rỗng (mô phỏng). */
  private defaultModel(): string {
    const ready = this.agent.catalog().filter((m) => m.provider === "anthropic" && m.ready);
    const haiku = ready.find((m) => /haiku/i.test(m.model));
    if (haiku) return haiku.id;
    return [...ready].sort((a, b) => a.priceOut - b.priceOut)[0]?.id ?? "";
  }

  private async mine(id: string, userId: string | null): Promise<AgentChat> {
    const c = await this.repo.findOne({ where: { id } });
    if (!c || (c.userId && userId && c.userId !== userId)) throw new NotFoundException("Không thấy cuộc chat này.");
    return c;
  }

  async list(userId: string | null) {
    const rows = await this.repo.find({ where: userId ? { userId } : {}, order: { updatedAt: "DESC" }, take: 100 });
    // Danh sách không cần cả hội thoại
    return rows.map((c) => ({ ...c, messages: c.messages.slice(-1), messageCount: c.messages.length }));
  }

  get(id: string, userId: string | null) {
    return this.mine(id, userId);
  }

  async create(input: { userId: string | null; idea?: string; ratio?: string; model?: string }) {
    const idea = (input.idea ?? "").trim();
    if (!idea) throw new BadRequestException("Chưa có ý tưởng.");
    if (idea.length > IDEA_MAX) throw new BadRequestException(`Ý tưởng dài quá ${IDEA_MAX} ký tự.`);
    const cat = this.agent.catalog();
    if (input.model && !cat.some((m) => m.id === input.model)) throw new BadRequestException("Model không có trong danh sách.");
    const chat = this.repo.create({
      userId: input.userId,
      title: idea.split(/\r?\n/)[0].slice(0, 48).trim() || "Cuộc chat mới",
      ratio: input.ratio === "16:9" ? "16:9" : "9:16",
      model: input.model || this.defaultModel(),
      messages: [{ id: randomUUID(), role: "user", text: idea, at: Date.now() }],
      stages: this.fresh(),
      budget: 5,
      spent: 0,
      paused: false,
    });
    await this.repo.save(chat);
    return this.reply(chat);
  }

  async send(id: string, userId: string | null, textRaw: string) {
    const text = (textRaw ?? "").trim();
    if (!text) throw new BadRequestException("Tin nhắn trống.");
    if (text.length > TEXT_MAX) throw new BadRequestException(`Tin nhắn dài quá ${TEXT_MAX} ký tự.`);
    const chat = await this.mine(id, userId);
    if (chat.paused) throw new BadRequestException("Cuộc chat đang dừng khẩn cấp. Bấm Tiếp tục rồi nhắn lại.");
    chat.messages = [...chat.messages, { id: randomUUID(), role: "user", text, at: Date.now() }];
    await this.repo.save(chat);
    return this.reply(chat);
  }

  async patch(id: string, userId: string | null, p: { title?: string; stages?: Record<string, StageState>; budget?: number; paused?: boolean; model?: string }) {
    const c = await this.mine(id, userId);
    if (typeof p.title === "string" && p.title.trim()) c.title = p.title.trim().slice(0, 120);
    if (typeof p.budget === "number" && Number.isFinite(p.budget)) c.budget = Math.max(0, Math.min(1000, p.budget));
    if (typeof p.paused === "boolean") c.paused = p.paused;
    if (p.model !== undefined) {
      if (p.model && !this.agent.catalog().some((m) => m.id === p.model)) throw new BadRequestException("Model không có trong danh sách.");
      c.model = p.model;
    }
    if (p.stages && typeof p.stages === "object") {
      const next = { ...c.stages };
      for (const k of STAGE_KEYS) {
        const s = p.stages[k];
        if (s && ["todo", "running", "waiting", "done"].includes(s.status)) next[k] = { status: s.status, auto: !!s.auto };
      }
      c.stages = next;
    }
    return this.repo.save(c);
  }

  async remove(id: string, userId: string | null) {
    const c = await this.mine(id, userId);
    await this.repo.delete(c.id);
    return { ok: true };
  }

  // ----- Gọi model -----

  private async reply(chat: AgentChat) {
    if (this.busy.has(chat.id)) throw new ConflictException("Agent đang trả lời tin trước, chờ chút.");
    if (chat.budget > 0 && chat.spent >= chat.budget) throw new BadRequestException(`Đã chi $${chat.spent.toFixed(2)}, chạm trần $${chat.budget.toFixed(2)} của cuộc chat. Tăng trần ở khung Chi tiêu nếu muốn chat tiếp.`);
    this.busy.add(chat.id);
    try {
      const m = this.agent.catalog().find((x) => x.id === chat.model);
      const real = !!m && m.ready && m.provider === "anthropic";
      let raw: string;
      let u: Usage = { inTok: 0, outTok: 0, usd: null };
      if (real) {
        const r = await this.claude(m!.model, chat.messages, m!.priceIn, m!.priceOut);
        raw = r.text;
        u = r.usage;
      } else {
        raw = await this.fake(chat);
      }
      const msg = this.parse(raw);
      msg.model = real ? m!.id : "mô phỏng";
      msg.inTok = u.inTok;
      msg.outTok = u.outTok;
      msg.usd = u.usd;
      chat.messages = [...chat.messages, msg];
      if (u.usd) {
        chat.spent += u.usd;
        void this.usage.record({ kind: "agent", model: m!.id, usd: u.usd, inTok: u.inTok, outTok: u.outTok, ref: `chat:${chat.id}`, userId: chat.userId });
      }
      if (msg.premises?.length) chat.stages = { ...chat.stages, script: { ...(chat.stages.script ?? { auto: false }), status: "waiting" } };
      return await this.repo.save(chat);
    } finally {
      this.busy.delete(chat.id);
    }
  }

  /** Tách thẻ [[chips: ...]] và [[premise: ... || ...]] ra khỏi lời Agent. */
  private parse(raw: string): ChatMsg {
    const chips: string[] = [];
    const premises: { title: string; hook: string }[] = [];
    const text = raw
      .replace(/\[\[\s*chips\s*:\s*([^\]]*)\]\]/gi, (_, body: string) => {
        for (const c of body.split("|").map((s) => s.trim()).filter(Boolean)) chips.push(c.slice(0, 60));
        return "";
      })
      .replace(/\[\[\s*premise\s*:\s*([^\]]*)\]\]/gi, (_, body: string) => {
        const [title, ...hook] = body.split("||");
        if (title?.trim()) premises.push({ title: title.trim().slice(0, 80), hook: hook.join("||").trim().slice(0, 300) });
        return "";
      })
      .replace(/\n{3,}/g, "\n\n")
      .trim();
    return { id: randomUUID(), role: "agent", text: text || "(Agent không trả nội dung)", at: Date.now(), ...(chips.length && !premises.length ? { chips: chips.slice(0, 5) } : {}), ...(premises.length ? { premises: premises.slice(0, 3) } : {}) };
  }

  /** Lịch sử gửi cho model: Agent -> assistant, tin liên tiếp cùng vai gộp lại, bắt đầu bằng tin người dùng. */
  private history(messages: ChatMsg[]) {
    const out: { role: "user" | "assistant"; content: string }[] = [];
    for (const m of messages.slice(-HISTORY_MAX)) {
      const role = m.role === "user" ? "user" : "assistant";
      let content = m.text;
      if (m.premises?.length) content += `\n(Đã hiện ${m.premises.length} premise: ${m.premises.map((p) => `${p.title} - ${p.hook}`).join("; ")})`;
      const last = out[out.length - 1];
      if (last && last.role === role) last.content += `\n\n${content}`;
      else out.push({ role, content });
    }
    while (out.length && out[0].role !== "user") out.shift();
    return out;
  }

  private async claude(model: string, messages: ChatMsg[], priceIn: number, priceOut: number) {
    const key = env().agent.anthropicKey;
    const skill = await this.agent.skillText();
    // Quy tắc skill dài và không đổi giữa các lượt: đặt cache để các lượt sau chỉ tính 10% giá input
    const system: { type: "text"; text: string; cache_control?: { type: "ephemeral" } }[] = [{ type: "text", text: SYSTEM_CHAT }];
    if (skill) system.push({ type: "text", text: `=== QUY TẮC SKILL KỊCH BẢN ===\n${skill}`, cache_control: { type: "ephemeral" } });
    const res = await fetch("https://api.anthropic.com/v1/messages", {
      method: "POST",
      headers: { "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json" },
      body: JSON.stringify({ model, max_tokens: 2500, system, messages: this.history(messages) }),
      signal: AbortSignal.timeout(120_000),
    });
    const body = (await res.json().catch(() => null)) as {
      content?: { type: string; text?: string }[];
      usage?: { input_tokens?: number; output_tokens?: number; cache_creation_input_tokens?: number; cache_read_input_tokens?: number };
      error?: { message?: string };
    } | null;
    if (!res.ok) {
      this.log.warn(`Anthropic ${res.status}: ${body?.error?.message ?? "không rõ"}`);
      throw new BadRequestException(`Anthropic trả lỗi ${res.status}: ${body?.error?.message ?? "không rõ"}`);
    }
    const text = (body?.content ?? []).filter((c) => c.type === "text").map((c) => c.text ?? "").join("\n").trim();
    if (!text) throw new BadRequestException("Claude không trả nội dung.");
    const un = body?.usage?.input_tokens ?? 0;
    const cw = body?.usage?.cache_creation_input_tokens ?? 0;
    const cr = body?.usage?.cache_read_input_tokens ?? 0;
    const out = body?.usage?.output_tokens ?? 0;
    const priced = priceIn > 0 || priceOut > 0;
    // Ghi cache tính 1,25 lần giá input, đọc cache tính 0,1 lần
    const usd = priced ? ((un + cw * 1.25 + cr * 0.1) * priceIn + out * priceOut) / 1_000_000 : null;
    return { text, usage: { inTok: un + cw + cr, outTok: out, usd } as Usage };
  }

  /** Không có key: trả lời theo kịch bản mẫu để thử giao diện, không tốn tiền. */
  private async fake(chat: AgentChat): Promise<string> {
    await new Promise((r) => setTimeout(r, 600));
    const n = chat.messages.filter((m) => m.role === "user").length;
    const last = chat.messages[chat.messages.length - 1]?.text ?? "";
    const tag = "[Mô phỏng, chưa gọi model thật] ";
    if (n === 1) return `${tag}Mình nhận ý tưởng rồi. Phim này dự kiến bao nhiêu tập?\n[[chips: 1 tập (thử) | 5 tập | 10 tập | 20 tập trở lên]]`;
    if (n === 2) return `${tag}Ghi nhận: ${last}. Phim dài còn mở, hay mini-series kết đóng?\n[[chips: Phim dài, còn mở | Mini-series, kết đóng]]`;
    if (n === 3) return `${tag}Phim hướng tới thị trường nào?\n[[chips: Mỹ (tiếng Anh Mỹ) | Việt Nam | Chưa chắc, mình tự đề xuất]]`;
    if (n === 4) return `${tag}Đủ thông tin rồi, ba hướng premise:\n[[premise: Chiếc ví và lời thề || Ông lão nhận lại ví nhưng thứ ông giấu trong đó khiến cô bé bị truy tìm.]]\n[[premise: Người nhặt được sự thật || Hành động tử tế đầu tiên lật lại một vụ thừa kế bị chôn hai mươi năm.]]\n[[premise: Món nợ ở tiệm bánh || Người lạ được trả ví hóa ra là chủ nợ của gia đình cô.]]`;
    return `${tag}Đã ghi nhận: ${last}. Cần model thật (ANTHROPIC_API_KEY) để trả lời tiếp.`;
  }
}
