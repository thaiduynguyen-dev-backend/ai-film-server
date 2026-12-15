import { Column, CreateDateColumn, Entity, Index, JoinColumn, ManyToOne, PrimaryGeneratedColumn, UpdateDateColumn } from "typeorm";
import type { ModelKey, Resolution, TaskStatus } from "../domain/types";
import { TS, UUID } from "./common";
import { Clip } from "./project.entity";

/** Một lần gửi API BytePlus của một phiên bản clip. */
@Entity("ark_tasks")
export class ArkTask {
  @PrimaryGeneratedColumn("uuid")
  id: string;

  /** Mã dự án (slug) và mã clip (ví dụ T1C01). Clip hiện nằm ở trình duyệt nên không còn khóa ngoại tới bảng clips. */
  @Index()
  @Column({ type: "varchar", length: 80, default: "" })
  projectId: string;

  @Index()
  @Column({ type: "varchar", length: 64 })
  clipId: string;

  @Column({ type: "varchar", length: 36, nullable: true })
  versionId: string | null;

  @Column({ type: "int", default: 1 })
  versionNo: number;

  /** ID task do BytePlus trả về (cgt-...). Rỗng khi còn xếp hàng trong tool. */
  @Index()
  @Column({ type: "varchar", length: 128, nullable: true })
  arkTaskId: string | null;

  @Column({ type: "varchar", length: 64 })
  modelKey: ModelKey;

  /** ID model gửi lên API, ví dụ dreamina-seedance-2-5-260628 */
  @Column({ type: "varchar", length: 96 })
  model: string;

  @Column({ type: "varchar", length: 8 })
  resolution: Resolution;

  /** Chạy thử (draft): chỉ 480p, tính phí theo giá 480p */
  @Column({ type: "boolean", default: false })
  draft: boolean;

  @Column({ type: "boolean", default: true })
  generateAudio: boolean;

  @Column({ type: "int" })
  durationSec: number;

  @Index()
  @Column({ type: "varchar", length: 16, default: "local_queued" })
  status: TaskStatus;

  /** usage.completion_tokens do API trả về. Chưa xong thì là số ước tính. */
  @Column({ type: "int", default: 0 })
  tokens: number;

  @Column({ type: "float", default: 0 })
  costUsd: number;

  /** Khóa tệp video và khung cuối của cả clip trên R2 */
  @Column({ type: "varchar", length: 512, nullable: true })
  videoKey: string | null;

  @Column({ type: "varchar", length: 512, nullable: true })
  lastFrameKey: string | null;

  @Column({ type: "varchar", length: 128, nullable: true })
  errorCode: string | null;

  @Column({ type: "text", nullable: true })
  errorMessage: string | null;

  /** Body đã gửi (không chứa key). Dùng để tra lại. */
  @Column({ type: "simple-json" })
  request: Record<string, unknown>;

  @Column({ type: "simple-json", nullable: true })
  response: Record<string, unknown> | null;

  @Column({ type: TS, nullable: true })
  submittedAt: Date | null;

  @Column({ type: TS, nullable: true })
  finishedAt: Date | null;

  @Column({ type: "varchar", length: 64, nullable: true })
  createdBy: string | null;

  @CreateDateColumn({ type: TS })
  createdAt: Date;

  @UpdateDateColumn({ type: TS })
  updatedAt: Date;
}

export type FrameSource = "extracted" | "api-last" | "upload" | "ai-angle";

/** Khung hình cắt từ video (khung cuối từng shot, khung trước cuối, góc phụ...). */
@Entity("frames")
export class Frame {
  @PrimaryGeneratedColumn("uuid")
  id: string;

  @Index()
  @Column({ type: UUID })
  clipId: string;

  @ManyToOne(() => Clip, { onDelete: "CASCADE" })
  @JoinColumn({ name: "clipId" })
  clip?: Clip;

  @Column({ type: "varchar", length: 36, nullable: true })
  taskId: string | null;

  @Column({ type: "int" })
  shotN: number;

  @Column({ type: "varchar", length: 64 })
  label: string;

  /** Giây trong video của clip */
  @Column({ type: "float" })
  t: number;

  @Column({ type: "varchar", length: 16 })
  source: FrameSource;

  @Column({ type: "varchar", length: 512 })
  r2Key: string;

  @Column({ type: "boolean", default: false })
  approved: boolean;

  @Column({ type: "varchar", length: 64, nullable: true })
  approvedBy: string | null;

  @Column({ type: TS, nullable: true })
  approvedAt: Date | null;

  @CreateDateColumn({ type: TS })
  createdAt: Date;
}
