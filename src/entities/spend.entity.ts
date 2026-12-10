import { Column, CreateDateColumn, Entity, Index, PrimaryGeneratedColumn } from "typeorm";
import { TS } from "./common";

export type SpendKind = "image" | "agent";

/**
 * Sổ chi tiêu cho những khoản không có bảng riêng: ảnh Seedream và lời gọi agent (Claude, OpenAI).
 * Tiền video Seedance đã nằm sẵn ở ark_tasks nên không ghi lại ở đây.
 */
@Entity("spend_log")
export class SpendLog {
  @PrimaryGeneratedColumn("uuid")
  id: string;

  @Column({ type: "varchar", length: 12 })
  kind: SpendKind;

  @Column({ type: "varchar", length: 96 })
  model: string;

  @Column({ type: "float", default: 0 })
  usd: number;

  @Column({ type: "int", default: 0 })
  inTok: number;

  @Column({ type: "int", default: 0 })
  outTok: number;

  /** Tham chiếu để tra lại: dự án/tài sản của ảnh, hoặc mã lần chạy agent */
  @Column({ type: "varchar", length: 160, default: "" })
  ref: string;

  @Column({ type: "varchar", length: 64, nullable: true })
  createdBy: string | null;

  @Index()
  @CreateDateColumn({ type: TS })
  createdAt: Date;
}
