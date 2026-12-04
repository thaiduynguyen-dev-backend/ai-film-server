import { Column, CreateDateColumn, Entity, Index, PrimaryGeneratedColumn, UpdateDateColumn } from "typeorm";
import { TS } from "./common";

/**
 * Dữ liệu làm việc của dự án (kịch bản đã nhập, Canvas, kết quả chạy clip, khung hình, phiên bản prompt…).
 * Mỗi dòng là một "tài liệu" JSON theo tên (scope), ví dụ "afs-runs:test3:T1". Client đồng bộ qua /api/docs.
 */
@Entity("docs")
export class Doc {
  @PrimaryGeneratedColumn("uuid")
  id: string;

  @Index({ unique: true })
  @Column({ type: "varchar", length: 200 })
  scope: string;

  /** Chuỗi JSON */
  @Column({ type: "text" })
  data: string;

  /** Tăng 1 mỗi lần ghi, để client biết bản nào mới hơn */
  @Column({ type: "integer", default: 1 })
  rev: number;

  @Column({ type: "varchar", length: 64, nullable: true })
  updatedBy: string | null;

  @CreateDateColumn({ type: TS })
  createdAt: Date;

  @UpdateDateColumn({ type: TS })
  updatedAt: Date;
}
