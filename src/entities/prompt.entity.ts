import { Column, CreateDateColumn, Entity, Index, JoinColumn, ManyToOne, PrimaryGeneratedColumn, Unique } from "typeorm";
import type { CheckItem, PromptBlocks } from "../domain/types";
import { TS, UUID } from "./common";
import { Clip } from "./project.entity";

/**
 * Mỗi lần gửi API gắn với đúng một phiên bản prompt. Lưu phiên bản mới không ghi đè bản cũ.
 */
@Entity("prompt_versions")
@Unique(["clipId", "v"])
export class PromptVersion {
  @PrimaryGeneratedColumn("uuid")
  id: string;

  @Index()
  @Column({ type: UUID })
  clipId: string;

  @ManyToOne(() => Clip, { onDelete: "CASCADE" })
  @JoinColumn({ name: "clipId" })
  clip?: Clip;

  @Column({ type: "int" })
  v: number;

  /** Các khối prompt, tiếng Anh, theo mẫu vàng skill ver 35 (Generation Goal, Reference Asset Roles, ...) */
  @Column({ type: "simple-json" })
  blocks: PromptBlocks;

  @Column({ type: "text", default: "" })
  note: string;

  /** Triệu chứng đang sửa (xem SYMPTOMS ở client) */
  @Column({ type: "varchar", length: 128, nullable: true })
  symptom: string | null;

  /** Khối đã đổi so với phiên bản liền trước */
  @Column({ type: "simple-json" })
  changed: string[];

  /** Kết quả bộ kiểm lúc lưu */
  @Column({ type: "simple-json" })
  checks: CheckItem[];

  @Column({ type: "boolean", default: false })
  active: boolean;

  @Column({ type: "varchar", length: 16, default: "Chưa gửi" })
  outcome: "Chưa gửi" | "Chờ chạy" | "Đang chạy" | "Thành công" | "Bị chặn" | "Lỗi hình ảnh";

  @Column({ type: "varchar", length: 36, nullable: true })
  taskId: string | null;

  @Column({ type: "varchar", length: 64, nullable: true })
  createdBy: string | null;

  @CreateDateColumn({ type: TS })
  createdAt: Date;
}
