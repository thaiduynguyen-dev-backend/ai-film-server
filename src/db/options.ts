import { join } from "node:path";
import type { DataSourceOptions } from "typeorm";
import { env } from "../config/env";
import { ENTITIES } from "../entities";

/** Dùng chung cho ứng dụng và cho lệnh migration (src/data-source.ts). */
export function dbOptions(): DataSourceOptions {
  const d = env().db;

  // Chỉ để chạy thử nhanh không cần PostgreSQL (dữ liệu nằm trong bộ nhớ, mất khi tắt server).
  if (d.type === "sqljs") {
    return { type: "sqljs", entities: ENTITIES, synchronize: true, autoSave: false };
  }

  return {
    type: "postgres",
    ...(d.url ? { url: d.url } : { host: d.host, port: d.port, username: d.user, password: d.password, database: d.name }),
    ssl: d.ssl ? { rejectUnauthorized: false } : false,
    entities: ENTITIES,
    synchronize: d.sync,
    migrations: [join(__dirname, "..", "migrations", "*.js")],
    migrationsRun: false,
  };
}
