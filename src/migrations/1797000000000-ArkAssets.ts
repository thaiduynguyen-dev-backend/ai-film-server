import { MigrationInterface, QueryRunner } from "typeorm";

export class ArkAssets1797000000000 implements MigrationInterface {
  name = "ArkAssets1797000000000";

  public async up(q: QueryRunner): Promise<void> {
    await q.query(
      `CREATE TABLE IF NOT EXISTS "ark_assets" (
        "id" uuid NOT NULL DEFAULT uuid_generate_v4(),
        "projectId" character varying(80) NOT NULL,
        "name" character varying(64) NOT NULL,
        "r2Key" character varying(512) NOT NULL,
        "assetType" character varying(12) NOT NULL DEFAULT 'Image',
        "groupId" character varying(96) NOT NULL DEFAULT '',
        "assetId" character varying(96) NOT NULL DEFAULT '',
        "status" character varying(16) NOT NULL DEFAULT 'Processing',
        "error" text NOT NULL DEFAULT '',
        "createdBy" character varying(64),
        "createdAt" TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
        "updatedAt" TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(),
        CONSTRAINT "PK_ark_assets_id" PRIMARY KEY ("id")
      )`,
    );
    await q.query(`CREATE UNIQUE INDEX IF NOT EXISTS "IDX_ark_assets_r2Key" ON "ark_assets" ("r2Key")`);
    await q.query(`CREATE INDEX IF NOT EXISTS "IDX_ark_assets_projectId" ON "ark_assets" ("projectId")`);
    await q.query(`CREATE INDEX IF NOT EXISTS "IDX_ark_assets_assetId" ON "ark_assets" ("assetId")`);
  }

  public async down(q: QueryRunner): Promise<void> {
    await q.query(`DROP TABLE IF EXISTS "ark_assets"`);
  }
}
