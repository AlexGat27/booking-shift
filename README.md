# Сервис бронирования переговорных

API для бронирования переговорных комнат в коворкинге. Сотрудники смотрят доступность, бронируют и отменяют свои слоты. Администратор может отменять любые брони.

## Запуск через Docker

```bash
docker compose up --build
```

Сервис будет на http://localhost:8000, Swagger — http://localhost:8000/docs

Только приложение (если PostgreSQL уже есть):

```bash
docker build -t room-booking .
docker run -p 8000:8000 \
  -e DATABASE_URL=postgresql+asyncpg://booking:booking@host.docker.internal:5432/booking \
  room-booking
```

## Локальный запуск

```bash
poetry install
docker compose up db -d
poetry run alembic upgrade head
poetry run uvicorn app.main:app --reload
```

## Тестовые пользователи

- `ivan` / `1qaz2wsx` — сотрудник
- `maria` / `qwerty12345` — сотрудник
- `admin` / `admin-password` — администратор

## Примеры запросов

Получить токен:

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"login": "ivan", "password": "secret"}'
```

Список комнат:

```bash
curl http://localhost:8000/rooms -H "Authorization: Bearer <token>"
```

Доступность на дату:

```bash
curl "http://localhost:8000/availability?date=2026-06-15" \
  -H "Authorization: Bearer <token>"
```

Создать бронь (room_id=1, slot_id=1 — первая комната, утренний слот):

```bash
curl -X POST http://localhost:8000/bookings \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"room_id": 1, "slot_id": 1, "booking_date": "2026-06-20"}'
```

Отменить бронь:

```bash
curl -X DELETE http://localhost:8000/bookings/1 \
  -H "Authorization: Bearer <token>"
```

## Тесты

```bash
poetry run pytest
```
