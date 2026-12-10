import { Injectable, Logger } from "@nestjs/common";
import { InjectRepository } from "@nestjs/typeorm";
import { MoreThanOrEqual, Repository } from "typeorm";
import { ArkTask, SpendLog, User } from "../entities";
import type { SpendKind } from "../entities/spend.entity";

/** Ngày tính theo giờ Việt Nam (UTC+7) để "hôm nay" khớp với người dùng. */
const TZ_MS = 7 * 3600_000;
const dayOf = (d: Date) => new Date(d.getTime() + TZ_MS).toISOString().slice(0, 10);
const r6 = (n: number) => Math.round(n * 1e6) / 1e6;

type Bucket = { video: number; image: number; agent: number };
const empty = (): Bucket => ({ video: 0, image: 0, agent: 0 });
const sum = (b: Bucket) => b.video + b.image + b.agent;

export type SpendInput = { kind: SpendKind; model: string; usd: number; inTok?: number; outTok?: number; ref?: string; userId?: string | null };

@Injectable()
export class UsageService {
  private readonly log = new Logger("Usage");

  constructor(
    @InjectRepository(SpendLog) private readonly spend: Repository<SpendLog>,
    @InjectRepository(ArkTask) private readonly tasks: Repository<ArkTask>,
    @InjectRepository(User) private readonly users: Repository<User>,
  ) {}

  /** Ghi một khoản chi. Lỗi ghi sổ không được làm hỏng việc chính (ảnh, agent) nên chỉ cảnh báo. */
  async record(i: SpendInput) {
    if (!(i.usd > 0)) return;
    try {
      await this.spend.save(this.spend.create({ kind: i.kind, model: i.model, usd: i.usd, inTok: i.inTok ?? 0, outTok: i.outTok ?? 0, ref: (i.ref ?? "").slice(0, 160), createdBy: i.userId ?? null }));
    } catch (e) {
      this.log.warn(`Không ghi được sổ chi tiêu: ${(e as Error).message}`);
    }
  }

  /**
   * Tổng hợp chi tiêu. Video lấy từ ark_tasks (chỉ tác vụ đã xong), ảnh và agent lấy từ spend_log.
   * Tổng toàn thời gian, hôm nay, tháng này; theo ngày trong `days` ngày gần nhất; theo model; theo người.
   */
  async summary(days: number) {
    const n = Math.max(1, Math.min(365, Math.round(days) || 30));
    const now = new Date();
    const today = dayOf(now);
    const month = today.slice(0, 7);

    const [vids, logs, users] = await Promise.all([
      this.tasks.find({ where: { status: "succeeded" }, select: ["id", "modelKey", "resolution", "costUsd", "createdBy", "createdAt", "finishedAt", "durationSec"] }),
      this.spend.find(),
      this.users.find({ select: ["id", "name", "email"] }),
    ]);

    type Row = { kind: SpendKind | "video"; model: string; usd: number; day: string; user: string | null; inTok: number; outTok: number };
    const rows: Row[] = [
      ...vids.filter((t) => t.costUsd > 0).map<Row>((t) => ({ kind: "video", model: `${t.modelKey} ${t.resolution}`, usd: t.costUsd, day: dayOf(t.finishedAt ?? t.createdAt), user: t.createdBy, inTok: 0, outTok: 0 })),
      ...logs.map<Row>((l) => ({ kind: l.kind, model: l.model, usd: l.usd, day: dayOf(l.createdAt), user: l.createdBy, inTok: l.inTok, outTok: l.outTok })),
    ];

    const all = empty(), tod = empty(), mon = empty();
    const byDay = new Map<string, Bucket & { count: number }>();
    const byModel = new Map<string, { kind: string; model: string; usd: number; count: number; inTok: number; outTok: number }>();
    const byUser = new Map<string, Bucket & { count: number }>();
    for (const r of rows) {
      all[r.kind] += r.usd;
      if (r.day === today) tod[r.kind] += r.usd;
      if (r.day.startsWith(month)) mon[r.kind] += r.usd;
      const d = byDay.get(r.day) ?? { ...empty(), count: 0 };
      d[r.kind] += r.usd; d.count++; byDay.set(r.day, d);
      const mk = `${r.kind}|${r.model}`;
      const m = byModel.get(mk) ?? { kind: r.kind, model: r.model, usd: 0, count: 0, inTok: 0, outTok: 0 };
      m.usd += r.usd; m.count++; m.inTok += r.inTok; m.outTok += r.outTok; byModel.set(mk, m);
      const uk = r.user ?? "";
      const u = byUser.get(uk) ?? { ...empty(), count: 0 };
      u[r.kind] += r.usd; u.count++; byUser.set(uk, u);
    }

    const series: { date: string; video: number; image: number; agent: number; total: number; count: number }[] = [];
    for (let i = n - 1; i >= 0; i--) {
      const date = dayOf(new Date(now.getTime() - i * 86400_000));
      const d = byDay.get(date);
      series.push({ date, video: r6(d?.video ?? 0), image: r6(d?.image ?? 0), agent: r6(d?.agent ?? 0), total: r6(d ? sum(d) : 0), count: d?.count ?? 0 });
    }
    const name = new Map(users.map((u) => [u.id, u.name || u.email]));
    const fmt = (b: Bucket) => ({ video: r6(b.video), image: r6(b.image), agent: r6(b.agent), byteplus: r6(b.video + b.image), total: r6(sum(b)) });
    return {
      today: fmt(tod), month: fmt(mon), all: fmt(all),
      series,
      models: [...byModel.values()].sort((a, b) => b.usd - a.usd).map((m) => ({ ...m, usd: r6(m.usd) })),
      users: [...byUser.entries()].map(([id, b]) => ({ id, name: id ? name.get(id) ?? "Không rõ" : "Không rõ", ...fmt(b), count: b.count })).sort((a, b) => b.total - a.total),
      since: now.toISOString(),
    };
  }
}
