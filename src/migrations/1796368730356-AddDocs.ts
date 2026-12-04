import { MigrationInterface, QueryRunner } from "typeorm";

export class AddDocs1796368730356 implements MigrationInterface {
    name = 'AddDocs1796368730356'

    public async up(queryRunner: QueryRunner): Promise<void> {
        await queryRunner.query(`CREATE TABLE IF NOT EXISTS "docs" ("id" uuid NOT NULL DEFAULT uuid_generate_v4(), "scope" character varying(200) NOT NULL, "data" text NOT NULL, "rev" integer NOT NULL DEFAULT '1', "updatedBy" character varying(64), "createdAt" TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(), "updatedAt" TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(), CONSTRAINT "PK_3a13e0daf5db0055b25d829f2f2" PRIMARY KEY ("id"))`);
        await queryRunner.query(`CREATE UNIQUE INDEX IF NOT EXISTS "IDX_bc7faae5dde652c38ccbc167d8" ON "docs" ("scope") `);
    }

    public async down(queryRunner: QueryRunner): Promise<void> {
        await queryRunner.query(`DROP INDEX "public"."IDX_bc7faae5dde652c38ccbc167d8"`);
        await queryRunner.query(`DROP TABLE "docs"`);
    }

}
