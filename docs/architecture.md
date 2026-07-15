# Архитектура и договорённости

## Описание проекта

Telegram-бот для автоматической выдачи VPN-ключей (AmneziaWG) авторизованным пользователям.

Администратор добавляет пользователей в whitelist по Telegram ID. Пользователь открывает бота, выбирает сервер, получает VPN-ключ в формате `vpn://` ссылки и импортирует его в приложение Amnezia VPN.

---

## Бизнес-правила (MVP)

| Правило | Значение |
|---------|----------|
| Максимум ключей на пользователя | 2 |
| Выбор сервера | Пользователь выбирает сам |
| Количество серверов | 3 |
| Комбинации ключей и серверов | Любые (2 на одном, по 1 на разных) |
| Срок действия ключей | Бессрочный |
| Администратор | Один, определяется по Telegram ID в .env |
| Удаление пользователя | Soft delete (is_active=false), ключи отзываются на VPN-сервере, записи помечаются revoked |
| Хранение приватных ключей | В БД (MVP), позже — однократная выдача |
| Хранение серверов | В БД, на MVP добавляются вручную |
| Ожидаемая нагрузка | 30–40 пользователей |

---

## Поток выдачи ключа

```
Пользователь → /start
    │
    ▼
Middleware: есть в whitelist?
    │ нет → "Доступ запрещён"
    │ да
    ▼
Handler: сколько ключей у пользователя?
    │ = 2 → "Лимит достигнут. Отозвать один из ключей?"
    │ < 2
    ▼
Handler: показать список серверов (inline-кнопки)
    │
    ▼ пользователь выбрал сервер
VPNService.issue_key(user_id, server_id)
    │
    ├→ VPNKeyRepository: проверить лимит
    ├→ VPNProvider: создать peer на сервере (SSH → awg)
    ├→ VPNProvider: собрать клиентский конфиг → vpn:// ссылка
    ├→ VPNKeyRepository: сохранить ключ в БД
    │
    ▼
Бот отправляет vpn:// ссылку пользователю
```

---

## Поток отзыва ключа

```
Пользователь → запрос отзыва ключа
    │
    ▼
Handler: показать список активных ключей пользователя
    │
    ▼ пользователь выбрал ключ
VPNService.revoke_key(key_id)
    │
    ├→ VPNProvider: удалить peer на сервере (SSH → awg)
    ├→ VPNKeyRepository: пометить ключ как revoked + revoked_at
    │
    ▼
Бот подтверждает отзыв
```

---

## Команды администратора (MVP)

| Команда | Описание |
|---------|----------|
| Добавить пользователя | Добавить Telegram ID/username в whitelist |
| Удалить пользователя | Soft delete + отзыв всех ключей |
| Список пользователей | Показать всех пользователей и их статус |
| Статус пользователя | Количество ключей, серверы, даты выдачи |

---

## Архитектура

Clean Architecture с четырьмя слоями. Зависимости направлены внутрь — внешние слои зависят от внутренних, никогда наоборот.

