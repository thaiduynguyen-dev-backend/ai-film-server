import "dotenv/config";
import { DataSource } from "typeorm";
import { dbOptions } from "./db/options";

/** Dùng cho lệnh `npm run migration:*` (trỏ vào bản đã build: dist/data-source.js). */
export default new DataSource(dbOptions());
