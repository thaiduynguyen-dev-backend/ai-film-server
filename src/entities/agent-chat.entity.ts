import { Column, CreateDateColumn, Entity, Index, PrimaryGeneratedColumn, UpdateDateColumn } from "typeorm";
import { TS } from "./common";

export type ChatMsg = {
  id: string;
  role: "user" | "agent";
  text: string;
  at: number;
  chips?: string[];
  premises?: { title: string; hook: string }[];
  /** File Agent đã viết trong tin này (kịch bản .md), lưu cùng cuộc chat để xem và tải về */
  files?: { name: string; content: string }[];
  /** Chỉ tin của Agent: token và tiền của lượt gọi tạo ra tin này */
  inTok?: number;
  outTok?: number;
  usd?: number | null;
  model?: string;
};

export type StageState = { status: "todo" | "running" | "waiting" | "done"; auto: boolean };

/** Một cuộc chat với Agent viết kịch bản. Lưu cả hội thoại, trạng thái các khâu và chi tiêu. */
@Entity("agent_chats")
export class AgentChat {
  @PrimaryGeneratedColumn("uuid")
  id: string;

  @Index()
  @Column({ type: "varchar", length: 64, nullable: true })
  userId: string | null;

  @Column({ type: "varchar", length: 120 })
  title: string;

  @Column({ type: "varchar", length: 8, default: "9:16" })
  ratio: string;

  /** Model trả lời, dạng `nhà_cung_cấp:mã_model` */
  @Column({ type: "varchar", length: 96, default: "" })
  model: string;

  /** Skill nạp cho Agent (mã thư mục trong server/skills); rỗng là không dùng skill */
  @Column({ type: "varchar", length: 64, default: "kich-ban-seedance-ver-9" })
  skill: string;

  @Column({ type: "simple-json" })
  messages: ChatMsg[];

  @Column({ type: "simple-json" })
  stages: Record<string, StageState>;

  /** Trần chi tiêu của cuộc chat (USD) và số đã chi */
  @Column({ type: "float", default: 5 })
  budget: number;

  @Column({ type: "float", default: 0 })
  spent: number;

  @Column({ type: "boolean", default: false })
  paused: boolean;

  @CreateDateColumn({ type: TS })
  createdAt: Date;

  @Index()
  @UpdateDateColumn({ type: TS })
  updatedAt: Date;
}
