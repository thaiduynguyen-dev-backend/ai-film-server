/* Kiểu cột thời gian: Postgres dùng timestamptz, bản thử nghiệm sql.js dùng datetime. */
export const TS: "datetime" | "timestamptz" = process.env.DB_TYPE === "sqljs" ? "datetime" : "timestamptz";
