import { MigrationInterface, QueryRunner } from "typeorm";

export class AgentChats1796900000000 implements MigrationInterface {
  name = "AgentChats1796900000000";

  public async up(q: QueryRunner): Promise<void> {
    await q.query(
      `CREATE TABLE IF NOT EXISTS "agent_chats" (
        "id" uuid NOT NULL DEFAULT uuid_generate_v4(),
        "userId" character varying(64),
        "title" character varying(120) NOT NULL,
        "ratio" character varying(8) NOT NULL DEFAULT '9:16',
        "model" character varying(96) NOT NULL DEFAULT '',
        "messages" text NOT NULL,
        "stages" text NOT NULL,
        "budget" double precision NOT NULL DEFAULT 5,
        "spent" double precision NOT NULL DEFAULT 0,
        "paused" boolean NOT NULL DEFAULT false,
        "createdAt" TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
        "updatedAt" TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
        CONSTRAINT "PK_agent_chats_id" PRIMARY KEY ("id")
      )`,
    );
    await q.query(`CREATE INDEX IF NOT EXISTS "IDX_agent_chats_userId" ON "agent_chats" ("userId")`);
    await q.query(`CREATE INDEX IF NOT EXISTS "IDX_agent_chats_updatedAt" ON "agent_chats" ("updatedAt")`);
  }

  public async down(q: QueryRunner): Promise<void> {
    await q.query(`DROP TABLE IF EXISTS "agent_chats"`);
  }
}
