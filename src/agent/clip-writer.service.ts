import { BadRequestException, Injectable, Logger, NotFoundException } from "@nestjs/common";
import { randomUUID } from "node:crypto";
import { mkdtemp, readFile, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { env } from "../config/env";
import { PythonService } from "../python/python.service";
import { UsageService } from "../usage/usage.service";
import { AgentService } from "./agent.service";

export type ClipJob = {
  clip: string;
  seconds: number;
  shots: number;
  scene?: string;
  /** Ý người dùng đang gõ trong ô mô tả của clip (dùng khi clip không có beat của kịch bản) */
  note?: string;
  beats: { text: string; dialogs: { speaker: string; quote: string }[] }[];
};
export type ClipInput = {
  userId?: string | null;
  model?: string;
  rounds?: number;
  /** Người dùng đã tự chọn tham chiếu: dùng đúng và đủ các tài sản và giọng trong danh sách */
  picked?: boolean;
  ratio?: string;
  clips?: ClipJob[];
  assets?: { name: string; type: string; desc?: string }[];
  voices?: { name: string; who?: string }[];
};
export type ClipIssue = { code: string; msg: string };
export type ClipResult = {
  clip: string;
  state: "wait" | "writing" | "pass" | "fail";
  /** Số lần viết (1 là viết một lần đã đạt) */
  rounds: number;
  issues: ClipIssue[];
  prompt: string;
  blocks: Record<string, string>;
  refs: string[];
  audio: string[];
  usd: number;
};
export type ClipRun = {
  id: string;
  status: "running" | "done" | "failed";
  model: string;
  clips: ClipResult[];
  costUsd: number | null;
  error?: string;
  createdAt: number;
};

const BLOCKS = ["Generation Goal", "Reference Asset Roles", "Subjects and Relationships", "Event Script", "Sound", "Maintain Consistency"];
const KEEP = 30;

/**
 * Agent viết prompt video cho từng clip theo mẫu vàng ver 35, tự chạy bộ kiểm kiem_mau_vang.py của skill, thấy lỗi thì tự sửa
 * (tối đa vài vòng). Clip nào hết lỗi E thì "pass", còn lỗi thì "fail" để người dùng xem. Chỉ tốn tiền Claude, không gọi Seedance.
 */
@Injectable()
export class ClipWriterService {
  private readonly log = new Logger("ClipWriter");
  private readonly runs = new Map<string, ClipRun>();

  constructor(private readonly agent: AgentService, private readonly py: PythonService, private readonly usage: UsageService) {}

  get(id: string): ClipRun {
    const r = this.runs.get(id);
    if (!r) throw new NotFoundException("Không thấy lần chạy này (có thể server đã khởi động lại).");
    return r;
  }

  start(input: ClipInput): ClipRun {
    const clips = (input.clips ?? []).filter((c) => c && /^[A-Za-z][A-Za-z0-9_-]{0,15}$/.test(c.clip));
    if (!clips.length) throw new BadRequestException("Không có clip nào để viết prompt.");
    if (clips.length > 40) throw new BadRequestException("Tối đa 40 clip mỗi lần.");
    const cat = this.agent.catalog().filter((m) => m.provider === "anthropic" && m.ready);
    const m = cat.find((x) => x.id === input.model) ?? cat.find((x) => x.id === env().agent.writer) ?? cat.find((x) => /sonnet/i.test(x.model)) ?? cat[0];
    if (!m) throw new BadRequestException("Server chưa có ANTHROPIC_API_KEY nên Agent chưa viết prompt thật được.");
    const priced = m.priceIn > 0 || m.priceOut > 0;
    const run: ClipRun = {
      id: randomUUID(), status: "running", model: m.id, costUsd: priced ? 0 : null, createdAt: Date.now(),
      clips: clips.map((c) => ({ clip: c.clip, state: "wait", rounds: 0, issues: [], prompt: "", blocks: {}, refs: [], audio: [], usd: 0 })),
    };
    this.runs.set(run.id, run);
    while (this.runs.size > KEEP) this.runs.delete(this.runs.keys().next().value as string);
    const rounds = Math.max(1, Math.min(5, Math.round(Number(input.rounds) || 3)));
    void this.work(run, m, input, clips, rounds).catch((e: Error) => {
      run.status = "failed";
      run.error = e.message;
      this.log.warn(`Viết prompt clip lỗi: ${e.message}`);
    });
    return run;
  }

  private async system(): Promise<string> {
    const root = this.py.skillsDir;
    const rd = async (p: string) => (await readFile(join(root, p), "utf8").catch(() => "")).trim();
    const golden = await rd("assets/mau_vang_clip1.txt");
    const rules = await rd("references/v31-mau-vang.md");
    const doc = (await rd("scripts/kiem_mau_vang.py")).split('"""')[1] ?? "";
    return [
      "Bạn viết prompt video Seedance cho từng clip của phim ngắn dọc 9:16, theo MẪU VÀNG dưới đây. Prompt viết bằng tiếng Anh, đúng sáu khối 【...】 theo thứ tự.",
      "Chỉ trả về nội dung prompt, bắt đầu bằng 【Generation Goal】. Không giải thích, không dùng khối code.",
      "Dùng đúng tên tài sản (@Tên) được cung cấp, không tự đặt tên mới. Thoại đặt nguyên văn trong { } theo đúng thứ tự, không thêm bớt. Shot dùng tổng đúng bằng số giây của clip. Chi tiết nào kịch bản không nói thì không bịa.",
      "Lưu ý: mẫu vàng là mẫu cấu trúc và giọng văn, nhưng chính nó còn vi phạm vài mã mới của bộ kiểm (ví dụ push-in thiếu 'ending on <điểm kết>'). Khi mẫu và bộ kiểm mâu thuẫn thì theo bộ kiểm.",
      "=== MẪU VÀNG (clip hoàn chỉnh) ===", golden,
      "=== QUY TẮC MẪU VÀNG ===", rules.slice(0, 6000),
      "=== BỘ KIỂM SẼ CHẠY SAU KHI BẠN VIẾT (mọi lỗi ERROR phải hết) ===", doc.slice(0, 5000),
    ].join("\n\n");
  }

  private async work(run: ClipRun, m: { id: string; model: string; priceIn: number; priceOut: number }, input: ClipInput, clips: ClipJob[], rounds: number) {
    const sys = await this.system();
    const assets = input.assets ?? [];
    const names = new Set([...assets.map((a) => a.name), ...(input.voices ?? []).map((v) => v.name)]);
    const assetLines = assets.map((a) => `- ${a.name} (${a.type})${a.desc ? `: ${a.desc.slice(0, 200)}` : ""}`).join("\n");
    const voiceLines = (input.voices ?? []).map((v) => `- ${v.name}${v.who ? ` (giọng của ${v.who})` : ""}`).join("\n");
    const max = env().agent.maxUsd;
    for (let i = 0; i < clips.length; i++) {
      const job = clips[i];
      const res = run.clips[i];
      res.state = "writing";
      const dialogs = job.beats.flatMap((b) => b.dialogs.map((d) => d.quote.trim())).filter(Boolean);
      const brief = [
        `Clip ${job.clip}, ${job.seconds} giây, ${job.shots} shot${job.scene ? `, cảnh ${job.scene}` : ""}.`,
        job.beats.length ? "Diễn biến theo kịch bản (hành động và thoại):" : "Clip này không có beat của kịch bản.",
        ...(job.note?.trim() ? [`Ý của người dùng cho clip này (ưu tiên làm theo): ${job.note.trim().slice(0, 1500)}`] : []),
        ...job.beats.map((b, k) => `Beat ${k + 1}: ${b.text}${b.dialogs.length ? `\n${b.dialogs.map((d) => `  ${d.speaker}: "${d.quote}"`).join("\n")}` : ""}`),
        "",
        input.picked ? "Người dùng ĐÃ CHỌN các tài sản này cho clip: dùng đúng và đủ, không thêm cái khác:" : "Tài sản có thể dùng (chỉ chọn cái clip này cần):", assetLines || "(không có)",
        input.picked ? "Giọng đã chọn (đính kèm đủ):" : "Giọng có thể đính kèm:", voiceLines || "(không có)",
        dialogs.length ? `Câu thoại nguyên văn theo thứ tự: ${JSON.stringify(dialogs)}` : "Clip không có thoại.",
      ].join("\n");
      let user = brief;
      for (let round = 1; round <= rounds + 1; round++) {
        if (run.costUsd !== null && max > 0 && run.costUsd >= max) throw new Error(`Đã chi $${run.costUsd.toFixed(2)}, chạm mức tối đa $${max} mỗi lần. Dừng ở đây (${i} clip đã xong).`);
        const r = await this.claude(m.model, sys, user);
        const usd = (r.inTok * m.priceIn + r.outTok * m.priceOut) / 1_000_000;
        res.usd += usd;
        if (run.costUsd !== null) run.costUsd += usd;
        if (usd > 0) void this.usage.record({ kind: "agent", model: m.id, usd, inTok: r.inTok, outTok: r.outTok, ref: `clip:${run.id}:${job.clip}`, userId: input.userId ?? null });
        const prompt = r.text.replace(/^```[a-z]*\n?|```$/gim, "").trim();
        res.rounds = round;
        res.prompt = prompt;
        res.issues = await this.check(prompt, job.seconds, dialogs);
        if (!res.issues.length) break;
        if (round > rounds) break;
        user = `${brief}\n\n=== BẢN VỪA VIẾT ===\n${prompt}\n\n=== BỘ KIỂM BÁO LỖI ===\n${res.issues.map((x) => `[ERROR] ${x.code} ${x.msg}`).join("\n")}\n\nSửa đúng các lỗi trên, giữ phần đã đạt, trả về toàn bộ prompt mới.`;
      }
      res.state = res.issues.length ? "fail" : "pass";
      res.blocks = splitBlocks(res.prompt);
      const refBlock = res.blocks["Reference Asset Roles"] ?? "";
      const found = [...new Set([...refBlock.matchAll(/@([A-Za-z][A-Za-z0-9_]*)/g)].map((x) => x[1]))].filter((n) => names.has(n) || n.endsWith("Voice") || assets.some((a) => a.name === n));
      res.audio = found.filter((n) => (input.voices ?? []).some((v) => v.name === n));
      res.refs = found.filter((n) => !res.audio.includes(n));
    }
    run.status = "done";
  }

  /** Chạy kiem_mau_vang.py của skill trên một prompt, trả về các lỗi ERROR (rỗng là đạt). */
  private async check(prompt: string, seconds: number, dialogs: string[]): Promise<ClipIssue[]> {
    const dir = await mkdtemp(join(tmpdir(), "afs-clip-"));
    try {
      const pf = join(dir, "p.txt");
      await writeFile(pf, prompt, "utf8");
      const args = [pf, "--total", String(seconds), "--max-chars", "4000", "--no-storyboard"];
      if (dialogs.length) {
        const lf = join(dir, "lines.json");
        await writeFile(lf, JSON.stringify(dialogs), "utf8");
        args.push("--lines", lf);
      }
      const r = await this.py.run(join(this.py.skillsDir, "scripts", "kiem_mau_vang.py"), args, { timeoutMs: 20_000 });
      const out: ClipIssue[] = [];
      for (const ln of r.stdout.split(/\r?\n/)) {
        const mm = /^\s*\[ERROR\]\s+(\S+)\s+(.*)$/.exec(ln);
        if (mm) out.push({ code: mm[1], msg: mm[2] });
      }
      if (r.code !== 0 && !out.length && !r.stdout.includes("ĐẠT")) out.push({ code: "E00", msg: `Không chạy được bộ kiểm: ${(r.stderr || r.stdout).slice(0, 160)}` });
      return out;
    } finally {
      await rm(dir, { recursive: true, force: true }).catch(() => undefined);
    }
  }

  private async claude(model: string, system: string, user: string) {
    const res = await fetch("https://api.anthropic.com/v1/messages", {
      method: "POST",
      headers: { "x-api-key": env().agent.anthropicKey, "anthropic-version": "2023-06-01", "content-type": "application/json" },
      body: JSON.stringify({ model, max_tokens: 4000, system: [{ type: "text", text: system, cache_control: { type: "ephemeral" } }], messages: [{ role: "user", content: user }] }),
      signal: AbortSignal.timeout(180_000),
    });
    const body = (await res.json().catch(() => null)) as { content?: { type: string; text?: string }[]; usage?: { input_tokens?: number; output_tokens?: number }; error?: { message?: string } } | null;
    if (!res.ok) throw new Error(`Anthropic trả lỗi ${res.status}: ${body?.error?.message ?? "không rõ"}`);
    const text = (body?.content ?? []).filter((c) => c.type === "text").map((c) => c.text ?? "").join("\n").trim();
    if (!text) throw new Error("Claude không trả nội dung.");
    return { text, inTok: body?.usage?.input_tokens ?? 0, outTok: body?.usage?.output_tokens ?? 0 };
  }
}

function splitBlocks(text: string): Record<string, string> {
  const out: Record<string, string> = {};
  let cur: string | null = null;
  for (const ln of text.replace(/\r\n/g, "\n").split("\n")) {
    const m = /^\s*【(.+?)】\s*$/.exec(ln);
    if (m && BLOCKS.includes(m[1].trim())) { cur = m[1].trim(); out[cur] = ""; }
    else if (cur) out[cur] += (out[cur] ? "\n" : "") + ln;
  }
  for (const k of Object.keys(out)) out[k] = out[k].trim();
  return out;
}
