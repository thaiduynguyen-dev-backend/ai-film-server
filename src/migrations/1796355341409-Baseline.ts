import { MigrationInterface, QueryRunner } from "typeorm";

export class Baseline1796355341409 implements MigrationInterface {
    name = 'Baseline1796355341409'

    public async up(queryRunner: QueryRunner): Promise<void> {
        // DB cũ do DB_SYNC tạo từ trước: bảng đã có, bỏ qua bản nền (migration sau lo phần lệch cấu trúc)
        if (await queryRunner.hasTable("projects")) return;
        await queryRunner.query(`CREATE EXTENSION IF NOT EXISTS "uuid-ossp"`);
        await queryRunner.query(`CREATE TABLE "projects" ("id" uuid NOT NULL DEFAULT uuid_generate_v4(), "name" character varying(200) NOT NULL, "ratio" character varying(8) NOT NULL DEFAULT '9:16', "note" text, "createdBy" character varying(64), "createdAt" TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(), CONSTRAINT "PK_6271df0a7aed1d6c0691ce6ac50" PRIMARY KEY ("id"))`);
        await queryRunner.query(`CREATE TABLE "episodes" ("id" uuid NOT NULL DEFAULT uuid_generate_v4(), "projectId" uuid NOT NULL, "code" character varying(16) NOT NULL, "title" character varying(200), "createdAt" TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(), CONSTRAINT "UQ_b6d76a3b8ed0e09587f2ab9740c" UNIQUE ("projectId", "code"), CONSTRAINT "PK_6a003fda8b0473fffc39cb831c7" PRIMARY KEY ("id"))`);
        await queryRunner.query(`CREATE INDEX "IDX_f7859effa389e5e9999b1c4890" ON "episodes" ("projectId") `);
        await queryRunner.query(`CREATE TABLE "clips" ("id" uuid NOT NULL DEFAULT uuid_generate_v4(), "episodeId" uuid NOT NULL, "code" character varying(32) NOT NULL, "scene" character varying(64), "durationSec" integer NOT NULL, "shots" text NOT NULL, "refs" text NOT NULL, "audio" text NOT NULL, "status" character varying(16) NOT NULL DEFAULT 'Nháp', "dependsOnCode" character varying(32), "activeVersionId" character varying(36), "createdAt" TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(), "updatedAt" TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(), CONSTRAINT "UQ_031fa314dee4c21033d459a04aa" UNIQUE ("episodeId", "code"), CONSTRAINT "PK_cdb959a37f95935a5d30460dc3c" PRIMARY KEY ("id"))`);
        await queryRunner.query(`CREATE INDEX "IDX_e57261f153cf49c2b9755857d6" ON "clips" ("episodeId") `);
        await queryRunner.query(`CREATE TABLE "assets" ("id" uuid NOT NULL DEFAULT uuid_generate_v4(), "projectId" uuid NOT NULL, "type" character varying(32) NOT NULL, "name" character varying(128) NOT NULL, "status" character varying(16) NOT NULL DEFAULT 'Chưa tạo', "versions" integer NOT NULL DEFAULT '0', "source" character varying(16), "r2Key" character varying(512), "arkAssetId" character varying(256), "note" text, "createdAt" TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(), CONSTRAINT "UQ_ccf0ec9ebe912adb9fe48a15dad" UNIQUE ("projectId", "name"), CONSTRAINT "PK_da96729a8b113377cfb6a62439c" PRIMARY KEY ("id"))`);
        await queryRunner.query(`CREATE INDEX "IDX_e0703a2e9030e296fb714a7106" ON "assets" ("projectId") `);
        await queryRunner.query(`CREATE TABLE "ark_tasks" ("id" uuid NOT NULL DEFAULT uuid_generate_v4(), "projectId" character varying(80) NOT NULL DEFAULT '', "clipId" character varying(64) NOT NULL, "versionId" character varying(36), "versionNo" integer NOT NULL DEFAULT '1', "arkTaskId" character varying(128), "modelKey" character varying(8) NOT NULL, "model" character varying(96) NOT NULL, "resolution" character varying(8) NOT NULL, "draft" boolean NOT NULL DEFAULT false, "generateAudio" boolean NOT NULL DEFAULT true, "durationSec" integer NOT NULL, "status" character varying(16) NOT NULL DEFAULT 'local_queued', "tokens" integer NOT NULL DEFAULT '0', "costUsd" double precision NOT NULL DEFAULT '0', "videoKey" character varying(512), "lastFrameKey" character varying(512), "errorCode" character varying(128), "errorMessage" text, "request" text NOT NULL, "response" text, "submittedAt" TIMESTAMP WITH TIME ZONE, "finishedAt" TIMESTAMP WITH TIME ZONE, "createdBy" character varying(64), "createdAt" TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(), "updatedAt" TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(), CONSTRAINT "PK_ba776a385acfafb593237ae2d0c" PRIMARY KEY ("id"))`);
        await queryRunner.query(`CREATE INDEX "IDX_a068269a66fcb7358f8745d589" ON "ark_tasks" ("projectId") `);
        await queryRunner.query(`CREATE INDEX "IDX_2e588e94b7d905c7c60796c6f9" ON "ark_tasks" ("clipId") `);
        await queryRunner.query(`CREATE INDEX "IDX_e1063f7d011bcbf8ce3539e111" ON "ark_tasks" ("arkTaskId") `);
        await queryRunner.query(`CREATE INDEX "IDX_250111cc74719f143884a2fdac" ON "ark_tasks" ("status") `);
        await queryRunner.query(`CREATE TABLE "frames" ("id" uuid NOT NULL DEFAULT uuid_generate_v4(), "clipId" uuid NOT NULL, "taskId" character varying(36), "shotN" integer NOT NULL, "label" character varying(64) NOT NULL, "t" double precision NOT NULL, "source" character varying(16) NOT NULL, "r2Key" character varying(512) NOT NULL, "approved" boolean NOT NULL DEFAULT false, "approvedBy" character varying(64), "approvedAt" TIMESTAMP WITH TIME ZONE, "createdAt" TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(), CONSTRAINT "PK_24f76d02278950b00a73dd6d363" PRIMARY KEY ("id"))`);
        await queryRunner.query(`CREATE INDEX "IDX_57ed5f406af62acf6700d5d4c4" ON "frames" ("clipId") `);
        await queryRunner.query(`CREATE TABLE "prompt_versions" ("id" uuid NOT NULL DEFAULT uuid_generate_v4(), "clipId" uuid NOT NULL, "v" integer NOT NULL, "blocks" text NOT NULL, "note" text NOT NULL DEFAULT '', "symptom" character varying(128), "changed" text NOT NULL, "checks" text NOT NULL, "active" boolean NOT NULL DEFAULT false, "outcome" character varying(16) NOT NULL DEFAULT 'Chưa gửi', "taskId" character varying(36), "createdBy" character varying(64), "createdAt" TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(), CONSTRAINT "UQ_8ca0167910e7baadcef8413678e" UNIQUE ("clipId", "v"), CONSTRAINT "PK_5411972c2e9c63bd40530b80545" PRIMARY KEY ("id"))`);
        await queryRunner.query(`CREATE INDEX "IDX_8f80b6352afa2a24c04d8ff404" ON "prompt_versions" ("clipId") `);
        await queryRunner.query(`CREATE TABLE "users" ("id" uuid NOT NULL DEFAULT uuid_generate_v4(), "email" character varying(255) NOT NULL, "name" character varying(255), "photoUrl" character varying(1024), "role" character varying(16) NOT NULL DEFAULT 'editor', "active" boolean NOT NULL DEFAULT true, "firebaseUid" character varying(128), "lastLoginAt" TIMESTAMP WITH TIME ZONE, "createdAt" TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT now(), CONSTRAINT "PK_a3ffb1c0c8416b9fc6f907b7433" PRIMARY KEY ("id"))`);
        await queryRunner.query(`CREATE UNIQUE INDEX "IDX_97672ac88f789774dd47f7c8be" ON "users" ("email") `);
        await queryRunner.query(`ALTER TABLE "episodes" ADD CONSTRAINT "FK_f7859effa389e5e9999b1c48908" FOREIGN KEY ("projectId") REFERENCES "projects"("id") ON DELETE CASCADE ON UPDATE NO ACTION`);
        await queryRunner.query(`ALTER TABLE "clips" ADD CONSTRAINT "FK_e57261f153cf49c2b9755857d6b" FOREIGN KEY ("episodeId") REFERENCES "episodes"("id") ON DELETE CASCADE ON UPDATE NO ACTION`);
        await queryRunner.query(`ALTER TABLE "assets" ADD CONSTRAINT "FK_e0703a2e9030e296fb714a71068" FOREIGN KEY ("projectId") REFERENCES "projects"("id") ON DELETE CASCADE ON UPDATE NO ACTION`);
        await queryRunner.query(`ALTER TABLE "frames" ADD CONSTRAINT "FK_57ed5f406af62acf6700d5d4c43" FOREIGN KEY ("clipId") REFERENCES "clips"("id") ON DELETE CASCADE ON UPDATE NO ACTION`);
        await queryRunner.query(`ALTER TABLE "prompt_versions" ADD CONSTRAINT "FK_8f80b6352afa2a24c04d8ff404e" FOREIGN KEY ("clipId") REFERENCES "clips"("id") ON DELETE CASCADE ON UPDATE NO ACTION`);
    }

