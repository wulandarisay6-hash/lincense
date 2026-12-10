# NEXUS CONTROL ULTIMATE — Struktur Proyek

nexus-control/
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── config.py                  # Pydantic Settings (sudah ada di PART 1)
│   │   ├── main.py                    # FastAPI app + lifespan + router mounting
│   │   │
│   │   ├── database/
│   │   │   ├── __init__.py
│   │   │   └── session.py             # engine async, sessionmaker, get_db, init_db
│   │   │
│   │   ├── models/                    # SQLAlchemy 2.0 declarative models
│   │   │   ├── __init__.py
│   │   │   ├── user.py                # User, RefreshToken
│   │   │   ├── device.py              # Device, PairingCode
│   │   │   ├── session.py             # DeviceSession
│   │   │   ├── license.py             # License, LicenseActivation
│   │   │   ├── telemetry.py           # Telemetry
│   │   │   └── audit.py               # AuditLog
│   │   │
│   │   ├── schemas/                   # Pydantic v2 request/response
│   │   │   ├── __init__.py
│   │   │   ├── auth.py
│   │   │   ├── device.py
│   │   │   ├── license.py
│   │   │   ├── telemetry.py
│   │   │   └── common.py
│   │   │
│   │   ├── security/
│   │   │   ├── __init__.py
│   │   │   ├── passwords.py           # bcrypt hashing
│   │   │   ├── tokens.py              # JWT access/refresh
│   │   │   └── deps.py                # get_current_user, get_current_device
│   │   │
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── auth_service.py
│   │   │   ├── device_service.py
│   │   │   ├── license_service.py
│   │   │   ├── telemetry_service.py
│   │   │   └── audit_service.py
│   │   │
│   │   └── api/
│   │       ├── __init__.py
│   │       ├── router.py              # agregator semua router
│   │       ├── auth.py                # /api/auth/*
│   │       ├── devices.py             # /api/devices/*
│   │       ├── licenses.py            # /api/licenses/*
│   │       ├── telemetry.py           # /api/telemetry/*
│   │       └── ws.py                  # /ws/device, /ws/dashboard
│   │
│   └── tests/
│       ├── conftest.py
│       ├── test_auth.py
│       ├── test_devices.py
│       └── test_licenses.py
│
├── frontend/                          # PART 4
│   ├── pages/
│   ├── components/
│   ├── css/
│   ├── js/
│   └── assets/
│
├── telegram/                          # PART 5
│   ├── bot.py
│   ├── commands/
│   └── handlers/
│
├── android-client/                    # PART 6
│   └── app/
│
├── scripts/
│   ├── install.sh                     # PART 9
│   ├── start.sh
│   └── backup.sh
│
├── database/
│   └── nexus.db                       # SQLite dev (dibuat otomatis)
│
├── storage/
│   ├── uploads/
│   └── gallery/
│
├── docs/
│   ├── ARCHITECTURE.md                # PART 1
│   └── STRUCTURE.md                   # file ini
│
├── tests/
├── requirements.txt                   # PART 1
├── .env.example                       # PART 1
└── README.md                          # PART 12
