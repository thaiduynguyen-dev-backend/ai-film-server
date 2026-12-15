import type { MigrationInterface, QueryRunner } from "typeorm";

/** Nới modelKey lên 64 ký tự để các khóa model dài về sau không làm lỗi lưu lần gửi video nữa. */
export class ArkTasksModelKey641797200100000 implements MigrationInterface {
  name = "ArkTasksModelKey641797200100000";

  async up(q: QueryRunner): Promise<void> {
    await q.query(`ALTER TABLE "ark_tasks" ALTER COLUMN "modelKey" TYPE character varying(64)`);
  }

  async down(q: QueryRunner): Promise<void> {
    await q.query(`ALTER TABLE "ark_tasks" ALTER COLUMN "modelKey" TYPE character varying(16)`);
  }
}
