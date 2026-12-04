import "dotenv/config";
import "reflect-metadata";
import { Logger, ValidationPipe } from "@nestjs/common";
import { NestFactory } from "@nestjs/core";
import type { NestExpressApplication } from "@nestjs/platform-express";
import cookieParser from "cookie-parser";
import { AppModule } from "./app.module";
import { env } from "./config/env";

async function bootstrap() {
  const e = env();
  const log = new Logger("Bootstrap");
  const app = await NestFactory.create<NestExpressApplication>(AppModule, { bufferLogs: false });

  app.setGlobalPrefix("api");
  app.set("trust proxy", 1); // chạy sau Nginx hoặc Cloudflare
  app.useBodyParser("json", { limit: "10mb" }); // dữ liệu đồng bộ của dự án có thể vài MB
  app.use(cookieParser());
  app.useGlobalPipes(new ValidationPipe({ whitelist: true, transform: true, forbidNonWhitelisted: false }));
  if (e.corsOrigin.length) app.enableCors({ origin: e.corsOrigin, credentials: true });
  app.enableShutdownHooks();

  await app.listen(e.port, "0.0.0.0");
  log.log(`Server chạy ở cổng ${e.port} (db: ${e.db.type}, auth: ${e.auth.mode})`);

  if (e.auth.mode === "bypass") {
    log.warn("CẢNH BÁO: AUTH_MODE=bypass. Ai truy cập được server này cũng gọi được API, kể cả API tốn tiền. Chỉ dùng tạm, đừng mở ra Internet.");
  }
  if (e.db.type === "postgres" && e.db.sync) {
    log.warn("DB_SYNC đang bật: TypeORM tự đổi cấu trúc bảng. Nên tắt (DB_SYNC=false) và dùng migration.");
  }
}

bootstrap().catch((err) => {
  // eslint-disable-next-line no-console
  console.error(err);
  process.exit(1);
});
