import { MigrationInterface, QueryRunner } from "typeorm";

export class ExportRecords1796800000000 implements MigrationInterface {
  name = "ExportRecords1796800000000";

  public async up(q: QueryRunner): Promise<void> {
    await q.query(
      `CREATE TABLE IF NOT EXISTS "exports" (
        "id" uuid NOT NULL DEFAULT uuid_generate_v4(),
        "projectId" character varying(80) NOT NULL,
        "episode" character varying(32) NOT NULL,
        "fileName" character varying(120) NOT NULL,
        "key" character varying(512) NOT NULL,
        "bytes" double precision NOT NULL DEFAULT 0,
        "clipCount" integer NOT NULL DEFAULT 0,
        "resolution" character varying(16) NOT NULL DEFAULT '1080p',
        "clips" text NOT NULL,
        "createdBy" character varying(64),
        "createdAt" TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
        CONSTRAINT "PK_exports_id" PRIMARY KEY ("id")
      )`,
    );
    await q.query(`CREATE INDEX IF NOT EXISTS "IDX_exports_projectId" ON "exports" ("projectId")`);
    await q.query(`CREATE INDEX IF NOT EXISTS "IDX_exports_createdAt" ON "exports" ("createdAt")`);
  }

  public async down(q: QueryRunner): Promise<void> {
    await q.query(`DROP TABLE IF EXISTS "exports"`);
  }
}
