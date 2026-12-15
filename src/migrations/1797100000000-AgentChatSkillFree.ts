import type { MigrationInterface, QueryRunner } from "typeorm";

/** Bỏ skill kịch bản ver 9: mặc định chat là tự do (không skill), chat cũ đang dùng ver 9 chuyển sang tự do. */
export class AgentChatSkillFree1797100000000 implements MigrationInterface {
  name = "AgentChatSkillFree1797100000000";

  async up(q: QueryRunner): Promise<void> {
    await q.query(`ALTER TABLE "agent_chats" ALTER COLUMN "skill" SET DEFAULT ''`);
    await q.query(`UPDATE "agent_chats" SET "skill" = '' WHERE "skill" = 'kich-ban-seedance-ver-9'`);
  }

  async down(q: QueryRunner): Promise<void> {
    await q.query(`ALTER TABLE "agent_chats" ALTER COLUMN "skill" SET DEFAULT 'kich-ban-seedance-ver-9'`);
  }
}
