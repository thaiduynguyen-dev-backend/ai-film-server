import { Controller, Get } from "@nestjs/common";
import { InjectDataSource } from "@nestjs/typeorm";
import { execFile } from "node:child_process";
import { DataSource } from "typeorm";
import { Public } from "../auth/auth.decorators";
import { env } from "../config/env";
import { StorageService } from "../storage/storage.service";

const version = (bin: string, arg: string): Promise<string | null> =>
  new Promise((resolve) => {
    execFile(bin, [arg], { timeout: 5000, windowsHide: true }, (err, stdout, stderr) => {
      if (err) return resolve(null);
      resolve((stdout || stderr).split("\n")[0].trim().slice(0, 80) || null);
    });
  });

/** Kiểm tra nhanh server đã sẵn sàng chưa: DB, R2, key BytePlus, Python, FFmpeg. */
@Public()
@Controller("health")
export class HealthController {
  constructor(@InjectDataSource() private readonly ds: DataSource, private readonly storage: StorageService) {}

  @Get()
  async health() {
    const e = env();
    let db = false;
    try {
      await this.ds.query("SELECT 1");
      db = true;
    } catch {
      db = false;
    }
    const [python, ffmpeg] = await Promise.all([version(e.tools.pythonBin, "--version"), version(e.tools.ffmpegBin, "-version")]);
    return {
      ok: db,
      time: new Date().toISOString(),
      db,
      dbType: e.db.type,
      authMode: e.auth.mode,
      r2: this.storage.enabled,
      r2Public: !!e.r2.publicDomain,
      arkKey: !!e.ark.apiKey,
      publicBaseUrl: e.publicBaseUrl || null,
      python,
      ffmpeg,
    };
  }
}
