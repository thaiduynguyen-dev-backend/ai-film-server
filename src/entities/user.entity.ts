import { Column, CreateDateColumn, Entity, Index, PrimaryGeneratedColumn } from "typeorm";
import type { Role } from "../domain/types";
import { TS } from "./common";

@Entity("users")
export class User {
  @PrimaryGeneratedColumn("uuid")
  id: string;

  /** Email Google, luôn chữ thường. Chỉ email có trong bảng này mới đăng nhập được. */
  @Index({ unique: true })
  @Column({ type: "varchar", length: 255 })
  email: string;

  @Column({ type: "varchar", length: 255, nullable: true })
  name: string | null;

  @Column({ type: "varchar", length: 1024, nullable: true })
  photoUrl: string | null;

  @Column({ type: "varchar", length: 16, default: "editor" })
  role: Role;

  @Column({ type: "boolean", default: true })
  active: boolean;

  @Column({ type: "varchar", length: 128, nullable: true })
  firebaseUid: string | null;

  @Column({ type: TS, nullable: true })
  lastLoginAt: Date | null;

  @CreateDateColumn({ type: TS })
  createdAt: Date;
}
