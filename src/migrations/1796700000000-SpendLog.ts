import { MigrationInterface, QueryRunner } from "typeorm";

export class SpendLog1796700000000 implements MigrationInterface {
  name = "SpendLog1796700000000";

  public async up(q: QueryRunner): Promise<void> {
    await q.query(
      `CREATE TABLE IF NOT EXISTS "spend_log" (
        "id" uuid NOT NULL DEFAULT uuid_generate_v4(),
        "kind" character varying(12) NOT NULL,
        "model" character varying(96) NOT NULL,
        "usd" double precision NOT NULL DEFAULT 0,
        "inTok" integer NOT NULL DEFAULT 0,
        "outTok" integer NOT NULL DEFAULT 0,
        "ref" character varying(160) NOT NULL DEFAULT '',
        "createdBy" character varying(64),
        "createdAt" TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
        CONSTRAINT "PK_spend_log_id" PRIMARY KEY ("id")
      )`,
    );
    await q.query(`CREATE INDEX IF NOT EXISTS "IDX_spend_log_createdAt" ON "spend_log" ("createdAt")`);
  }

  public async down(q: QueryRunner): Promise<void> {
    await q.query(`DROP TABLE IF EXISTS "spend_log"`);
  }
}
