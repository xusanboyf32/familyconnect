# FamilyConnect

Oilaviy muammolarni hal qilishda yordam beradigan platforma. Foydalanuvchilar imom, psixolog va yurist bilan bog'lanishi mumkin.

## Texnologiyalar

| Texnologiya | Maqsad |
|-------------|--------|
| FastAPI + async/await | Asosiy framework |
| PostgreSQL + SQLAlchemy 2.0 | Ma'lumotlar bazasi |
| Alembic | Migration |
| Redis | Cache + Rate limiting |
| JWT | Autentifikatsiya |
| Docker + docker-compose | Konteynerizatsiya |
| pytest | Testing |

## O'rnatish

```bash
git clone https://github.com/xusanboyb32/familyconnect.git
cd familyconnect/backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

`.env` ni to'ldiring:

```env
APP_ENV=development
DEBUG=True
APP_NAME=FamilyConnect
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/familyconnectdb
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
REDIS_URL=redis://localhost:6379
ALLOWED_ORIGINS=["http://localhost:3000","http://localhost:5173"]
TELEGRAM_BOT_TOKEN=your-bot-token
OPERATOR_CHAT_ID=your-chat-id
```

```bash
alembic upgrade head
uvicorn main:app --reload
```

Swagger: `http://localhost:8000/docs`

## Docker

```bash
docker-compose up --build
```

## API

### Auth
| Method | URL | Tavsif | Himoya |
|--------|-----|--------|--------|
| POST | `/api/v1/auth/register` | Ro'yxatdan o'tish | — |
| POST | `/api/v1/auth/login` | Kirish | — |
| POST | `/api/v1/auth/specialist/login` | Specialist kirish | — |
| POST | `/api/v1/auth/refresh` | Token yangilash | — |

### Users
| Method | URL | Tavsif | Himoya |
|--------|-----|--------|--------|
| GET | `/api/v1/users/me` | Profil ko'rish | User |
| PATCH | `/api/v1/users/me` | Profil tahrirlash | User |
| PATCH | `/api/v1/users/me/password` | Parol o'zgartirish | User |

### Specialists
| Method | URL | Tavsif | Himoya |
|--------|-----|--------|--------|
| GET | `/api/v1/specialists/` | Ro'yxat | — |
| GET | `/api/v1/specialists/type/{type}` | Tur bo'yicha | — |
| GET | `/api/v1/specialists/{id}` | Bitta profil | — |
| GET | `/api/v1/specialists/me` | O'z profili | Specialist |
| PATCH | `/api/v1/specialists/me` | Profil tahrirlash | Specialist |
| PATCH | `/api/v1/specialists/me/password` | Parol o'zgartirish | Specialist |
| PATCH | `/api/v1/specialists/{id}/verify` | Tasdiqlash | Admin |

### Articles
| Method | URL | Tavsif | Himoya |
|--------|-----|--------|--------|
| GET | `/api/v1/articles/` | Barcha maqolalar | User |
| GET | `/api/v1/articles/specialist/{id}` | Specialist maqolalari | User |
| GET | `/api/v1/articles/{id}` | Bitta maqola | User |
| GET | `/api/v1/articles/my` | O'z maqolalari | Specialist |
| POST | `/api/v1/articles/` | Maqola yaratish | Specialist |
| PATCH | `/api/v1/articles/{id}` | Tahrirlash | Specialist |
| POST | `/api/v1/articles/{id}/publish` | Publish | Specialist |
| POST | `/api/v1/articles/{id}/unpublish` | Unpublish | Specialist |
| DELETE | `/api/v1/articles/{id}` | O'chirish | Specialist |

### Books
| Method | URL | Tavsif | Himoya |
|--------|-----|--------|--------|
| GET | `/api/v1/books/` | Barcha kitoblar | User |
| GET | `/api/v1/books/category/{category}` | Kategoriya bo'yicha | User |
| GET | `/api/v1/books/{id}` | Bitta kitob | User |
| POST | `/api/v1/books/` | Kitob yuklash | Admin |
| PATCH | `/api/v1/books/{id}` | Tahrirlash | Admin |
| POST | `/api/v1/books/{id}/publish` | Publish | Admin |
| POST | `/api/v1/books/{id}/unpublish` | Unpublish | Admin |
| DELETE | `/api/v1/books/{id}` | O'chirish | Admin |

### Bookings
| Method | URL | Tavsif | Himoya |
|--------|-----|--------|--------|
| POST | `/api/v1/bookings/` | So'rov yuborish | User |
| GET | `/api/v1/bookings/my` | O'z bookingleri | User |
| GET | `/api/v1/bookings/{id}` | Ticket ko'rish | User |
| PATCH | `/api/v1/bookings/{id}/cancel` | Bekor qilish | User |

## Testlar

```bash
pytest tests/ -v
pytest tests/ -m auth -v
pytest tests/ -m users -v
pytest tests/ -m specialists -v
pytest tests/ -m bookings -v
```

## Arxitektura



Har bir modul: `router` · `service` · `repository` · `schemas` · `models`

## Xususiyatlar

- JWT access (30 min) + refresh token (7 kun)
- bcrypt parol hash
- Login bloklash — 5 xato → 15 daqiqa blok (Redis)
- UUID primary key — xavfsizlik
- Rate limiting — slowapi + Redis
- Soft delete — ma'lumot bazadan o'chmaydi
- Redis cache — specialists ro'yxati
- Pagination — barcha ro'yxatlarda
- 3 tilli kontent — UZ / RU / EN
- Structured logging — development va production
- Telegram bot — operator uchun bildirishnoma

## Muallif

**Xusanboy** — Python Backend Developer · AI Integration  
[github.com/xusanboyf32](https://github.com/xusanboyf32) · Toshkent · 2026


