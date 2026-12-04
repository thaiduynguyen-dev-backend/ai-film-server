# AFS Server

Backend của AI Film Studio (Affica): NestJS + TypeORM + PostgreSQL. Gọi BytePlus ModelArk, lưu video trên Cloudflare R2,
kiểm prompt bằng skill Python, cắt khung bằng FFmpeg. Không dùng Docker.

## Trạng thái

| Phần | Tình trạng |
|---|---|
| Khung NestJS, các bảng, TypeORM, migration | Xong; migration chạy tự động khi khởi động (đã thử trên PostgreSQL) |
| Đăng nhập Google qua Firebase, danh sách email, vai trò | Mã xong, **chưa thử với Firebase thật**. Chế độ tự cho qua đã thử |
| Quản lý người dùng (admin) | Xong, đã thử |
| R2 (ghi, đọc link ký, xóa) | Mã xong, **chưa thử với R2 thật** |
| Client gọi BytePlus + script gọi thử | Mã xong, đã thử với máy chủ giả lập. **Chưa thử với BytePlus thật** |
| Hàng đợi giới hạn task, polling, callback, tải về R2, cắt khung | Chưa làm (bước 3) |
| Cầu nối Python kiểm prompt | Chưa làm (bước 4) |
| API cho từng view của client | Chưa làm (bước 5) |

## Thư mục skills

`skills/` là bản sao tạm của bộ skill v9 (kịch bản và dựng phim, kèm các script kiểm bằng Python). Backend gọi các script này
ở bước kiểm prompt. Sau này sẽ tách thành repo riêng. Đổi vị trí bằng biến `SKILLS_DIR`.

## Yêu cầu trên máy chủ

- Node.js 20 trở lên
- PostgreSQL
- Python 3 (cho bộ kiểm skill, bước 4)
- FFmpeg (cho cắt khung, bước 3)

Kiểm nhanh sau khi chạy: `GET /api/health` cho biết DB, R2, key BytePlus, Python, FFmpeg đã sẵn sàng chưa.

## Cài và chạy

```bash
cd server
cp .env.example .env        # điền các giá trị
npm ci                      # hoặc npm install
npm run build
npm start                   # node dist/main.js (tự chạy migration chưa chạy khi khởi động)
```

Chạy lâu dài nên dùng pm2 hoặc systemd:

```bash
npm i -g pm2
pm2 start dist/main.js --name afs-server
pm2 save
```

Phía trước nên có Nginx (hoặc Cloudflare Tunnel) cấp HTTPS cho tên miền, chuyển vào cổng `PORT`.
Đặt `PUBLIC_BASE_URL` thành địa chỉ đó để BytePlus gọi callback được.

## Kiểm tra mà không cần dịch vụ ngoài

```bash
npm run build
npm run smoke                      # 13 kiểm tra: khởi động, health, xác thực, quản lý người dùng
node scripts/ark-mock-test.mjs     # 8 kiểm tra client BytePlus bằng máy chủ giả lập
```

Cả hai dùng sql.js (bộ nhớ), không cần PostgreSQL, R2, Firebase hay key thật.

## Gọi thử BytePlus thật (làm sớm để xác nhận các điểm chưa chắc)

Điền `ARK_API_KEY` trong `.env`, rồi:

```bash
npm run build
npm run ark:smoke                        # 4 giây, 480p, chỉ có chữ, không âm thanh (khoảng $0,5 với 2.5)
npm run ark:smoke -- --draft             # chế độ thử (chỉ Seedance 2.5)
npm run ark:smoke -- --model 2.0 --dur 4
```

Script in ra request, số token thật, tiền thật, và toàn bộ phản hồi. Các điểm cần đối chiếu:

- Header xác thực có đúng `Authorization: Bearer <key>` không.
- Phản hồi có `usage.completion_tokens`, `content.video_url`, `content.last_frame_url` như tài liệu không.
- Số token thật so với ước tính (kích thước pixel từng độ phân giải đang là ước tính).

## Đăng nhập

- `AUTH_MODE=bypass`: tự cho qua, coi như một admin dev. **Tạm thời.** Ai truy cập được server cũng gọi được API tốn tiền.
  Server in cảnh báo mỗi lần khởi động.
- `AUTH_MODE=firebase`: client đăng nhập Google qua Firebase, gửi ID token vào `POST /api/auth/session` để nhận cookie
  phiên httpOnly (hoặc gửi `Authorization: Bearer <idToken>`). Chỉ email có trong bảng `users` và đang bật mới vào được.
  Admin thêm email ở `POST /api/users`; admin đầu tiên tạo từ `ADMIN_EMAILS`.
- Vai trò: `admin` (làm được mọi việc), `editor` (soạn, gửi clip), `reviewer` (duyệt ảnh, xác nhận khung cuối).
- Mật khẩu: chưa có. Khi cần, bật Email/Password trong Firebase, backend không phải đổi vì chỉ kiểm token Firebase.

## Migration

Cấu trúc bảng do migration trong `src/migrations` quản. Đặt `DB_SYNC=false`; khi server khởi động (`DB_MIGRATE=true`, mặc định) nó tự chạy các migration chưa chạy, nên **không cần chạy tay** khi cập nhật mã.

```bash
npm run migration:run                                     # chạy tay (cùng việc server làm lúc khởi động)
npm run migration:generate -- src/migrations/TenThayDoi   # sau khi sửa entity: sinh migration từ phần lệch (cần DB đang chạy, DB_SYNC=false)
npm run migration:revert                                  # lùi một migration
```

- `Baseline` là cấu trúc đầu tiên. Nếu gặp DB cũ do `DB_SYNC` tạo từ trước (đã có bảng `projects`) thì nó tự bỏ qua, các migration sau sửa phần lệch.
- Quy trình đổi bảng: sửa entity, rồi `npm run migration:generate -- src/migrations/<Tên>` (nên trỏ vào một DB trống hoặc DB đã chạy hết migration), đọc file sinh ra, commit cùng mã. Server bản chạy tự áp dụng khi khởi động.
- Muốn migration sinh ra đúng, DB đang dùng để sinh phải đã chạy hết các migration trước đó, và `DB_SYNC=false`.
- Có thể kiểm xem entity còn lệch DB không bằng `npx typeorm schema:log -d dist/data-source.js` (rỗng nghĩa là khớp).
