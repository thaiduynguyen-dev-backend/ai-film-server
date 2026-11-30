// pm2: hai app, một cho dev, một cho production. Cấu hình đọc từ file .env cùng thư mục (do workflow tạo, không nằm trong git).
const base = {
  script: "dist/main.js",
  cwd: __dirname,
  instances: 1,
  exec_mode: "fork",
  autorestart: true,
  max_memory_restart: "700M",
  time: true,
};

module.exports = {
  apps: [
    { ...base, name: "afs-api-dev", env_development: { NODE_ENV: "development" } },
    { ...base, name: "afs-api-prod", env_production: { NODE_ENV: "production" } },
  ],
};
