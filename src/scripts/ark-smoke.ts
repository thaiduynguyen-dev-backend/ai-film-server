/* =====================================================================
   Gọi thử BytePlus THẬT bằng key của bạn. Mặc định: một clip 4 giây, 480p, chỉ có chữ, không âm thanh
   (rẻ nhất có thể, khoảng 0,5 USD với Seedance 2.5). Dùng để xác nhận header xác thực, định dạng
   phản hồi, số token thật và cách tính tiền.

   Chạy:   npm run build && npm run ark:smoke
   Tùy chọn:   --model 2.5|2.5-flash|2.0   --res 480p|720p   --dur 4   --draft   --prompt "..."
   Cần ARK_API_KEY trong file .env (không bao giờ dán key vào chat hay mã nguồn).
   ===================================================================== */
import "dotenv/config";
import { env } from "../config/env";
import type { ModelKey, Resolution } from "../domain/types";
import { ArkClient, ArkError, buildCreateBody } from "../ark/ark.client";
import { ARK_MODELS, costFromTokens, costOf, tokensOf } from "../ark/ark.models";

const arg = (name: string, def?: string) => {
  const i = process.argv.indexOf("--" + name);
  return i >= 0 ? process.argv[i + 1] : def;
};
const flag = (name: string) => process.argv.includes("--" + name);
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

async function main() {
  const e = env().ark;
  const model = (arg("model", "2.5") as ModelKey);
  const draft = flag("draft");
  const res = (draft ? "480p" : arg("res", "480p")) as Resolution;
  const dur = Number(arg("dur", "4"));
  const ratio = arg("ratio", "9:16")!;
  const prompt = arg("prompt", "A small paper boat drifts across calm water at dawn, soft golden light, gentle ripples. Real-time speed, static camera. No text, no music.")!;

  if (!ARK_MODELS[model]) throw new Error(`Model không hợp lệ: ${model}`);
  if (!e.apiKey) throw new Error("Thiếu ARK_API_KEY trong .env");
  if (draft && !ARK_MODELS[model].draft) throw new Error("Chế độ thử (draft) chỉ có ở Seedance 2.5.");

  const est = costOf(model, res, ratio, dur);
  console.log(`Gửi thử: ${ARK_MODELS[model].label}, ${res}, ${dur}s, ${ratio}${draft ? ", draft" : ""}`);
  console.log(`Ước tính: ${tokensOf(dur, res, ratio).toLocaleString("en")} token ≈ $${est.toFixed(2)}`);

  const client = new ArkClient({ apiKey: e.apiKey, baseUrl: e.baseUrl });
  const body = buildCreateBody({ model, prompt, ratio, resolution: res, duration: dur, generateAudio: false, draft, returnLastFrame: true });
  console.log("Request:", JSON.stringify(body));

  const { id } = await client.createTask(body);
  console.log(`Đã tạo task ${id}. Hỏi trạng thái mỗi ${e.pollSeconds}s (tối đa 10 phút)…`);

  const deadline = Date.now() + 10 * 60_000;
  let last = "";
  while (Date.now() < deadline) {
    const t = await client.getTask(id);
    if (t.status !== last) {
      console.log(`  ${new Date().toLocaleTimeString()}  ${t.status}`);
      last = t.status;
    }
    if (t.status === "succeeded") {
      const tokens = t.usage?.completion_tokens ?? 0;
      console.log("\nXONG");
      console.log("  video_url     :", t.content?.video_url);
      console.log("  last_frame_url:", t.content?.last_frame_url);
      console.log(`  token thật    : ${tokens.toLocaleString("en")} (ước tính ${tokensOf(dur, res, ratio).toLocaleString("en")})`);
      console.log(`  tiền thật     : $${costFromTokens(model, res, tokens).toFixed(4)} (ước tính $${est.toFixed(4)})`);
      console.log("\nPhản hồi đầy đủ (để đối chiếu các trường):\n" + JSON.stringify(t, null, 2));
      return;
    }
    if (t.status === "failed" || t.status === "expired" || t.status === "cancelled") {
      console.log("\nKẾT THÚC:", t.status, JSON.stringify(t.error ?? {}));
      process.exitCode = 1;
      return;
    }
    await sleep(e.pollSeconds * 1000);
  }
  console.log("Hết 10 phút mà task chưa xong. Task ID:", id);
  process.exitCode = 1;
}

main().catch((err) => {
  if (err instanceof ArkError) {
    console.error(`LỖI BytePlus (HTTP ${err.httpStatus}) ${err.code}: ${err.message}`);
    if (err.httpStatus === 401) console.error("→ Kiểm tra ARK_API_KEY, hoặc header xác thực có khác Bearer không.");
  } else {
    console.error(String(err));
  }
  process.exit(1);
});
