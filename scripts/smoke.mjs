// Kiểm khói: khởi động server đã build, gọi vài endpoint, rồi tắt.
// Chạy: npm run build && npm run smoke
// Dùng sql.js (bộ nhớ) và chế độ tự cho qua nên không cần PostgreSQL, R2 hay Firebase.
import { spawn } from "node:child_process";
import { readFileSync } from "node:fs";

const PORT = process.env.SMOKE_PORT || "4101";
const BASE = `http://127.0.0.1:${PORT}/api`;

const child = spawn(process.execPath, ["dist/main.js"], {
  env: {
    ...process.env,
    PORT,
    DB_TYPE: "sqljs",
    AUTH_MODE: process.env.SMOKE_AUTH || "bypass",
    ADMIN_EMAILS: "boss@example.com",
    NODE_ENV: "test",
  },
  stdio: ["ignore", "pipe", "pipe"],
});
let out = "";
child.stdout.on("data", (d) => (out += d));
child.stderr.on("data", (d) => (out += d));

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const results = [];
const check = (name, ok, extra = "") => {
  results.push(ok);
  console.log(`${ok ? "OK  " : "FAIL"} ${name}${extra ? "  " + extra : ""}`);
};
const req = async (path, init) => {
  const r = await fetch(BASE + path, { ...init, headers: { "content-type": "application/json", ...(init?.headers || {}) } });
  let body = null;
  try { body = await r.json(); } catch {}
  return { status: r.status, body };
};

try {
  let up = false;
  for (let i = 0; i < 60 && !up; i++) {
    await sleep(500);
    try { up = (await fetch(BASE + "/health")).ok; } catch {}
  }
  check("server khởi động", up);
  if (!up) throw new Error("server không lên.\n" + out);

  const h = await req("/health");
  check("health ok, db ok", h.status === 200 && h.body.ok === true, JSON.stringify(h.body));
  check("python có", !!h.body.python, String(h.body.python));
  check("ffmpeg có", !!h.body.ffmpeg, String(h.body.ffmpeg));
  check("r2 chưa cấu hình (đúng kỳ vọng khi thử)", h.body.r2 === false);

  const mode = await req("/auth/mode");
  check("auth/mode", mode.status === 200 && mode.body.mode === "bypass", JSON.stringify(mode.body));

  const me = await req("/auth/me");
  check("auth/me trả admin dev", me.status === 200 && me.body.user.role === "admin", me.body?.user?.email);

  const users = await req("/users");
  check("users có admin seed từ ADMIN_EMAILS", users.status === 200 && users.body.some((u) => u.email === "boss@example.com"));

  const created = await req("/users", { method: "POST", body: JSON.stringify({ email: "Lan@Example.com", name: "Lan", role: "editor" }) });
  check("tạo user (email viết thường)", created.status === 201 && created.body.email === "lan@example.com", JSON.stringify(created.body));

  const dup = await req("/users", { method: "POST", body: JSON.stringify({ email: "lan@example.com", role: "editor" }) });
  check("trùng email bị từ chối 409", dup.status === 409);

  const bad = await req("/users", { method: "POST", body: JSON.stringify({ email: "khong-phai-email", role: "x" }) });
  check("dữ liệu sai bị từ chối 400", bad.status === 400);

  const patched = await req(`/users/${created.body.id}`, { method: "PATCH", body: JSON.stringify({ role: "reviewer", active: false }) });
  check("sửa vai trò và khóa user", patched.status === 200 && patched.body.role === "reviewer" && patched.body.active === false);

  // Nhập kịch bản: cầu nối Python đọc và kiểm bằng script của skill
  const sample = readFileSync("skills/dung-phim-seedance-ver-9/assets/mau_tap_kich_ban.md", "utf8").replace(/^﻿/, "");
  const imp = await req("/imports/script", { method: "POST", body: JSON.stringify({ kind: "text", text: sample }) });
  check("nhập văn bản dán: đọc đúng tập, beat, clip", imp.status === 201 && imp.body.tap === 2 && imp.body.beats.length === 7 && imp.body.clips.length === 6, imp.body?.message ?? "");
  check("nhập văn bản: có bộ kiểm E/W và câu cần xác nhận", imp.body?.check?.errors === 0 && imp.body?.questions?.length > 0);
  const junk = await req("/imports/script", { method: "POST", body: JSON.stringify({ kind: "text", text: "khong phai kich ban" }) });
  check("văn bản sai định dạng bị từ chối 422", junk.status === 422);
  const empty = await req("/imports/script", { method: "POST", body: JSON.stringify({ kind: "text", text: "  " }) });
  check("văn bản rỗng bị từ chối 400", empty.status === 400);
  const fd = new FormData();
  fd.set("kind", "kbtap");
  fd.set("file", new Blob([sample], { type: "text/markdown" }), "tap.md");
  const upMd = await fetch(BASE + "/imports/script", { method: "POST", body: fd });
  const upMdJson = await upMd.json();
  check("nhập file .md (multipart)", upMd.status === 201 && upMdJson.tap === 2 && upMdJson.source === "kbtap", upMdJson.message ?? "");
  const fd2 = new FormData();
  fd2.set("kind", "xlsx");
  fd2.set("file", new Blob([sample]), "gia.xlsx");
  const bad2 = await fetch(BASE + "/imports/script", { method: "POST", body: fd2 });
  check("file giả xlsx bị từ chối 400", bad2.status === 400);

  const noAuthRoute = await req("/khong-co");
  check("route không tồn tại trả 404", noAuthRoute.status === 404);
} catch (e) {
  console.error(String(e));
  results.push(false);
} finally {
  child.kill();
  await sleep(300);
  const fails = results.filter((x) => !x).length;
  console.log(fails ? `\n${fails} lỗi` : `\nTất cả ${results.length} kiểm tra đạt`);
  if (fails) console.log("--- log server ---\n" + out.slice(-2500));
  process.exit(fails ? 1 : 0);
}
