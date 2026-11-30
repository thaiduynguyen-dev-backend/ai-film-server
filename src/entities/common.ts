/* Kiểu cột thời gian: Postgres dùng timestamptz, bản thử nghiệm sql.js dùng datetime. */
export const TS: "datetime" | "timestamptz" = process.env.DB_TYPE === "sqljs" ? "datetime" : "timestamptz";

/** Kiểu cột khóa ngoại phải khớp khóa chính uuid: Postgres dùng uuid thật, sql.js dùng varchar. */
export const UUID: "uuid" | "varchar" = process.env.DB_TYPE === "sqljs" ? "varchar" : "uuid";