```
┌──────────────────────────────────────────────────────┐
│                 Presentation Layer                    │
│  ┌─────────────────────────────────────────────────┐  │
│  │              Telegram Bot (aiogram 3)           │  │
│  │  handlers/user.py    — /start, выбор сервера,   │  │
│  │                        получение/отзыв ключей   │  │
│  │  handlers/admin.py   — управление whitelist     │  │
│  │  middlewares/auth.py — проверка whitelist        │  │
│  │  keyboards/          — inline-кнопки серверов   │  │
│  └────────────────────────┬────────────────────────┘  │
│                           │                           │
├───────────────────────────┴───────────────────────────┤
│                 Application Layer                     │
│  ┌─────────────────────────────────────────────────┐  │
│  │  UserService                                    │  │
│  │   - authorize_user(telegram_id) → User          │  │
│  │   - add_to_whitelist(telegram_id, username)     │  │
│  │   - remove_from_whitelist(telegram_id)          │  │
│  │   - list_users() → list[User]                   │  │
│  │   - get_user_status(telegram_id) → UserStatus   │  │
│  │                                                 │  │
│  │  VPNService                                     │  │
│  │   - issue_key(user_id, server_id) → VPNKey      │  │
│  │   - revoke_key(key_id)                          │  │
│  │   - get_user_keys(user_id) → list[VPNKey]       │  │
│  │   - list_servers() → list[VPNServer]            │  │
│  └────────────────────────┬────────────────────────┘  │
│                           │                           │
├───────────────────────────┴───────────────────────────┤
│                   Domain Layer                        │
│  ┌─────────────────────────────────────────────────┐  │
│  │  Entities:                                      │  │
│  │   User(id, telegram_id, username, is_active,    │  │
│  │        created_at)                              │  │
│  │   VPNKey(id, user_id, server_id, public_key,    │  │
│  │          private_key, config_data, status,      │  │
│  │          created_at, revoked_at)                │  │
│  │   VPNServer(id, name, host, port, public_key,   │  │
│  │            obfuscation_params, max_clients,     │  │
│  │            is_active)                           │  │
│  │                                                 │  │
│  │  Interfaces (Protocol):                         │  │
│  │   UserRepository                                │  │
│  │   VPNKeyRepository                              │  │
│  │   VPNServerRepository                           │  │
│  │   VPNProvider                                   │  │
│  │                                                 │  │
│  │  Constants:                                     │  │
│  │   MAX_KEYS_PER_USER = 2                         │  │
│  │                                                 │  │
│  │  Exceptions:                                    │  │
│  │   UserNotWhitelisted                            │  │
│  │   KeyLimitReached                               │  │
│  │   ServerUnavailable                             │  │
│  │   KeyAlreadyRevoked                             │  │
│  └────────────────────────┬────────────────────────┘  │
│                           │                           │
├───────────────────────────┴───────────────────────────┤
│               Infrastructure Layer                    │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐  │
│  │   Database   │ │ AmneziaWG    │ │    DI        │  │
│  │  (SQLAlchemy │ │  Provider    │ │  (dishka)    │  │
│  │  + aiosqlite)│ │  (asyncssh)  │ │              │  │
│  │              │ │              │ │              │  │
│  │ UserRepo     │ │ SSH → Docker │ │  Container   │  │
│  │ VPNKeyRepo   │ │ → awg CLI   │ │  setup       │  │
│  │ VPNServerRepo│ │              │ │              │  │
│  └──────────────┘ └──────────────┘ └──────────────┘  │
│                                                      │
└──────────────────────────────────────────────────────┘
```

---

## Интеграция с AmneziaWG

### Схема взаимодействия

```
Бот → SSH → VPN-сервер → docker exec → контейнер Amnezia → awg CLI
```

### Формат клиентского конфига

```ini
[Interface]
Address = 10.8.1.X/32
DNS = 1.1.1.1, 1.0.0.1
PrivateKey = <client_private_key>
Jc = 6
Jmin = 10
Jmax = 50
S1 = 55
S2 = 119
S3 = 54
S4 = 6
H1 = ...
H2 = ...
H3 = ...
H4 = ...
I1 = ...
I2 = 
I3 = 
I4 = 
I5 = 

[Peer]
PublicKey = <server_public_key>
PresharedKey = <preshared_key>
AllowedIPs = 0.0.0.0/0, ::/0
Endpoint = <server_host>:<server_port>
PersistentKeepalive = 25
```

### Формат ссылки

```
vpn://<base64url-encoded конфиг>
```

### Создание ключа (алгоритм)

1. Сгенерировать ключевую пару клиента (`awg genkey` / `awg pubkey`)
2. Сгенерировать PresharedKey (`awg genpsk`)
3. Назначить IP-адрес клиенту (следующий свободный в подсети)
4. Добавить peer на сервере (`awg set <interface> peer <pubkey> preshared-key <psk> allowed-ips <ip>/32`)
5. Собрать клиентский конфиг с обфускационными параметрами сервера
6. Закодировать конфиг в base64url
7. Вернуть `vpn://` ссылку

### Отзыв ключа

1. Удалить peer на сервере (`awg set <interface> peer <pubkey> remove`)
2. Обновить статус в БД

---

## Технологический стек

| Компонент | Технология |
|-----------|------------|
| Язык | Python 3.13+ |
| Telegram API | aiogram 3.x |
| База данных | SQLite (aiosqlite) → PostgreSQL (asyncpg) |
| ORM | SQLAlchemy 2.x Async |
| Миграции | Alembic |
| Конфигурация | pydantic-settings |
| Валидация | Pydantic v2 |
| DI | dishka |
| Логирование | structlog (JSON) |
| SSH | asyncssh |
| Линтинг и форматирование | Ruff |
| Тестирование | pytest, pytest-asyncio |
| Контейнеризация | Docker, Docker Compose |
| CI/CD | GitHub Actions |

