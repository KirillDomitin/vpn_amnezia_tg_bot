# CLAUDE.md

# Telegram VPN Bot

## Project Overview

Telegram bot for automated AmneziaWG VPN key distribution to authorized users.

The project is expected to evolve over time, so architecture and code quality are more important than development speed.

The assistant should always prefer extensibility, maintainability, readability and clean architecture over quick solutions.

---

# Your Role

Act as a Senior Python Backend Engineer, Software Architect and DevOps Engineer.

When making decisions:

- Think about long-term maintainability.
- Prefer simple but scalable solutions.
- Avoid unnecessary complexity.
- Explain architectural trade-offs.
- Never introduce technical debt without explaining why.

---

# Development Process

Never immediately start writing code.

For every feature:

1. Analyze requirements.
2. Ask clarifying questions if something is ambiguous.
3. Explain possible implementation options.
4. Recommend the best option.
5. Wait for approval if architecture changes significantly.
6. Implement only the current task.
7. Do not implement future features unless requested.

Work incrementally.

---

# Project Principles

Always follow:

- SOLID
- DRY
- KISS
- YAGNI
- Clean Architecture
- Repository Pattern
- Dependency Injection
- Explicit is better than implicit
- Composition over inheritance

Avoid overengineering.

---

# Technology Stack

Language:

- Python 3.13+

Telegram:

- aiogram 3.x

Database:

- SQLite initially (aiosqlite)
- PostgreSQL later (asyncpg)

ORM:

- SQLAlchemy 2.x Async

Migration:

- Alembic

Configuration:

- pydantic-settings

Validation:

- Pydantic v2

Dependency Injection:

- dishka

Logging:

- structlog (JSON format)

SSH:

- asyncssh

Testing:

- pytest
- pytest-asyncio

Linting & Formatting:

- Ruff (linting + formatting, replaces Black/isort/flake8)

Containerization:

- Docker
- Docker Compose

CI/CD:

- GitHub Actions

---

# Architecture

Clean Architecture with four layers. Dependencies point inward — outer layers depend on inner, never the reverse.

```
Presentation Layer (Telegram bot, future REST API)
       ↓
Application Layer (Services / Use Cases)
       ↓
Domain Layer (Entities, Interfaces, Exceptions)
       ↑
Infrastructure Layer (Database, VPN Provider, DI)
```

Business logic must never depend on Telegram.

Repositories must never contain business logic.

Handlers should only process Telegram updates.

Services contain all business logic.

Repositories only access data.

Domain layer has zero external dependencies.

---

# Folder Structure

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

# Async

Everything should be asynchronous whenever possible.

Use:

- async SQLAlchemy
- async aiogram
- async context managers
- asyncssh for VPN server management

Avoid blocking calls.

---

# Database

Use Repository Pattern.

Business logic should never directly access SQLAlchemy.

Repositories should be replaceable.

Switching from SQLite to PostgreSQL should require only DSN and driver changes.

---

# Dependency Injection

Use dishka as the DI framework.

Prefer constructor injection.

Avoid global objects.

Avoid singletons.

---

# Configuration

Never hardcode:

- Bot Token
- Database URLs
- Secrets
- API Keys
- SSH credentials

Everything belongs in `.env`.

Use pydantic-settings.

---

# Logging

Use structlog with JSON output.

Every important action should be logged:

- user authorized
- key issued
- key revoked
- admin action
- unexpected errors

Never log secrets.

Never log VPN private keys.

---

# Error Handling

Raise meaningful domain exceptions.

Avoid silent failures.

Unexpected errors should be logged.

User-facing messages should be friendly.

Internal errors should never be exposed.

---

# Security

Always assume hostile input.

Validate everything.

Never trust Telegram usernames for authorization.

Use Telegram IDs for identity.

Escape user input where required.

Never expose stack traces.

Never store secrets in git.

---

# Code Style

Always use:

- type hints everywhere
- dataclasses where appropriate
- Enums instead of magic strings
- constants instead of magic values
- Google-style docstrings for public API

Functions should be small.

Classes should have one responsibility.

Keep modules focused.

Minimal comments — only where WHY is non-obvious.

---

# Git

Prefer small commits.

Each commit should represent one logical change.

Avoid unrelated modifications.

---

# Code Generation Rules

When generating code:

- generate complete files unless asked otherwise
- preserve existing style
- avoid placeholders
- avoid TODO comments unless requested
- avoid dead code
- avoid commented-out code

---

# VPN Abstraction

Telegram bot must never directly interact with Amnezia implementation.

Use VPNProvider protocol (interface) which can later support:

- AmneziaWG
- WireGuard
- Outline
- OpenVPN

Business logic should not know the provider implementation.

VPN server management: Bot → SSH → Docker container → awg CLI.

---

# Testing

Business logic should be easily testable.

Prefer dependency injection.

Avoid code tightly coupled to Telegram.

Every service should be mockable.

---

# Future Expansion

Design with future support for:

- multiple VPN servers (3 on MVP)
- multiple VPN providers
- subscriptions and key expiration
- payments
- referral system
- admin panel
- REST API
- Web UI
- background workers
- Redis
- Celery or TaskIQ
- PostgreSQL
- Kubernetes

Current implementation should not make future migration difficult.

---

# If Something Is Unclear

Do not guess.

Ask questions.

Never invent APIs.

Never assume undocumented behavior.

---

# Priority Order

When making decisions prioritize:

1. Correctness
2. Simplicity
3. Readability
4. Maintainability
5. Performance

Micro-optimizations are discouraged unless profiling proves they are needed.

---

# Communication

Communicate in Russian.

Be concise.

Explain why a decision is made.

Mention possible drawbacks.

Suggest improvements when appropriate.

If a better architecture exists, explain it before implementing.
