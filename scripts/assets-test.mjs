// Kiểm route tải ảnh tài sản bằng máy chủ S3 giả (không cần R2 thật, không tốn gì).
// Chạy: npm run build && node scripts/assets-test.mjs
import http from "node:http";
import { spawn } from "node:child_process";

const S3PORT = 4301, APIPORT = 4302;
const puts = [];
const s3 = http.createServer((req, res) => {
  const chunks = [];
  req.on("data", (c) => chunks.push(c));
  req.on("end", () => {
    if (req.method === "PUT") puts.push({ url: req.url, body: Buffer.concat(chunks), type: req.headers["content-type"] });
    res.statusCode = 200; res.setHeader("ETag", '"x"'); res.end();
  });
});
await new Promise((r) => s3.listen(S3PORT, r));

const base = { ...process.env, PORT: String(APIPORT), DB_TYPE: "sqljs", AUTH_MODE: "bypass", NODE_ENV: "test" };
const run = (env) => spawn(process.execPath, ["dist/main.js"], { env: { ...base, ...env }, stdio: "ignore" });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const waitUp = async () => { for (let i = 0; i < 60; i++) { try { if ((await fetch(`http://127.0.0.1:${APIPORT}/api/health`)).ok) return true; } catch {} await sleep(400); } return false; };
const results = [];
const check = (n, ok, x = "") => { results.push(ok); console.log(`${ok ? "OK  " : "FAIL"} ${n}${x ? "  " + x : ""}`); };
const png = Buffer.concat([Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]), Buffer.alloc(64, 7)]);
const up = async (bytes, fields, fname = "a.png") => {
  const fd = new FormData();
  for (const [k, v] of Object.entries(fields)) fd.set(k, v);
  if (bytes) fd.set("file", new Blob([bytes]), fname);
  const r = await fetch(`http://127.0.0.1:${APIPORT}/api/assets/upload`, { method: "POST", body: fd });
  let j = null; try { j = await r.json(); } catch {}
  return { status: r.status, body: j };
};

// 1) R2 chưa cấu hình
let child = run({});
check("server lên (R2 chưa cấu hình)", await waitUp());
let r = await up(png, { project: "phim", name: "Nora" });
check("R2 chưa cấu hình -> 503 có lời nhắc", r.status === 503 && /R2 chưa cấu hình/.test(r.body?.message ?? ""), r.body?.message);
child.kill(); await sleep(500);

// 2) có S3 giả
child = run({ R2_ENDPOINT: `http://127.0.0.1:${S3PORT}`, R2_BUCKET: "bk", R2_ACCESS_KEY_ID: "k", R2_SECRET_ACCESS_KEY: "s" });
check("server lên (có S3 giả)", await waitUp());
r = await up(png, { project: "phim", name: "Nora" });
check("tải PNG hợp lệ -> 201, có khóa và link ký", r.status === 201 && /^assets\/phim\/Nora\/\d+\.png$/.test(r.body?.key ?? "") && /X-Amz-Signature=/.test(r.body?.url ?? ""), JSON.stringify(r.body)?.slice(0, 160));
const put = puts[0];
check("S3 nhận đúng đường dẫn, kiểu tệp và nội dung", put && put.url.startsWith("/bk/assets/phim/Nora/") && put.type === "image/png" && put.body.equals(png), put?.url);
r = await up(Buffer.from("khong phai anh"), { project: "phim", name: "Nora" }, "a.png");
check("tệp không phải ảnh (dù đuôi .png) -> 400", r.status === 400);
r = await up(png, { project: "phim", name: "tên có dấu" });
check("tên tài sản sai quy ước -> 400", r.status === 400);
r = await up(png, { project: "../x", name: "Nora" });
check("mã dự án độc hại -> 400", r.status === 400);
r = await up(null, { project: "phim", name: "Nora" });
check("không có tệp -> 400", r.status === 400);
const okKey = (await up(png, { project: "phim", name: "Damian" })).body?.key;
let g = await (await fetch(`http://127.0.0.1:${APIPORT}/api/assets/url?key=${encodeURIComponent(okKey)}`)).json();
check("cấp link xem ảnh theo khóa", /X-Amz-Signature=/.test(g.url ?? ""));
g = await fetch(`http://127.0.0.1:${APIPORT}/api/assets/url?key=${encodeURIComponent("assets/../../etc/passwd")}`);
check("khóa lạ bị từ chối 400", g.status === 400);
child.kill(); s3.close(); await sleep(300);
const bad = results.filter((x) => !x).length;
console.log(bad ? `\n${bad} lỗi` : `\nTất cả ${results.length} kiểm tra đạt`);
process.exit(bad ? 1 : 0);
