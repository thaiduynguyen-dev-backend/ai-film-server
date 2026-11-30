// Kiểm R2 thật qua backend đang chạy (cổng PORT, mặc định 4000): tải một ảnh PNG 1 pixel lên,
// mở lại bằng địa chỉ trả về, rồi XÓA ảnh thử. Không để lại gì trong bucket.
// Chạy: npm run build && node scripts/r2-selftest.mjs   (backend phải đang chạy và đã điền R2 trong .env)
import "dotenv/config";
import { createRequire } from "node:module";

const require = createRequire(import.meta.url);
const { StorageService } = require("../dist/storage/storage.service.js");

const API = `http://127.0.0.1:${process.env.PORT || 4000}/api`;
const png = Buffer.from("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGP4z8DwHwAFAAH/q842iQAAAABJRU5ErkJggg==", "base64");
let bad = 0;
const check = (n, ok, x = "") => { if (!ok) bad++; console.log(`${ok ? "OK  " : "FAIL"} ${n}${x ? "  " + x : ""}`); };

const h = await (await fetch(`${API}/health`)).json();
check("backend thấy R2 đã cấu hình", h.r2 === true, `r2=${h.r2} (địa chỉ công khai: ${h.r2Public})`);
if (!h.r2) process.exit(1);

const fd = new FormData();
fd.set("project", "selftest");
fd.set("name", "Selftest");
fd.set("file", new Blob([png], { type: "image/png" }), "Selftest.png");
const r = await fetch(`${API}/assets/upload`, { method: "POST", body: fd });
const j = await r.json();
check("tải ảnh lên R2", r.status === 201, r.status === 201 ? j.key : JSON.stringify(j));
if (r.status !== 201) process.exit(1);

const g = await fetch(j.url);
const body = Buffer.from(await g.arrayBuffer());
check("mở lại bằng địa chỉ trả về", g.status === 200 && body.equals(png), `HTTP ${g.status}, ${g.headers.get("content-type")}`);

const st = new StorageService();
check("có trong bucket (đọc bằng khóa S3)", await st.exists(j.key));
await st.remove(j.key);
check("đã xóa ảnh thử khỏi bucket", !(await st.exists(j.key)));
console.log(bad ? `\n${bad} lỗi` : "\nR2 hoạt động đúng.");
process.exit(bad ? 1 : 0);
