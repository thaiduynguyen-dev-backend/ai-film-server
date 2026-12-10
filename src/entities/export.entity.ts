import { Column, CreateDateColumn, Entity, Index, PrimaryGeneratedColumn } from "typeorm";
import { TS } from "./common";

/** Một lần ghép và xuất phim của một tập. Giữ lại để xem và tải lại các bản đã xuất. */
@Entity("exports")
export class ExportRecord {
  @PrimaryGeneratedColumn("uuid")
  id: string;

  @Index()
  @Column({ type: "varchar", length: 80 })
  projectId: string;

  @Column({ type: "varchar", length: 32 })
  episode: string;

  @Column({ type: "varchar", length: 120 })
  fileName: string;

  /** Khóa tệp trên R2. Đường dẫn tải được tạo lại mỗi lần liệt kê (liên kết ký có hạn). */
  @Column({ type: "varchar", length: 512 })
  key: string;

  @Column({ type: "float", default: 0 })
  bytes: number;

  @Column({ type: "int", default: 0 })
  clipCount: number;

  /** 1080p, 720p hoặc giữ gốc */
  @Column({ type: "varchar", length: 16, default: "1080p" })
  resolution: string;

  /** Các clip đã ghép theo thứ tự: mã clip, lần gửi (taskId), đoạn cắt */
  @Column({ type: "simple-json" })
  clips: { clip: string; taskId: string; trim: [number, number] | null }[];

  @Column({ type: "varchar", length: 64, nullable: true })
  createdBy: string | null;

  @Index()
  @CreateDateColumn({ type: TS })
  createdAt: Date;
}
