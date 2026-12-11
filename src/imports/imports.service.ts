import { BadRequestException, Injectable, InternalServerErrorException, PayloadTooLargeException, UnprocessableEntityException } from "@nestjs/common";
import { randomUUID } from "node:crypto";
import { mkdir, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { PythonService } from "../python/python.service";

export type ImportKind = "kbtap" | "xlsx" | "text";
const MAX_TEXT = 400_000; // ký tự
const MAX_FILE = 20 * 1024 * 1024;

/** Đọc và kiểm một tập kịch bản (KB-TAP v1) từ file .md/.txt, file xlsx hoặc văn bản dán vào. */
@Injectable()
export class ImportsService {
  constructor(private readonly py: PythonService) {}

  listSkills() {
    return this.py.listSkills();
  }

  /** Nhận file .skill (zip) và giải nén vào thư mục skills của máy chủ. */
  async addSkill(file: { buffer: Buffer; originalname: string; size: number } | undefined, replace: boolean) {
    if (!file) throw new BadRequestException("Chưa chọn file .skill.");
    if (!/\.(skill|zip)$/i.test(file.originalname)) throw new BadRequestException("Chỉ nhận file .skill.");
    if (file.size > 60 * 1024 * 1024) throw new PayloadTooLargeException("File skill quá lớn (tối đa 60 MB).");
    const dir = join(tmpdir(), "afs-imports");
    await mkdir(dir, { recursive: true });
    const path = join(dir, `${randomUUID()}.skill`);
    await writeFile(path, file.buffer);
    try {
      const args = ["--file", path, "--dest", this.py.skillsRoot];
      if (replace) args.push("--replace");
      const r = await this.py.run(join(this.py.bridgeDir, "unpack_skill.py"), args, { timeoutMs: 60_000 });
      let json: { id?: string; error?: string } | null = null;
      try { json = JSON.parse(r.stdout); } catch { /* không phải JSON */ }
      if (!json) throw new InternalServerErrorException("Không giải nén được skill (Python).");
      if (json.error) throw new UnprocessableEntityException(json.error);
      return { id: json.id, skills: this.py.listSkills() };
    } finally {
      await rm(path, { force: true }).catch(() => undefined);
    }
  }

  async importScript(input: { kind: ImportKind; file?: { buffer: Buffer; originalname: string; size: number }; text?: string; tap?: number; skill?: string }) {
    const skillDir = this.py.resolveSkill(input.skill);
    if (!skillDir) throw new BadRequestException("Skill đã chọn không có trong thư mục skills của máy chủ.");
    const dir = join(tmpdir(), "afs-imports");
    await mkdir(dir, { recursive: true });
    const id = randomUUID();
    let path: string;
    let flag: "--script" | "--xlsx";

    if (input.kind === "text") {
      const text = (input.text ?? "").replace(/^﻿/, "");
      if (!text.trim()) throw new BadRequestException("Chưa có nội dung kịch bản để đọc.");
      if (text.length > MAX_TEXT) throw new PayloadTooLargeException("Văn bản quá dài (tối đa 400.000 ký tự).");
      path = join(dir, `${id}.md`);
      await writeFile(path, text, "utf8");
      flag = "--script";
    } else {
      const f = input.file;
      if (!f) throw new BadRequestException("Chưa chọn file.");
      if (f.size > MAX_FILE) throw new PayloadTooLargeException("File quá lớn (tối đa 20 MB).");
      const name = f.originalname.toLowerCase();
      if (input.kind === "xlsx") {
        if (!name.endsWith(".xlsx")) throw new BadRequestException("Chỉ nhận file .xlsx.");
        if (f.buffer.subarray(0, 2).toString("latin1") !== "PK") throw new BadRequestException("File không phải xlsx hợp lệ.");
        path = join(dir, `${id}.xlsx`);
        flag = "--xlsx";
      } else {
        if (!/\.(md|txt|kbtap)$/.test(name)) throw new BadRequestException("File KB-TAP phải là .md hoặc .txt.");
        path = join(dir, `${id}.md`);
        flag = "--script";
      }
      await writeFile(path, f.buffer);
    }

    try {
      const bridge = join(this.py.bridgeDir, "import_tap.py");
      const args = ["--skills", skillDir, flag, path];
      // Không kiểm theo skill: chỉ đọc xlsx, bỏ bước chạy bộ kiểm prompt của skill
      if (input.skill === "none") args.push("--no-check");
      if (input.kind === "xlsx" && input.tap) args.push("--tap", String(input.tap));
      const r = await this.py.run(bridge, args, { timeoutMs: 60_000 });

      let json: { error?: string } | null = null;
      try { json = JSON.parse(r.stdout); } catch { /* không phải JSON */ }
      if (!json) {
        throw new InternalServerErrorException(`Không chạy được bộ đọc kịch bản (Python). ${r.stderr.split("\n").filter(Boolean).slice(-1)[0] ?? ""}`.trim());
      }
      if (json.error) throw new UnprocessableEntityException(json.error);
      return json;
    } finally {
      await rm(path, { force: true }).catch(() => undefined);
    }
  }
}
