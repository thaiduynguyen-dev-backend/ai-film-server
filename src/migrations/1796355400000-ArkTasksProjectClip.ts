import { MigrationInterface, QueryRunner } from "typeorm";

/**
 * ark_tasks: thêm projectId/clipId dạng chữ (mã dự án, mã clip như "T1C01"), bỏ khóa ngoại tới bảng clips.
 * Viết để chạy an toàn ở cả hai trường hợp: DB mới (bản nền đã đúng cấu trúc, các lệnh dưới không làm gì)
 * và DB cũ do DB_SYNC tạo bằng cấu trúc cũ (clipId là uuid có khóa ngoại, chưa có projectId).
 */
export class ArkTasksProjectClip1796355400000 implements MigrationInterface {
  name = "ArkTasksProjectClip1796355400000";

  public async up(q: QueryRunner): Promise<void> {
    if (!(await q.hasTable("ark_tasks"))) return;
    const cols = await q.query(
      `SELECT column_name, data_type FROM information_schema.columns WHERE table_schema = current_schema() AND table_name = 'ark_tasks'`,
    );
    const type = (n: string): string | undefined => cols.find((c: { column_name: string }) => c.column_name === n)?.data_type;

    if (type("clipId") && type("clipId") !== "character varying") {
      // Bản ghi cũ trỏ tới bảng clips theo uuid, không dùng được nữa: bỏ ràng buộc, đổi cột sang chữ
      await q.query(`DELETE FROM "ark_tasks"`);
      const fks = await q.query(
        `SELECT conname FROM pg_constraint WHERE conrelid = 'ark_tasks'::regclass AND contype = 'f' AND pg_get_constraintdef(oid) LIKE '%("clipId")%'`,
      );
      for (const f of fks) await q.query(`ALTER TABLE "ark_tasks" DROP CONSTRAINT "${f.conname}"`);
      await q.query(`DROP INDEX IF EXISTS "IDX_2e588e94b7d905c7c60796c6f9"`);
      await q.query(`ALTER TABLE "ark_tasks" DROP COLUMN "clipId"`);
      await q.query(`ALTER TABLE "ark_tasks" ADD "clipId" character varying(64) NOT NULL`);
      await q.query(`CREATE INDEX IF NOT EXISTS "IDX_2e588e94b7d905c7c60796c6f9" ON "ark_tasks" ("clipId")`);
    }
    if (!type("projectId")) {
      await q.query(`DELETE FROM "ark_tasks"`);
      await q.query(`ALTER TABLE "ark_tasks" ADD "projectId" character varying(80) NOT NULL DEFAULT ''`);
      await q.query(`CREATE INDEX IF NOT EXISTS "IDX_a068269a66fcb7358f8745d589" ON "ark_tasks" ("projectId")`);
    }
  }

  public async down(): Promise<void> {
    // Không hoàn tác: cấu trúc cũ không còn dùng được
  }
}
