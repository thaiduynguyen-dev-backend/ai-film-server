import { Column, CreateDateColumn, Entity, Index, PrimaryGeneratedColumn, UpdateDateColumn } from "typeorm";
import { TS } from "./common";

/** Asset đã đăng ký lên thư viện asset của BytePlus (asset-id dùng làm `asset://ID` khi gửi Seedance). Mỗi tệp R2 một dòng. */
@Entity("ark_assets")
export class ArkAsset {
  @PrimaryGeneratedColumn("uuid")
  id: string;

  @Index()
  @Column({ type: "varchar", length: 80 })
  projectId: string;

  @Column({ type: "varchar", length: 64 })
  name: string;

  /** Khóa tệp trên R2 (assets/{dự án}/{tên}/{mã}.{đuôi}) */
  @Index({ unique: true })
  @Column({ type: "varchar", length: 512 })
  r2Key: string;

  /** Image | Audio | Video */
  @Column({ type: "varchar", length: 12, default: "Image" })
  assetType: string;

  @Column({ type: "varchar", length: 96, default: "" })
  groupId: string;

  /** ID do BytePlus trả về, rỗng khi đăng ký lỗi ngay từ đầu */
  @Index()
  @Column({ type: "varchar", length: 96, default: "" })
  assetId: string;

  /** Processing | Active | Failed (theo BytePlus) hoặc Error khi chưa gửi được */
  @Column({ type: "varchar", length: 16, default: "Processing" })
  status: string;

  @Column({ type: "text", default: "" })
  error: string;

  @Column({ type: "varchar", length: 64, nullable: true })
  createdBy: string | null;

  @CreateDateColumn({ type: TS })
  createdAt: Date;

  @UpdateDateColumn({ type: TS })
  updatedAt: Date;
}
