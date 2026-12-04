import { DeleteObjectCommand, GetObjectCommand, HeadObjectCommand, PutObjectCommand, S3Client } from "@aws-sdk/client-s3";
import { getSignedUrl } from "@aws-sdk/s3-request-presigner";
import { Injectable, Logger, ServiceUnavailableException } from "@nestjs/common";
import { createWriteStream } from "node:fs";
import { pipeline } from "node:stream/promises";
import type { Readable } from "node:stream";
import { env } from "../config/env";

/**
 * Lưu video và ảnh trên Cloudflare R2 (giao diện S3).
 * Bucket riêng tư: tool đọc qua link ký sẵn có hạn.
 */
@Injectable()
export class StorageService {
  private readonly log = new Logger("Storage");
  private client?: S3Client;

  get enabled(): boolean {
    const r = env().r2;
    return !!((r.accountId || r.endpoint) && r.accessKeyId && r.secretAccessKey && r.bucket);
  }

  private s3(): S3Client {
    if (!this.enabled) throw new ServiceUnavailableException("R2 chưa cấu hình (R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, R2_BUCKET).");
    if (!this.client) {
      const r = env().r2;
      this.client = new S3Client({
        region: "auto",
        endpoint: r.endpoint || `https://${r.accountId}.r2.cloudflarestorage.com`,
        forcePathStyle: !!r.endpoint,
        credentials: { accessKeyId: r.accessKeyId, secretAccessKey: r.secretAccessKey },
      });
      this.log.log(`R2 sẵn sàng (bucket ${r.bucket})`);
    }
    return this.client;
  }

  /** Ghi tệp. Với tệp lớn nên truyền Buffer đã có sẵn hoặc stream có độ dài. */
  async put(key: string, body: Buffer | Readable, contentType: string, contentLength?: number) {
    await this.s3().send(
      new PutObjectCommand({ Bucket: env().r2.bucket, Key: key, Body: body, ContentType: contentType, ContentLength: contentLength }),
    );
    return key;
  }

  /** Địa chỉ xem tệp: qua tên miền công khai nếu bucket có (R2_PUBLIC_DOMAIN), không thì link ký có hạn. */
  urlFor(key: string, seconds = 3600): Promise<string> {
    const base = env().r2.publicDomain;
    return base ? Promise.resolve(`${base}/${key.split("/").map(encodeURIComponent).join("/")}`) : this.signedGetUrl(key, seconds);
  }

  /** Link tải có hạn (giây). Ảnh tham chiếu gửi BytePlus dùng hạn 24 giờ. */
  signedGetUrl(key: string, seconds = 3600): Promise<string> {
    return getSignedUrl(this.s3(), new GetObjectCommand({ Bucket: env().r2.bucket, Key: key }), { expiresIn: seconds });
  }

  /** Tải tệp từ R2 về đường dẫn trên đĩa (dùng khi ghép video bằng FFmpeg). */
  async downloadTo(key: string, dest: string) {
    const r = await this.s3().send(new GetObjectCommand({ Bucket: env().r2.bucket, Key: key }));
    if (!r.Body) throw new Error(`Tệp rỗng: ${key}`);
    await pipeline(r.Body as Readable, createWriteStream(dest));
  }

  async exists(key: string): Promise<boolean> {
    try {
      await this.s3().send(new HeadObjectCommand({ Bucket: env().r2.bucket, Key: key }));
      return true;
    } catch {
      return false;
    }
  }

  async remove(key: string) {
    await this.s3().send(new DeleteObjectCommand({ Bucket: env().r2.bucket, Key: key }));
  }
}
