import { Column, CreateDateColumn, Entity, Index, JoinColumn, ManyToOne, PrimaryGeneratedColumn, Unique, UpdateDateColumn } from "typeorm";
import type { ClipStatus, ShotDef } from "../domain/types";
import { TS } from "./common";

@Entity("projects")
export class Project {
  @PrimaryGeneratedColumn("uuid")
  id: string;

  @Column({ type: "varchar", length: 200 })
  name: string;

  @Column({ type: "varchar", length: 8, default: "9:16" })
  ratio: "9:16" | "16:9";

  @Column({ type: "text", nullable: true })
  note: string | null;

  @Column({ type: "varchar", length: 64, nullable: true })
  createdBy: string | null;

  @CreateDateColumn({ type: TS })
  createdAt: Date;
}

@Entity("episodes")
@Unique(["projectId", "code"])
export class Episode {
  @PrimaryGeneratedColumn("uuid")
  id: string;

  @Index()
  @Column({ type: "varchar", length: 36 })
  projectId: string;

  @ManyToOne(() => Project, { onDelete: "CASCADE" })
  @JoinColumn({ name: "projectId" })
  project?: Project;

  /** Ví dụ T1, T2 */
  @Column({ type: "varchar", length: 16 })
  code: string;

  @Column({ type: "varchar", length: 200, nullable: true })
  title: string | null;

  @CreateDateColumn({ type: TS })
  createdAt: Date;
}

@Entity("clips")
@Unique(["episodeId", "code"])
export class Clip {
  @PrimaryGeneratedColumn("uuid")
  id: string;

  @Index()
  @Column({ type: "varchar", length: 36 })
  episodeId: string;

  @ManyToOne(() => Episode, { onDelete: "CASCADE" })
  @JoinColumn({ name: "episodeId" })
  episode?: Episode;

  /** Ví dụ T1C03. Một clip là một lần gọi API (4 đến 15 giây, tối đa 5 shot). */
  @Column({ type: "varchar", length: 32 })
  code: string;

  @Column({ type: "varchar", length: 64, nullable: true })
  scene: string | null;

  @Column({ type: "int" })
  durationSec: number;

  @Column({ type: "simple-json" })
  shots: ShotDef[];

  /** Tên ảnh tham chiếu theo thứ tự đính kèm (khớp Asset.name hoặc KhungCuoi...) */
  @Column({ type: "simple-json" })
  refs: string[];

  @Column({ type: "simple-json" })
  audio: string[];

  @Column({ type: "varchar", length: 16, default: "Nháp" })
  status: ClipStatus;

  /** Mã clip phải xác nhận khung cuối thật trước khi chạy clip này */
  @Column({ type: "varchar", length: 32, nullable: true })
  dependsOnCode: string | null;

  @Column({ type: "varchar", length: 36, nullable: true })
  activeVersionId: string | null;

  @CreateDateColumn({ type: TS })
  createdAt: Date;

  @UpdateDateColumn({ type: TS })
  updatedAt: Date;
}

@Entity("assets")
@Unique(["projectId", "name"])
export class Asset {
  @PrimaryGeneratedColumn("uuid")
  id: string;

  @Index()
  @Column({ type: "varchar", length: 36 })
  projectId: string;

  @ManyToOne(() => Project, { onDelete: "CASCADE" })
  @JoinColumn({ name: "projectId" })
  project?: Project;

  /** Nhân vật, Trang phục, Đạo cụ, Giấy tờ, Địa điểm */
  @Column({ type: "varchar", length: 32 })
  type: string;

  /** Tên dùng trong prompt, ví dụ Dante, PhongNguMaster */
  @Column({ type: "varchar", length: 128 })
  name: string;

  @Column({ type: "varchar", length: 16, default: "Chưa tạo" })
  status: "Chưa tạo" | "Đã duyệt" | "Cần tạo lại";

  @Column({ type: "int", default: 0 })
  versions: number;

  /** Nguồn ảnh với ModelArk: model tạo, asset:// đã cấp phép, hoặc tải lên (ảnh mặt người thật sẽ bị chặn) */
  @Column({ type: "varchar", length: 16, nullable: true })
  source: "model" | "asset" | "upload" | null;

  /** Khóa tệp ảnh trên R2 */
  @Column({ type: "varchar", length: 512, nullable: true })
  r2Key: string | null;

  /** ID dạng asset://... nếu đã đăng ký thư viện chân dung của BytePlus */
  @Column({ type: "varchar", length: 256, nullable: true })
  arkAssetId: string | null;

  @Column({ type: "text", nullable: true })
  note: string | null;

  @CreateDateColumn({ type: TS })
  createdAt: Date;
}
