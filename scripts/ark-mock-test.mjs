// Kiểm client BytePlus bằng máy chủ giả lập (theo tài liệu). Không tốn tiền, không cần key thật.
// Chạy: npm run build && node scripts/ark-mock-test.mjs
import http from "node:http";
import { spawn } from "node:child_process";

let created = null;
let auth = null;
let polls = 0;
const server = http.createServer((req, res) => {
  let data = "";
  req.on("data", (c) => (data += c));
  req.on("end", () => {
    res.setHeader("content-type", "application/json");
    auth = req.headers.authorization;
    if (req.method === "POST" && req.url === "/api/v3/contents/generations/tasks") {
      created = JSON.parse(data);
      return res.end(JSON.stringify({ id: "cgt-mock-0001" }));
    }
    if (req.method === "GET" && req.url === "/api/v3/contents/generations/tasks/cgt-mock-0001") {
      polls++;
      const status = polls < 2 ? "running" : "succeeded";
      return res.end(JSON.stringify({
        id: "cgt-mock-0001", status,
        content: status === "succeeded" ? { video_url: "https://x/v.mp4", last_frame_url: "https://x/f.jpg" } : undefined,
        usage: status === "succeeded" ? { completion_tokens: 38400, total_tokens: 38400 } : undefined,
      }));
    }
    res.statusCode = 404;
    res.end(JSON.stringify({ error: { code: "InvalidEndpoint", message: "no" } }));
  });
});

await new Promise((r) => server.listen(4199, r));
const out = [];
const child = spawn(process.execPath, ["dist/scripts/ark-smoke.js", "--model", "2.5", "--dur", "4", "--draft"], {
  env: { ...process.env, ARK_API_KEY: "test-key-123", ARK_BASE_URL: "http://127.0.0.1:4199/api/v3", ARK_POLL_SECONDS: "1" },
});
child.stdout.on("data", (d) => out.push(String(d)));
child.stderr.on("data", (d) => out.push(String(d)));
await new Promise((r) => child.on("close", r));
server.close();

const text = out.join("");
const checks = [
  ["header Authorization: Bearer", auth === "Bearer test-key-123"],
  ["model id đúng", created?.model === "dreamina-seedance-2-5-260628"],
  ["draft ép 480p", created?.resolution === "480p" && created?.draft === true],
  ["content[0] là text", created?.content?.[0]?.type === "text"],
  ["return_last_frame bật, không watermark", created?.return_last_frame === true && created?.watermark === false],
  ["duration 4, generate_audio false", created?.duration === 4 && created?.generate_audio === false],
  ["in token thật 38.400", /38,400/.test(text)],
  ["tiền thật = 38400 × 10,7 / 1 triệu = $0.4109", /\$0\.4109/.test(text)],
];
let bad = 0;
for (const [n, ok] of checks) { console.log(`${ok ? "OK  " : "FAIL"} ${n}`); if (!ok) bad++; }
if (bad) console.log("\n--- đầu ra script ---\n" + text);
console.log(bad ? `\n${bad} lỗi` : `\nTất cả ${checks.length} kiểm tra đạt`);
process.exit(bad ? 1 : 0);
