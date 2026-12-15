import { BadRequestException, Injectable, Logger, NotFoundException } from "@nestjs/common";
import { randomUUID } from "node:crypto";
import { readFile } from "node:fs/promises";
import { resolve } from "node:path";
import { env } from "../config/env";
import { UsageService } from "../usage/usage.service";

export type AgentStep = {
  id: number;
  role: "writer" | "reviewer" | "reviser";
  label: string;
  provider: "anthropic" | "openai" | "mock";
  model: string;
  status: "running" | "done" | "failed";
  text: string;
  inTok: number;
  outTok: number;
  /** null khi chưa nhập giá nên không tính được tiền */
  costUsd: number | null;
  ms: number;
};

export type AgentRun = {
  id: string;
  userId?: string | null;
  status: "running" | "done" | "failed";
  idea: string;
  ratio: string;
  mock: boolean;
  writer: string;
  reviewer: string;
  steps: AgentStep[];
  result?: string;
  error?: string;
  costUsd: number | null;
  createdAt: number;
};

export type AgentInput = { userId?: string | null; idea?: string; ratio?: string; episodes?: number; writer?: string; reviewer?: string };

export type AgentModel = { id: string; provider: "anthropic" | "openai"; model: string; priceIn: number; priceOut: number; ready: boolean };

/** Model Claude có sẵn giá mặc định (USD mỗi triệu token, tra 10/12/2026). Model OpenAI do người dùng khai trong AGENT_MODELS. */
const BUILTIN: [string, number, number][] = [
  ["claude-opus-5-5", 4, 20],
  ["claude-sonnet-5-5", 2, 10],
  ["claude-haiku-5-5", 0.1, 0.5],
  ["claude-fable-5-2", 8, 40],
];

const IDEA_MAX = 4000;
const SKILL_MAX = 24_000;
const KEEP_RUNS = 50;

const SYSTEM_WRITER = [
  "Bạn là biên kịch phim ngắn dọc 9:16 (microdrama) để dựng bằng AI Seedance.",
  "Viết kịch bản hoàn toàn bằng tiếng Anh Mỹ (tên tài sản dạng PascalCase tiếng Anh như MonkeyKing, TigerMother, không dùng tiếng Việt bỏ dấu; mô tả, hành động, thoại), mỗi câu thoại tối đa 12 từ.",
  "Chỗ mơ hồ thì ghi vào mục CẦN XÁC NHẬN, không tự bịa. Không viết prompt ảnh hay prompt video.",
].join("\n");

const SYSTEM_REVIEWER = [
  "Bạn là người review kịch bản phim ngắn dọc. Chỉ ra lỗi cụ thể, đánh số, theo các tiêu chí:",
  "thoại quá 12 từ, nhân quả đứt, hook và kết tập yếu, chi tiết không quay được, chỗ nối tập.",
  "Nếu kịch bản đạt, trả lời đúng một dòng: DAT.",
].join("\n");

/** Chạy agent: Claude viết, GPT review chéo, Claude sửa theo review. Chạy nền, tiến độ hỏi qua get(). */
@Injectable()
export class AgentService {
  private readonly log = new Logger("Agent");
  private readonly runs = new Map<string, AgentRun>();

  constructor(private readonly usage: UsageService) {}

  /** Danh sách model chọn được: Claude có sẵn, cộng các model khai trong AGENT_MODELS. */
  catalog(): AgentModel[] {
    const a = env().agent;
    const out = new Map<string, AgentModel>();
    const add = (provider: "anthropic" | "openai", model: string, priceIn: number, priceOut: number) => {
      const id = `${provider}:${model}`;
      out.set(id, { id, provider, model, priceIn, priceOut, ready: provider === "anthropic" ? !!a.anthropicKey : !!a.openaiKey });
    };
    for (const [m, i, o] of BUILTIN) add("anthropic", m, i, o);
    for (const raw of a.models.split(",").map((x) => x.trim()).filter(Boolean)) {
      const [provider, model, pin, pout] = raw.split(":");
      if ((provider !== "anthropic" && provider !== "openai") || !model) continue;
      add(provider, model, Number(pin) || 0, Number(pout) || 0);
    }
    return [...out.values()];
  }

