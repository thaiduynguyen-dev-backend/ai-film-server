/* Kiểu dữ liệu dùng chung giữa các bảng và API. Khớp với dữ liệu mock ở client. */

export type Role = "admin" | "editor" | "reviewer";
export const ROLES: Role[] = ["admin", "editor", "reviewer"];

export type CharState = { who: string; screen: "L" | "C" | "R"; lh: string; rh: string; pose: string };

/** Một shot nằm trong prompt của clip (không phải một lần gọi API riêng). */
export type ShotDef = {
  n: number;
  start: number; 
  end: number;
  size: string;
  angle: string; 
  move: string;
  station: string;
  action: string;
  dialog?: { who: string; text: string };
  chars: CharState[];
};

export type ClipStatus = "Nháp" | "Sẵn sàng" | "Đang chạy" | "Thành công" | "Lỗi" | "Bị chặn";

export type TaskStatus = "local_queued" | "queued" | "running" | "succeeded" | "failed" | "expired" | "cancelled";

export type ModelKey = "2.5" | "2.5-flash" | "2.0" | "2.0-fast" | "2.0-mini" | "1.0-pro" | "1.0-fast";
export type Resolution = "480p" | "720p" | "1080p";

export type PromptBlocks = Record<string, string>;
export type CheckItem = { level: "ERROR" | "WARN" | "INFO"; code: string; msg: string };
