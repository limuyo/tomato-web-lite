# Tomato Web Lite（小白 3 步 VPS 一键搭建）

基于 [zhongbai2333/Tomato-Novel-Downloader](https://github.com/zhongbai2333/Tomato-Novel-Downloader)（v2.5.1 / `c2029691`，MIT）的轻量自托管包。

> **为什么不用 GitHub Pages？** 它是纯静态托管，无法运行 Rust 后端或绕过浏览器 CORS，自建 VPS 同源最稳。

| 路线 | 方式 | 搜索 | 适用 |
| --- | --- | --- | --- |
| `official-api`（默认） | 预编译 `latest-musl` | 支持 | 私有 VPS 开箱即用 |
| `no-official-api` | 源码自编译 | 无（含段评） | 瘦身 / 二次开发 |

## 3 步快速启动

> 前置：Linux VPS + Docker（`curl -fsSL https://get.docker.com | sh`）；自动 HTTPS 需先解析域名并放行 80/443。

1. **下载仓库**
```bash
git clone https://github.com/limuyo/tomato-web-lite.git && cd tomato-web-lite
```

2. **预览并启动**（自动生成密码与 `./data/books`）
```bash
bash deploy.sh --dry-run
# 已有反代/仅本机用: bash deploy.sh
# 自带 Caddy HTTPS（先在 .env 填 DOMAIN）:
bash deploy.sh --with-caddy
```

3. **登录使用**（密码见 `.env` 的 `TOMATO_WEB_PASSWORD`）
- HTTPS：`https://<域名>/`
- SSH 隧道：`ssh -L 18423:127.0.0.1:18423 root@<VPS_IP>` 后打开 `http://127.0.0.1:18423/`（纯 HTTP 需设 `TOMATO_WEB_COOKIE_SECURE=false`）

## 日常维护

```bash
docker compose ps              # 状态
tail -f data/logs/latest.log         # 日志
docker compose pull && docker compose up -d # 更新
docker compose down             # 停止
```

参考：`preview/index.html`（单页 UI 原型）· `audit/check.py`（自检脚本）。

> **安全与合规**：仅供个人私有自托管与学习，务必启用 HTTPS 与密码锁，禁止公网无鉴权暴露。MIT 协议，保留 `zhongbai2333` 版权（见 `LICENSE`）。