  private pick(id: string | undefined, fallback: string): AgentModel | undefined {
    const cat = this.catalog();
    return cat.find((m) => m.id === id) ?? cat.find((m) => m.id === fallback);
  }

  status() {
    const a = env().agent;
    const models = this.catalog();
    const defReviewer = a.reviewer || models.find((m) => m.provider === "openai")?.id || models.find((m) => m.id !== a.writer)?.id || "";
    const w = this.pick(a.writer, a.writer);
    const r = this.pick(defReviewer, defReviewer);
    return {
      mock: !(w?.ready && r?.ready),
      models,
      writer: w?.id ?? a.writer,
      reviewer: r?.id ?? "",
      maxUsd: a.maxUsd,
      maxRounds: a.maxRounds,
    };
  }

  get(id: string): AgentRun {
    const r = this.runs.get(id);
    if (!r) throw new NotFoundException("Không thấy lần chạy này (có thể server đã khởi động lại).");
    return r;
  }

  start(input: AgentInput): AgentRun {
    const idea = (input.idea ?? "").trim();
    if (!idea) throw new BadRequestException("Chưa có ý tưởng.");
    if (idea.length > IDEA_MAX) throw new BadRequestException(`Ý tưởng dài quá ${IDEA_MAX} ký tự.`);
    const ratio = input.ratio === "16:9" ? "16:9" : "9:16";
    const st = this.status();
    const cat = this.catalog();
    const w = cat.find((m) => m.id === input.writer) ?? cat.find((m) => m.id === st.writer);
    const r = cat.find((m) => m.id === input.reviewer) ?? cat.find((m) => m.id === st.reviewer);
    if (input.writer && !cat.some((m) => m.id === input.writer)) throw new BadRequestException("Model viết không có trong danh sách.");
    if (input.reviewer && !cat.some((m) => m.id === input.reviewer)) throw new BadRequestException("Model review không có trong danh sách.");
    const priced = !!w && !!r && (w.priceIn > 0 || w.priceOut > 0 || r.priceIn > 0 || r.priceOut > 0);
    const run: AgentRun = { id: randomUUID(), userId: input.userId ?? null, status: "running", idea, ratio, mock: !(w?.ready && r?.ready), writer: w?.id ?? "", reviewer: r?.id ?? "", steps: [], costUsd: priced ? 0 : null, createdAt: Date.now() };
    this.runs.set(run.id, run);
    while (this.runs.size > KEEP_RUNS) this.runs.delete(this.runs.keys().next().value as string);
    void this.work(run, Math.max(1, Math.min(8, Math.round(Number(input.episodes) || 1)))).catch((err: Error) => {
      run.status = "failed";
      run.error = err.message;
      const open = run.steps.find((s) => s.status === "running");
      if (open) open.status = "failed";
      this.log.warn(`Lần chạy ${run.id} lỗi: ${err.message}`);
    });
    return run;
  }

  async skillText(id = ""): Promise<string> {
    if (!id) return "";
    if (!/^[a-z0-9-]{1,64}$/.test(id)) return "";
    try {
      const t = await readFile(resolve(process.cwd(), `skills/${id}/SKILL.md`), "utf8");
      return t.slice(0, SKILL_MAX);
    } catch {
      return "";
    }
  }

