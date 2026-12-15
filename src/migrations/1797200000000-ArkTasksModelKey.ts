import type { MigrationInterface, QueryRunner } from "typeorm";

/** modelKey từng là varchar(8) nên khóa "2.5-flash" (9 ký tự) làm lỗi khi lưu lần gửi video. Nới lên 16. */
export class ArkTasksModelKey1797200000000 implements MigrationInterface {
  name = "ArkTasksModelKey1797200000000";

  async up(q: QueryRunner): Promise<void> {
    await q.query(`ALTER TABLE "ark_tasks" ALTER COLUMN "modelKey" TYPE character varying(16)`);
  }

  async down(q: QueryRunner): Promise<void> {
    await q.query(`ALTER TABLE "ark_tasks" ALTER COLUMN "modelKey" TYPE character varying(8)`);
  }
}