    public async down(queryRunner: QueryRunner): Promise<void> {
        await queryRunner.query(`ALTER TABLE "prompt_versions" DROP CONSTRAINT "FK_8f80b6352afa2a24c04d8ff404e"`);
        await queryRunner.query(`ALTER TABLE "frames" DROP CONSTRAINT "FK_57ed5f406af62acf6700d5d4c43"`);
        await queryRunner.query(`ALTER TABLE "assets" DROP CONSTRAINT "FK_e0703a2e9030e296fb714a71068"`);
        await queryRunner.query(`ALTER TABLE "clips" DROP CONSTRAINT "FK_e57261f153cf49c2b9755857d6b"`);
        await queryRunner.query(`ALTER TABLE "episodes" DROP CONSTRAINT "FK_f7859effa389e5e9999b1c48908"`);
        await queryRunner.query(`DROP INDEX "public"."IDX_97672ac88f789774dd47f7c8be"`);
        await queryRunner.query(`DROP TABLE "users"`);
        await queryRunner.query(`DROP INDEX "public"."IDX_8f80b6352afa2a24c04d8ff404"`);
        await queryRunner.query(`DROP TABLE "prompt_versions"`);
        await queryRunner.query(`DROP INDEX "public"."IDX_57ed5f406af62acf6700d5d4c4"`);
        await queryRunner.query(`DROP TABLE "frames"`);
        await queryRunner.query(`DROP INDEX "public"."IDX_250111cc74719f143884a2fdac"`);
        await queryRunner.query(`DROP INDEX "public"."IDX_e1063f7d011bcbf8ce3539e111"`);
        await queryRunner.query(`DROP INDEX "public"."IDX_2e588e94b7d905c7c60796c6f9"`);
        await queryRunner.query(`DROP INDEX "public"."IDX_a068269a66fcb7358f8745d589"`);
        await queryRunner.query(`DROP TABLE "ark_tasks"`);
        await queryRunner.query(`DROP INDEX "public"."IDX_e0703a2e9030e296fb714a7106"`);
        await queryRunner.query(`DROP TABLE "assets"`);
        await queryRunner.query(`DROP INDEX "public"."IDX_e57261f153cf49c2b9755857d6"`);
        await queryRunner.query(`DROP TABLE "clips"`);
        await queryRunner.query(`DROP INDEX "public"."IDX_f7859effa389e5e9999b1c4890"`);
        await queryRunner.query(`DROP TABLE "episodes"`);
        await queryRunner.query(`DROP TABLE "projects"`);
    }

}