  /**
   * Một lời gọi Claude ngắn (đồng bộ), dùng cho việc nhỏ như viết prompt ảnh. Model rẻ nhất đã sẵn sàng (ưu tiên Haiku), ghi chi tiêu vào sổ.
   * Ném lỗi tiếng Việt nếu server chưa có ANTHROPIC_API_KEY.
   */
  async complete(o: { system: string; user: string; maxTokens?: number; ref: string; userId?: string | null }): Promise<{ text: string; usd: number | null; model: string }> {
    const ready = this.catalog().filter((m) => m.provider === "anthropic" && m.ready);
    const m = ready.find((x) => /haiku/i.test(x.model)) ?? [...ready].sort((a, b) => a.priceOut - b.priceOut)[0];
    if (!m) throw new BadRequestException("Server chưa có ANTHROPIC_API_KEY nên Agent chưa viết được.");
    const r = await this.claude(env().agent.anthropicKey, m.model, o.system, o.user);
    const usd = m.priceIn > 0 || m.priceOut > 0 ? (r.inTok * m.priceIn + r.outTok * m.priceOut) / 1_000_000 : null;
    if (usd) void this.usage.record({ kind: "agent", model: m.id, usd, inTok: r.inTok, outTok: r.outTok, ref: o.ref, userId: o.userId ?? null });
    return { text: r.text, usd, model: m.id };
  }

  private async work(run: AgentRun, episodes: number) {
    const a = env().agent;
    const skill = await this.skillText();
    const brief = `Ý tưởng: ${run.idea}\nTỉ lệ: ${run.ratio}\nSố tập cần viết: ${episodes}`;
    const writerSys = skill ? `${SYSTEM_WRITER}\n\n=== QUY TẮC SKILL ===\n${skill}` : SYSTEM_WRITER;

    let draft = await this.step(run, "writer", "Viết kịch bản", writerSys, brief);
    for (let round = 1; round <= a.maxRounds; round++) {
      this.guard(run);
      const review = await this.step(run, "reviewer", `Review (vòng ${round})`, SYSTEM_REVIEWER, `${brief}\n\n=== KỊCH BẢN ===\n${draft}`);
      if (/^\s*DAT\b/i.test(review)) break;
      this.guard(run);
      draft = await this.step(run, "reviser", `Sửa theo review (vòng ${round})`, writerSys, `${brief}\n\n=== BẢN HIỆN TẠI ===\n${draft}\n\n=== REVIEW ===\n${review}\n\nSửa lại toàn bộ kịch bản theo review, giữ nguyên phần đã đạt.`);
    }
    run.result = draft;
    run.status = "done";
  }

  /** Dừng khi tổng chi vượt mức tối đa (chỉ khi đã nhập giá) */
  private guard(run: AgentRun) {
    const max = env().agent.maxUsd;
    if (run.costUsd !== null && max > 0 && run.costUsd >= max) throw new Error(`Đã chi $${run.costUsd.toFixed(2)}, chạm mức tối đa $${max} mỗi lần. Dừng ở đây.`);
  }

  private async step(run: AgentRun, role: AgentStep["role"], label: string, system: string, user: string): Promise<string> {
    const a = env().agent;
    const m = this.catalog().find((x) => x.id === (role === "reviewer" ? run.reviewer : run.writer));
    const real = !run.mock && !!m;
    const step: AgentStep = {
      id: run.steps.length + 1, role, label,
      provider: real ? m!.provider : "mock",
      model: real ? m!.model : "mô phỏng",
      status: "running", text: "", inTok: 0, outTok: 0, costUsd: null, ms: 0,
    };
    run.steps.push(step);
    const t0 = Date.now();
    const r = !real ? await this.fake(role, run) : m!.provider === "anthropic" ? await this.claude(a.anthropicKey, m!.model, system, user) : await this.gpt(a.openaiKey, m!.model, system, user);
    step.text = r.text;
    step.inTok = r.inTok;
    step.outTok = r.outTok;
    step.ms = Date.now() - t0;
    if (real && (m!.priceIn > 0 || m!.priceOut > 0)) {
      step.costUsd = (r.inTok * m!.priceIn + r.outTok * m!.priceOut) / 1_000_000;
      run.costUsd = (run.costUsd ?? 0) + step.costUsd;
      void this.usage.record({ kind: "agent", model: m!.id, usd: step.costUsd, inTok: r.inTok, outTok: r.outTok, ref: run.id, userId: run.userId });
    }
    step.status = "done";
    return r.text;
  }

