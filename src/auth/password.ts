import { randomBytes, scrypt as scryptCb, timingSafeEqual } from "node:crypto";

/**
 * Băm mật khẩu bằng scrypt (có sẵn trong Node, không cần thư viện native).
 * Định dạng lưu: scrypt$N$r$p$muối(base64)$hash(base64). Mỗi mật khẩu một muối ngẫu nhiên.
 */
const N = 16384, R = 8, P = 1, KEYLEN = 64;
const MAX_LEN = 128; // chặn mật khẩu quá dài làm nghẽn CPU

const derive = (pw: string, salt: Buffer, n: number, r: number, p: number, len: number) =>
  new Promise<Buffer>((res, rej) => scryptCb(pw.normalize("NFKC"), salt, len, { N: n, r, p, maxmem: 128 * n * r * 2 }, (e, k) => (e ? rej(e) : res(k))));

export async function hashPassword(pw: string): Promise<string> {
  const salt = randomBytes(16);
  const key = await derive(pw, salt, N, R, P, KEYLEN);
  return ["scrypt", N, R, P, salt.toString("base64"), key.toString("base64")].join("$");
}

export async function verifyPassword(pw: string, stored: string | null | undefined): Promise<boolean> {
  // Không có hash (tài khoản chưa đặt mật khẩu, hoặc email không tồn tại): vẫn băm một lần để thời gian
  // phản hồi không lộ email có tồn tại hay không.
  const hash = stored && stored.startsWith("scrypt$") ? stored : await dummy();
  const [, n, r, p, salt, key] = hash.split("$");
  if (typeof pw !== "string" || pw.length > MAX_LEN) return false;
  const want = Buffer.from(key, "base64");
  const got = await derive(pw, Buffer.from(salt, "base64"), Number(n), Number(r), Number(p), want.length);
  return timingSafeEqual(got, want) && hash === stored;
}

let dummyHash: Promise<string> | null = null;
const dummy = () => (dummyHash ??= hashPassword(randomBytes(12).toString("hex")));

/** Luật mật khẩu: tối thiểu 8 ký tự, có chữ hoa, chữ thường, số và ký tự đặc biệt. Trả lý do nếu chưa đạt. */
export function passwordProblem(pw: unknown): string | null {
  if (typeof pw !== "string") return "Mật khẩu không hợp lệ.";
  if (pw.length < 8) return "Mật khẩu cần tối thiểu 8 ký tự.";
  if (pw.length > MAX_LEN) return `Mật khẩu tối đa ${MAX_LEN} ký tự.`;
  if (!/\p{Lu}/u.test(pw)) return "Mật khẩu cần có ít nhất một chữ hoa.";
  if (!/\p{Ll}/u.test(pw)) return "Mật khẩu cần có ít nhất một chữ thường.";
  if (!/\p{Nd}/u.test(pw)) return "Mật khẩu cần có ít nhất một chữ số.";
  if (!/[^\p{L}\p{Nd}]/u.test(pw)) return "Mật khẩu cần có ít nhất một ký tự đặc biệt (ví dụ ! @ # $ %).";
  return null;
}

/** Sinh mật khẩu ngẫu nhiên đạt luật trên (cho admin reset). */
export function generatePassword(): string {
  const pick = (chars: string) => chars[randomBytes(1)[0] % chars.length];
  const sets = ["ABCDEFGHJKLMNPQRSTUVWXYZ", "abcdefghijkmnopqrstuvwxyz", "23456789", "!@#$%^&*?"];
  const all = sets.join("");
  const out = sets.map(pick);
  while (out.length < 16) out.push(pick(all));
  for (let i = out.length - 1; i > 0; i--) { const j = randomBytes(1)[0] % (i + 1); [out[i], out[j]] = [out[j], out[i]]; }
  return out.join("");
}