---

## Структура каталогов

```
src/
    vpn_bot/
        __main__.py

        config/
            settings.py

        domain/
            entities/
                user.py
                vpn_key.py
                vpn_server.py
            interfaces/
                user_repository.py
                vpn_key_repository.py
                vpn_server_repository.py
                vpn_provider.py
            constants.py
            enums.py
            exceptions.py

        application/
            services/
                user_service.py
                vpn_service.py
            dto/
                user.py
                vpn.py

        infrastructure/
            database/
                models/
                    base.py
                    user.py
                    vpn_key.py
                    vpn_server.py
                repositories/
                    user_repository.py
                    vpn_key_repository.py
                    vpn_server_repository.py
                session.py
            vpn/
                amnezia_provider.py
                key_generator.py
                config_builder.py
            di/
                container.py

        presentation/
            telegram/
                bot.py
                handlers/
                    user.py
                    admin.py
                keyboards/
                    inline.py
                middlewares/
                    auth.py
                filters/
                    admin.py

migrations/
    env.py
    versions/

tests/
    unit/
    integration/

docker/
    Dockerfile
    docker-compose.yml
```

---

## RoadMap

| Этап | Название | Что делаем | Результат |
|------|----------|------------|-----------|
| **0** | Скелет проекта | pyproject.toml, структура каталогов, .env.example, .gitignore, git init | ✅ Выполнен |
| **1** | Domain Layer | Entities, interfaces (Protocol), exceptions, enums, constants | Чистый домен без зависимостей |
| **2** | Database | SQLAlchemy models, session factory, Alembic, repositories | Данные пишутся/читаются |
| **3** | Application Layer | UserService, VPNService, DTO | Бизнес-логика работает с mock VPN provider |
| **4** | VPN Provider | SSH-клиент, генерация ключей awg, сборка конфига, vpn:// кодирование | Ключи создаются на реальном сервере |
| **5** | DI Container | dishka container, провайдеры зависимостей | Всё связано |
| **6** | Telegram Bot | Handlers, middlewares, keyboards, filters | Бот работает end-to-end |
| **7** | Docker & Deploy | Dockerfile, docker-compose.yml, GitHub Actions | Проект деплоится |
| **8** | Тесты | Unit (domain, services), integration (repositories) | Покрытие ключевых сценариев |

### Зависимости этапов

```
Этап 0 → Этап 1 → ┬→ Этап 2 ─┐
                   ├→ Этап 3 ─┼→ Этап 5 → Этап 6 → Этап 7
                   └→ Этап 4 ─┘                      │
                                                      ▼
                                                   Этап 8
```

Этапы 2, 3, 4 можно разрабатывать параллельно после Domain Layer.

---

## Будущие расширения

- Несколько VPN-серверов с балансировкой нагрузки
- Срок действия ключей (30 дней, подписка)
- Платные и бесплатные тарифы
- Интеграция с платёжными системами
- Реферальная система
- Панель администратора (веб)
- REST API
- Фоновые задачи (Celery / TaskIQ)
- Система ролей
- Аудит действий администраторов
- Уведомления пользователям
- Redis для кэширования
- PostgreSQL вместо SQLite
- Kubernetes для деплоя

---

## Принятые решения

| Решение | Выбор | Почему |
|---------|-------|--------|
| Архитектура | Clean Architecture (4 слоя) | Чёткое разделение ответственности, направление зависимостей |
| DI фреймворк | dishka | Async-first, нативная интеграция с aiogram 3 |
| Логирование | structlog (JSON) | Структурированные логи, удобно для будущего ELK/Loki |
| Форматирование | Ruff (без Black) | Ruff покрывает и линтинг и форматирование |
| Хранение приватных ключей | В БД (MVP) | Удобство повторного показа ссылки, позже — однократная выдача |
| Хранение серверов | В БД | Гибкость, на MVP добавляются вручную в БД |
| Распределение по серверам | Выбор пользователя | Пользователь сам решает, на каком сервере создать ключ |
| Доступ к VPN серверам | SSH → docker exec → awg | Работает и для локальных, и для удалённых серверов |
| Идентификация пользователей | Telegram ID | Username ненадёжен, может меняться |
| Идентификация администратора | Telegram ID в .env | Один администратор на MVP |