  private async fake(role: AgentStep["role"], run: AgentRun) {
    await new Promise((r) => setTimeout(r, 1400));
    if (role === "reviewer") {
      const first = run.steps.filter((s) => s.role === "reviewer").length === 1;
      return first
        ? { text: "1. Beat 3: thoại của Owen dài 14 từ, cắt còn tối đa 12 từ.\n2. Kết tập chưa có câu treo, thêm một hình ảnh mở cho tập sau.\n3. Chỗ nối T1C01 sang T1C02 chưa nói ai đang cầm đạo cụ.", inTok: 0, outTok: 0 }
        : { text: "DAT", inTok: 0, outTok: 0 };
    }
    const revised = role === "reviser";
    return {
      text: `[BẢN MÔ PHỎNG${revised ? " ĐÃ SỬA" : ""}, chưa gọi model thật]\n\nTẬP 1 · ${run.idea.split(/\r?\n/)[0].slice(0, 60)}\n\nBEAT 1. Mở cảnh: nhân vật chính xuất hiện trong khung cận, ánh sáng ấm.\nBEAT 2. Xung đột lộ ra qua một đạo cụ nhỏ trên tay nhân vật.\nBEAT 3. Hai nhân vật đối thoại ngắn.\n  Lina: "Sir, you dropped this outside."\n  Owen: "Honest hands are rare tonight."\nBEAT 4. Kết tập: khung đóng băng, một câu hỏi bỏ ngỏ.\n\nCẦN XÁC NHẬN:\n- Tên cửa hàng và địa điểm cụ thể?`,
      inTok: 0, outTok: 0,
    };
  }

  private async claude(key: string, model: string, system: string, user: string) {
    const res = await fetch("https://api.anthropic.com/v1/messages", {
      method: "POST",
      headers: { "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json" },
      body: JSON.stringify({ model, max_tokens: 8000, system, messages: [{ role: "user", content: user }] }),
      signal: AbortSignal.timeout(300_000),
    });
    const body = (await res.json().catch(() => null)) as { content?: { type: string; text?: string }[]; usage?: { input_tokens?: number; output_tokens?: number }; error?: { message?: string } } | null;
    if (!res.ok) throw new Error(`Anthropic trả lỗi ${res.status}: ${body?.error?.message ?? "không rõ"}`);
    const text = (body?.content ?? []).filter((c) => c.type === "text").map((c) => c.text ?? "").join("\n").trim();
    if (!text) throw new Error("Claude không trả nội dung.");
    return { text, inTok: body?.usage?.input_tokens ?? 0, outTok: body?.usage?.output_tokens ?? 0 };
  }

  private async gpt(key: string, model: string, system: string, user: string) {
    const res = await fetch("https://api.openai.com/v1/chat/completions", {
      method: "POST",
      headers: { authorization: `Bearer ${key}`, "content-type": "application/json" },
      body: JSON.stringify({ model, messages: [{ role: "system", content: system }, { role: "user", content: user }] }),
      signal: AbortSignal.timeout(300_000),
    });
    const body = (await res.json().catch(() => null)) as { choices?: { message?: { content?: string } }[]; usage?: { prompt_tokens?: number; completion_tokens?: number }; error?: { message?: string } } | null;
    if (!res.ok) throw new Error(`OpenAI trả lỗi ${res.status}: ${body?.error?.message ?? "không rõ"}`);
    const text = (body?.choices?.[0]?.message?.content ?? "").trim();
    if (!text) throw new Error("GPT không trả nội dung.");
    return { text, inTok: body?.usage?.prompt_tokens ?? 0, outTok: body?.usage?.completion_tokens ?? 0 };
  }
}
