# NEXUS CONTROL ULTIMATE — Arsitektur

## 1. Analisis Referensi Lab-RATS

Lab-RATS (github.com/K4N3CO/Lab-RATS) adalah Android RAT dengan:
- Embedded NanoHTTPD server di port 9191
- Reverse WebSocket tunnel via cloud relay
- APK builder otomatis
- Fitur invasif: anti-removal, lockscreen bypass, covert camera/mic, SMS backdoor

NEXUS CONTROL ULTIMATE MENGADopsi pola konektivitas (outbound WebSocket, dashboard terpusat)
tetapi MEMBUANG seluruh mekanisme stealth. Semua modul butuh consent eksplisit.

## 2. Analisis Bot-Hosting.net

| Aspek | Temuan |
|---|---|
| Runtime | Python didukung |
| WebSocket | Didukung (bot Discord pakai WS persisten) |
| Database | MySQL/PostgreSQL/MongoDB/Redis tersedia |
| Free tier | 256 MB RAM, 512 MB storage, backup per jam |
| Port | Baca SERVER_PORT dari environment |
| Env vars | Didukung penuh dengan secret marking |

## 3. Arsitektur Sistem

CLIENT (Web/Telegram/Android)
   | HTTPS / WSS (outbound dari Android)
BACKEND FastAPI
   | SQLAlchemy async
DATABASE PostgreSQL / SQLite

Android client TIDAK membuka port dan TIDAK butuh IP publik.
Koneksi selalu keluar (outbound) ke backend via WSS.

## 4. Alur Konektivitas Android

1. Pairing: user masukkan pairing code -> dapat device token (JWT) + refresh token
2. Android buka WSS ke /ws/device, autentikasi via token di query/header
3. Heartbeat 30 detik; 3 gagal -> offline
4. Reconnect eksponensial backoff 1s..60s
5. Session recovery: backend kirim pending commands

## 5. Perbedaan Fundamental dengan Lab-RATS

| Aspek | Lab-RATS | NEXUS |
|---|---|---|
| Tujuan | Covert RAT | Transparent management |
| Consent | Tidak ada | Eksplisit per modul |
| Indikator | Disembunyikan | Foreground notification |
| File | Eksfiltrasi | SAF + user-picked |
| Shell | Hidden | Hanya API resmi |

## 6. Stack

Backend: Python 3.11, FastAPI, SQLAlchemy 2 async, Pydantic v2, python-jose, passlib[bcrypt]
DB: PostgreSQL 15 (prod), SQLite (dev)
Frontend: HTML5, CSS3, JS ES2022, Three.js opsional
Android: Kotlin, SDK 34, CameraX, MediaProjection, WorkManager, OkHttp WS
Telegram: python-telegram-bot v21 async
Deploy: Bot-Hosting.net, uvicorn, start.sh, env vars
