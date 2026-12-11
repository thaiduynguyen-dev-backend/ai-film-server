import { MigrationInterface, QueryRunner } from "typeorm";

export class AgentChatSkill1796900100000 implements MigrationInterface {
  name = "AgentChatSkill1796900100000";

  public async up(q: QueryRunner): Promise<void> {
    await q.query(`ALTER TABLE "agent_chats" ADD COLUMN IF NOT EXISTS "skill" character varying(64) NOT NULL DEFAULT 'kich-ban-seedance-ver-9'`);
  }

  public async down(q: QueryRunner): Promise<void> {
    await q.query(`ALTER TABLE "agent_chats" DROP COLUMN IF EXISTS "skill"`);
  }
}
