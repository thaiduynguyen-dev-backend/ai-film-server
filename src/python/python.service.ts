import { Injectable, Logger } from "@nestjs/common";
import { execFile } from "node:child_process";
import { resolve } from "node:path";
import { env } from "../config/env";

export type PyResult = { code: number; stdout: string; stderr: string };

/**
 * Chạy script Python bằng tiến trình con. Tham số truyền dạng mảng (không qua shell) để không bị chèn lệnh.
 * Chỉ chạy các script nằm trong thư mục python/ của server (cầu nối) hoặc skills/.
 */
@Injectable()
export class PythonService {
  private readonly log = new Logger("Python");

  /** Thư mục chứa cầu nối (server/python). Đổi bằng PYTHON_BRIDGE_DIR nếu cần. */
  get bridgeDir(): string {
    return resolve(process.env.PYTHON_BRIDGE_DIR || resolve(process.cwd(), "python"));
  }

  /** Thư mục skill dựng phim (chứa scripts/*.py), tuyệt đối. */
  get skillsDir(): string {
    return resolve(process.cwd(), env().tools.skillsDir);
  }

  run(script: string, args: string[], opts: { timeoutMs?: number } = {}): Promise<PyResult> {
    const py = env().tools.pythonBin;
    return new Promise((res) => {
      execFile(
        py,
        [script, ...args],
        {
          timeout: opts.timeoutMs ?? 60_000,
          maxBuffer: 32 * 1024 * 1024,
          windowsHide: true,
          encoding: "utf8",
          env: { ...process.env, PYTHONIOENCODING: "utf-8", PYTHONUTF8: "1" },
        },
        (err, stdout, stderr) => {
          const code = err ? (typeof (err as NodeJS.ErrnoException & { code?: unknown }).code === "number" ? ((err as { code: number }).code) : 1) : 0;
          if (err && !stdout) this.log.warn(`Python lỗi (${script}): ${String(err.message).slice(0, 200)}`);
          res({ code, stdout: String(stdout ?? ""), stderr: String(stderr ?? "") });
        },
      );
    });
  }
}
