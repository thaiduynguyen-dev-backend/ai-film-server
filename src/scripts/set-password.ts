/* =====================================================================
   Đặt mật khẩu cho một tài khoản từ dòng lệnh (dùng cho admin đầu tiên, hoặc khi mọi admin bị khóa).
   Người đó bị đăng xuất khỏi mọi thiết bị. Không nhập mật khẩu thì sinh ngẫu nhiên và in ra một lần.

   Chạy:   npm run build && npm run user:password -- email@aficaglobal.com [mat-khau-moi]
   Email phải có sẵn trong bảng người dùng (admin trong ADMIN_EMAILS được tạo khi server khởi động).
   ===================================================================== */
import "dotenv/config";
import "reflect-metadata";
import { NestFactory } from "@nestjs/core";
import { AppModule } from "../app.module";
import { normalizeEmail } from "../auth/email";
import { UsersService } from "../users/users.service";

async function main() {
  const [rawEmail, password] = process.argv.slice(2);
  const email = normalizeEmail(rawEmail);
  if (!email) throw new Error("Cách dùng: npm run user:password -- email@aficaglobal.com [mat-khau-moi]");

  const app = await NestFactory.createApplicationContext(AppModule, { logger: ["error"] });
  try {
    const users = app.get(UsersService);
    const u = await users.findByEmail(email);
    if (!u) throw new Error(`Không có tài khoản ${email}. Thêm vào ADMIN_EMAILS hoặc nhờ admin thêm trước.`);
    const r = await users.resetPassword(u.id, password);
    console.log(`Đã đặt mật khẩu cho ${email}. Mọi phiên cũ của tài khoản này đã bị đăng xuất.`);
    if (r.generatedPassword) console.log(`Mật khẩu tạm (chỉ hiện một lần, hãy đổi sau khi đăng nhập): ${r.generatedPassword}`);
  } finally {
    await app.close();
  }
}

main().catch((e) => {
  console.error(e instanceof Error ? e.message : e);
  process.exit(1);
});
