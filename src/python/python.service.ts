import { Injectable, Logger } from "@nestjs/common";
import { execFile } from "node:child_process";
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { join, resolve } from "node:path";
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

  /** Thư mục chứa mọi skill (mỗi skill một thư mục con có SKILL.md và scripts/). */
  get skillsRoot(): string {
    return resolve(this.skillsDir, "..");
  }

  /** Các skill dựng phim có thể chọn để nhập kịch bản: thư mục con có SKILL.md và scripts/kiem_prompt.py. */
  listSkills(): { id: string; name: string; version: string; format: "v35" | "khác"; isDefault: boolean }[] {
    const root = this.skillsRoot;
    if (!existsSync(root)) return [];
    const def = resolve(this.skillsDir);
    const out: { id: string; name: string; version: string; format: "v35" | "khác"; isDefault: boolean }[] = [];
    for (const d of readdirSync(root)) {
      const dir = join(root, d);
      try {
        if (!statSync(dir).isDirectory() || !existsSync(join(dir, "SKILL.md")) || !existsSync(join(dir, "scripts", "kiem_prompt.py"))) continue;
      } catch { continue; }
      const head = readFileSync(join(dir, "SKILL.md"), "utf8").slice(0, 1500);
      const desc = /^description:\s*"?(.*?)"?\s*$/m.exec(head)?.[1] ?? "";
      const ver = /ver[- ]?(\d+)/i.exec(d)?.[1] ?? "";
      const format = existsSync(join(dir, "scripts", "kiem_mau_vang.py")) ? "v35" : "khác";
      out.push({ id: d, name: /^name:\s*"?([^"\r\n]+)"?/m.exec(head)?.[1] ?? d, version: ver ? `ver ${ver}` : desc.slice(0, 20), format, isDefault: resolve(dir) === def });
    }
    return out.sort((a, b) => Number(b.version.replace(/\D/g, "")) - Number(a.version.replace(/\D/g, "")));
  }

  /** Đường dẫn tuyệt đối của skill theo id; chỉ nhận id nằm trong danh sách (không cho đường dẫn tùy ý). Không có id thì dùng mặc định. */
  resolveSkill(id?: string): string | null {
    // "none": không kiểm theo skill (vẫn cần một thư mục skill để nạp bộ đọc, dùng mặc định)
    if (!id || id === "none") return this.skillsDir;
    const hit = this.listSkills().find((x) => x.id === id);
    return hit ? join(this.skillsRoot, hit.id) : null;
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
