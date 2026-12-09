import { BadRequestException, Injectable, Logger, NotFoundException } from "@nestjs/common";
import { randomUUID } from "node:crypto";
import { readFile } from "node:fs/promises";
import { resolve } from "node:path";
import { env } from "../config/env";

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
  status: "running" | "done" | "failed";
  idea: string;
  ratio: string;
  mock: boolean;
  steps: AgentStep[];
  result?: string;
  error?: string;
  costUsd: number | null;
  createdAt: number;
};

export type AgentInput = { idea?: string; ratio?: string; episodes?: number };

const IDEA_MAX = 4000;
const SKILL_MAX = 24_000;
const KEEP_RUNS = 50;

const SYSTEM_WRITER = [
  "Bạn là biên kịch phim ngắn dọc 9:16 (microdrama) để dựng bằng AI Seedance.",
  "Viết bằng tiếng Việt cho phần mô tả, thoại bằng tiếng Anh Mỹ, mỗi câu thoại tối đa 12 từ.",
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

  status() {
    const a = env().agent;
    const writerReal = !!a.anthropicKey;
    const reviewerReal = !!a.openaiKey && !!a.reviewerModel;
    return {
      mock: !(writerReal && reviewerReal),
      writer: { provider: "anthropic", model: a.writerModel, ready: writerReal },
      reviewer: { provider: "openai", model: a.reviewerModel || "(chưa đặt AGENT_REVIEWER_MODEL)", ready: reviewerReal },
      priced: a.writerPriceIn > 0 || a.reviewerPriceIn > 0,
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
    const run: AgentRun = { id: randomUUID(), status: "running", idea, ratio, mock: st.mock, steps: [], costUsd: st.priced ? 0 : null, createdAt: Date.now() };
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

  private async skillText(): Promise<string> {
    try {
      const t = await readFile(resolve(process.cwd(), "skills/kich-ban-seedance-ver-9/SKILL.md"), "utf8");
      return t.slice(0, SKILL_MAX);
    } catch {
      return "";
    }
  }

  private async work(run: AgentRun, episodes: number) {
    const a = env().agent;
    const skill = await this.skillText();
    const brief = `Ý tưởng: ${run.idea}\nTỉ lệ: ${run.ratio}\nSố tập cần viết: ${episodes}`;
    const writerSys = skill ? `${SYSTEM_WRITER}\n\n=== QUY TẮC SKILL KỊCH BẢN ===\n${skill}` : SYSTEM_WRITER;

    let draft = await this.step(run, "writer", "Claude viết kịch bản", writerSys, brief);
    for (let round = 1; round <= a.maxRounds; round++) {
      this.guard(run);
      const review = await this.step(run, "reviewer", `GPT review (vòng ${round})`, SYSTEM_REVIEWER, `${brief}\n\n=== KỊCH BẢN ===\n${draft}`);
      if (/^\s*DAT\b/i.test(review)) break;
      this.guard(run);
      draft = await this.step(run, "reviser", `Claude sửa theo review (vòng ${round})`, writerSys, `${brief}\n\n=== BẢN HIỆN TẠI ===\n${draft}\n\n=== REVIEW ===\n${review}\n\nSửa lại toàn bộ kịch bản theo review, giữ nguyên phần đã đạt.`);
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
    const writing = role !== "reviewer";
    const real = run.mock ? false : true;
    const step: AgentStep = {
      id: run.steps.length + 1, role, label,
      provider: !real ? "mock" : writing ? "anthropic" : "openai",
      model: !real ? "mô phỏng" : writing ? a.writerModel : a.reviewerModel,
      status: "running", text: "", inTok: 0, outTok: 0, costUsd: null, ms: 0,
    };
    run.steps.push(step);
    const t0 = Date.now();
    const r = !real ? await this.fake(role, run) : writing ? await this.claude(a.anthropicKey, a.writerModel, system, user) : await this.gpt(a.openaiKey, a.reviewerModel, system, user);
    step.text = r.text;
    step.inTok = r.inTok;
    step.outTok = r.outTok;
    step.ms = Date.now() - t0;
    const pin = writing ? a.writerPriceIn : a.reviewerPriceIn;
    const pout = writing ? a.writerPriceOut : a.reviewerPriceOut;
    if (real && (pin > 0 || pout > 0)) {
      step.costUsd = (r.inTok * pin + r.outTok * pout) / 1_000_000;
      run.costUsd = (run.costUsd ?? 0) + step.costUsd;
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
