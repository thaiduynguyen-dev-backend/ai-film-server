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
const FILE_MAX = 80_000;

type FileIn = { name?: string; content?: string };
/** File người dùng đính kèm: tối đa 3, chỉ lấy văn bản, cắt gọn */
const cleanFiles = (fs: FileIn[] | undefined) =>
  (Array.isArray(fs) ? fs : []).slice(0, 3).map((f) => ({ name: String(f?.name ?? "kich_ban.md").replace(/[\\/]/g, "_").slice(0, 100), content: String(f?.content ?? "").slice(0, FILE_MAX) })).filter((f) => f.content.trim());

/** Skill chọn được cho chat. Không chọn skill nào (rỗng) thì Agent làm tự do theo yêu cầu. */
export const CHAT_SKILLS = [{ id: "dung-phim-seedance-ver-35", label: "Dựng phim Seedance (ver 35)" }];

const SYSTEM_LINES = [
  "Bạn là Agent biên kịch phim ngắn dọc (microdrama) để dựng bằng AI Seedance, trò chuyện trực tiếp với người làm phim trong một công cụ nội bộ.",
  "Việc của bạn ở khâu này: hỏi đáp để định hướng, rồi đề xuất premise, rồi cùng người dùng chốt trước khi viết kịch bản.",
  "Quy tắc trò chuyện:",
  "- Viết tiếng Việt, ngắn gọn, mỗi lượt chỉ hỏi MỘT câu. Không tự bịa chỗ mơ hồ, chỗ nào chưa rõ thì hỏi hoặc ghi CẦN XÁC NHẬN.",
  "- Thứ tự hỏi khởi động: số tập, phim dài mở hay mini-series kết đóng, thị trường. Bỏ qua câu người dùng đã trả lời rồi.",
  "- Khi đủ thông tin thì đề xuất đúng 3 hướng premise khác nhau, chờ người dùng chọn hoặc sửa. Chưa chốt thì chưa viết bản đồ tập.",
  "- Thoại trong kịch bản bằng tiếng Anh Mỹ, mỗi câu tối đa 12 từ. Không viết prompt ảnh hay prompt video ở khâu này.",
  "Môi trường: bạn chỉ có khung chat này, KHÔNG chạy được script, KHÔNG tạo được file xlsx, và người dùng không chạy lệnh dòng lệnh nào cho bạn. Tuyệt đối không hướng dẫn chạy script hay lệnh (state_tool, kiem_tap, python...), không đề nghị tạo hay nhúng file xlsx, không nhắc các bước của skill cần script. Bỏ qua mọi bước như vậy trong quy tắc skill: chỉ áp dụng phần luật viết (cấu trúc, thoại, nhân quả, bí mật, gieo mầm...) và tự rà theo luật đó trong lúc viết.",
  "Kịch bản bạn viết ra đi qua khối [[file: ...]]: công cụ có nút nhập file .md vào dự án và bước sau (tài sản, prompt clip, video) do công cụ làm, không phải bạn. Nói với người dùng đúng điều đó khi họ hỏi 'làm gì tiếp'.",
  "Định dạng đặc biệt (giao diện đọc được), đặt ở CUỐI tin, mỗi dòng một thẻ, không giải thích thẻ:",
  "- Gợi ý trả lời nhanh khi câu hỏi có vài đáp án ngắn: [[chips: đáp án 1 | đáp án 2 | đáp án 3]] (tối đa 5 đáp án, mỗi đáp án dưới 40 ký tự).",
  "- Khi đề xuất premise: ba dòng [[premise: Tiêu đề ngắn || Một câu hook]] và không dùng chips.",
  "- Khi người dùng nhờ viết kịch bản (hoặc bạn viết xong một tập sau khi premise đã chốt): đặt TOÀN BỘ nội dung kịch bản trong một khối [[file: ten_file.md]] ... [[/file]] (tên không dấu, chữ thường, nối bằng gạch dưới, ví dụ kich_ban_t1.md). Trong file dùng tiêu đề Markdown để công cụ nhập được: '# Tập N: tên', '## Nhân vật', '## Đạo cụ', '## Bối cảnh' (mỗi mục một dòng gạch đầu dòng 'Tên: mô tả'), '## Giọng nói', rồi '## Cảnh 1', '## Cảnh 2'… với thoại dạng TÊN: \"câu thoại\".",
  "  NGÔN NGỮ FILE: toàn bộ nội dung trong file viết bằng TIẾNG ANH (tên tài sản, mô tả, hành động, thoại), vì model ảnh và video chỉ hiểu tiếng Anh. Tên tài sản là từ tiếng Anh PascalCase, ngắn, gợi đúng vật (ví dụ MonkeyKing, TigerMother, BambooForest, StoneMonkey), tuyệt đối không dùng tiếng Việt bỏ dấu như DanKhi, HoMe, RungTre. Giữ các tiêu đề mục đúng như trên (Nhân vật, Đạo cụ...) để công cụ nhập đọc được. Phần chat ngoài khối vẫn nói tiếng Việt với người dùng, nhưng khi nhắc tới tài sản thì dùng tên tiếng Anh đó.",
  "  Nội dung trong khối là file hoàn chỉnh, gồm nhân vật, đạo cụ, địa điểm, giọng nói đã định sẵn và các beat. Phần chat nằm ngoài khối chỉ tóm tắt ngắn và liệt kê CẦN XÁC NHẬN, không chép lại kịch bản.",
  "  Nếu người dùng đòi viết trước khi chốt premise thì vẫn viết, nhưng ghi rõ các giả định ở đầu file. Sửa kịch bản thì gửi lại file đầy đủ với cùng tên.",
  "- Khi người dùng đính kèm file kịch bản (khối [[file: ...]] nằm trong tin của họ): đọc kỹ rồi review ngắn gọn gồm điểm mạnh, lỗi hoặc chỗ yếu cụ thể (đánh số), và CẦN XÁC NHẬN nếu có. Kết thúc bằng MỘT câu hỏi người dùng muốn làm gì tiếp (sửa, viết tiếp tập sau, hay đi tiếp sang dựng). Không viết lại cả file khi chưa được nhờ; được nhờ sửa thì gửi lại file đầy đủ cùng tên trong khối [[file: ...]].",
];
const FORMAT_LINES = SYSTEM_LINES.slice(SYSTEM_LINES.findIndex((l) => l.startsWith("Định dạng đặc biệt")));
const SYSTEM_SKILL = SYSTEM_LINES.join("\n");
/** Không dùng skill: không ép quy trình hỏi đáp hay luật của skill, chỉ giữ định dạng thẻ để giao diện đọc được. */
const SYSTEM_FREE = [
  "Bạn là trợ lý biên kịch phim ngắn dọc (microdrama) để dựng bằng AI, trò chuyện trực tiếp với người làm phim trong một công cụ nội bộ.",
  "Không theo quy trình cố định nào: làm đúng điều người dùng yêu cầu, chỉ hỏi lại khi thiếu thông tin quan trọng. Viết tiếng Việt, ngắn gọn.",
  "Bạn chỉ có khung chat này: không chạy được script, không tạo được file xlsx, không hướng dẫn người dùng chạy lệnh. File kịch bản đi qua khối [[file: ...]] để công cụ nhập vào dự án.",
  ...FORMAT_LINES,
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

  async create(input: { userId: string | null; idea?: string; ratio?: string; model?: string; mock?: boolean; skill?: string; files?: FileIn[] }) {
    if (input.skill && !CHAT_SKILLS.some((s) => s.id === input.skill)) throw new BadRequestException("Skill không có trong danh sách.");
    const files = cleanFiles(input.files);
    const idea = (input.idea ?? "").trim() || (files.length ? "Mình gửi kịch bản này, bạn review giúp mình." : "");
    if (!idea) throw new BadRequestException("Chưa có ý tưởng.");
    if (idea.length > IDEA_MAX) throw new BadRequestException(`Ý tưởng dài quá ${IDEA_MAX} ký tự.`);
    const cat = this.agent.catalog();
    if (input.model && !cat.some((m) => m.id === input.model)) throw new BadRequestException("Model không có trong danh sách.");
    const chat = this.repo.create({
      userId: input.userId,
      title: (files.length && !(input.idea ?? "").trim() ? files[0].name.replace(/\.[A-Za-z0-9]{1,5}$/, "").replace(/_/g, " ") : idea.split(/\r?\n/)[0]).slice(0, 48).trim() || "Cuộc chat mới",
      ratio: input.ratio === "16:9" ? "16:9" : "9:16",
      // mock=true: chạy thử (mô phỏng, không gọi model, không tốn tiền)
      model: input.mock ? "" : input.model || this.defaultModel(),
      skill: input.skill === undefined ? "" : input.skill, // mặc định không dùng skill: Agent làm tự do
      messages: [{ id: randomUUID(), role: "user", text: idea, at: Date.now(), ...(files.length ? { files } : {}) }],
      stages: this.fresh(),
      budget: 5,
      spent: 0,
      paused: false,
    });
    await this.repo.save(chat);
    return this.reply(chat);
  }

  async send(id: string, userId: string | null, textRaw: string, filesRaw?: FileIn[]) {
    const files = cleanFiles(filesRaw);
    const text = (textRaw ?? "").trim() || (files.length ? "Mình gửi file này, bạn xem giúp mình." : "");
    if (!text) throw new BadRequestException("Tin nhắn trống.");
    if (text.length > TEXT_MAX) throw new BadRequestException(`Tin nhắn dài quá ${TEXT_MAX} ký tự.`);
    const chat = await this.mine(id, userId);
    if (chat.paused) throw new BadRequestException("Cuộc chat đang dừng khẩn cấp. Bấm Tiếp tục rồi nhắn lại.");
    chat.messages = [...chat.messages, { id: randomUUID(), role: "user", text, at: Date.now(), ...(files.length ? { files } : {}) }];
    await this.repo.save(chat);
    return this.reply(chat);
  }

  async patch(id: string, userId: string | null, p: { title?: string; stages?: Record<string, StageState>; budget?: number; paused?: boolean; model?: string; skill?: string }) {
    const c = await this.mine(id, userId);
    if (typeof p.title === "string" && p.title.trim()) c.title = p.title.trim().slice(0, 120);
    if (typeof p.budget === "number" && Number.isFinite(p.budget)) c.budget = Math.max(0, Math.min(1000, p.budget));
    if (typeof p.paused === "boolean") c.paused = p.paused;
    if (p.model !== undefined) {
      if (p.model && !this.agent.catalog().some((m) => m.id === p.model)) throw new BadRequestException("Model không có trong danh sách.");
      c.model = p.model;
    }
    if (p.skill !== undefined) {
      if (p.skill && !CHAT_SKILLS.some((s) => s.id === p.skill)) throw new BadRequestException("Skill không có trong danh sách.");
      c.skill = p.skill;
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
        const r = await this.claude(m!.model, chat.messages, m!.priceIn, m!.priceOut, chat.skill);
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
      if (msg.premises?.length || msg.files?.length) chat.stages = { ...chat.stages, script: { ...(chat.stages.script ?? { auto: false }), status: "waiting" } };
      return await this.repo.save(chat);
    } finally {
      this.busy.delete(chat.id);
    }
  }

  /** Tách thẻ [[chips: ...]] và [[premise: ... || ...]] ra khỏi lời Agent. */
  private parse(raw: string): ChatMsg {
    const chips: string[] = [];
    const premises: { title: string; hook: string }[] = [];
    const files: { name: string; content: string }[] = [];
    const text = raw
      .replace(/\[\[\s*file\s*:\s*([^\]]+?)\s*\]\]([\s\S]*?)\[\[\s*\/file\s*\]\]/gi, (_, name: string, body: string) => {
        const base = (name.split(/[\\/]/).pop() ?? "kich_ban").normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/gi, "d").replace(/\s+/g, "_").replace(/[^A-Za-z0-9._-]+/g, "_").slice(0, 100) || "kich_ban";
        const content = body.trim().slice(0, 200_000);
        if (content) files.push({ name: /\.[A-Za-z0-9]{1,5}$/.test(base) ? base : `${base}.md`, content });
        return "";
      })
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
    return { id: randomUUID(), role: "agent", text: text || (files.length ? "Mình đã viết xong, file ở dưới." : "(Agent không trả nội dung)"), at: Date.now(), ...(chips.length && !premises.length ? { chips: chips.slice(0, 5) } : {}), ...(premises.length ? { premises: premises.slice(0, 3) } : {}), ...(files.length ? { files } : {}) };
  }

  /** Lịch sử gửi cho model: Agent -> assistant, tin liên tiếp cùng vai gộp lại, bắt đầu bằng tin người dùng. */
  private history(messages: ChatMsg[]) {
    const out: { role: "user" | "assistant"; content: string }[] = [];
    for (const m of messages.slice(-HISTORY_MAX)) {
      const role = m.role === "user" ? "user" : "assistant";
      let content = m.text;
      if (m.files?.length) content += m.files.map((f) => `\n[[file: ${f.name}]]\n${f.content}\n[[/file]]`).join("");
      if (m.premises?.length) content += `\n(Đã hiện ${m.premises.length} premise: ${m.premises.map((p) => `${p.title} - ${p.hook}`).join("; ")})`;
      const last = out[out.length - 1];
      if (last && last.role === role) last.content += `\n\n${content}`;
      else out.push({ role, content });
    }
    while (out.length && out[0].role !== "user") out.shift();
    return out;
  }

  private async claude(model: string, messages: ChatMsg[], priceIn: number, priceOut: number, skillId: string) {
    const key = env().agent.anthropicKey;
    const skill = skillId ? await this.agent.skillText(skillId) : "";
    // Quy tắc skill dài và không đổi giữa các lượt: đặt cache để các lượt sau chỉ tính 10% giá input
    const system: { type: "text"; text: string; cache_control?: { type: "ephemeral" } }[] = [{ type: "text", text: skillId ? SYSTEM_SKILL : SYSTEM_FREE }];
    if (skill) system.push({ type: "text", text: `=== QUY TẮC SKILL ===\n${skill}`, cache_control: { type: "ephemeral" } });
    const res = await fetch("https://api.anthropic.com/v1/messages", {
      method: "POST",
      headers: { "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json" },
      body: JSON.stringify({ model, max_tokens: 8000, system, messages: this.history(messages) }),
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
