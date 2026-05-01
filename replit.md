# Workspace

## Overview

pnpm workspace monorepo using TypeScript. Each package manages its own dependencies.

## Stack

- **Monorepo tool**: pnpm workspaces
- **Node.js version**: 24
- **Package manager**: pnpm
- **TypeScript version**: 5.9
- **API framework**: Express 5
- **Database**: PostgreSQL + Drizzle ORM
- **Validation**: Zod (`zod/v4`), `drizzle-zod`
- **API codegen**: Orval (from OpenAPI spec)
- **Build**: esbuild (CJS bundle)

## Key Commands

- `pnpm run typecheck` — full typecheck across all packages
- `pnpm run build` — typecheck + build all packages
- `pnpm --filter @workspace/api-spec run codegen` — regenerate API hooks and Zod schemas from OpenAPI spec
- `pnpm --filter @workspace/db run push` — push DB schema changes (dev only)
- `pnpm --filter @workspace/api-server run dev` — run API server locally

See the `pnpm-workspace` skill for workspace structure, TypeScript setup, and package details.

## Django Backend

Located at `artifacts/django-backend/`. Runs on **port 8000**.

- **Framework**: Django 5.2 + Django REST Framework 3.17
- **Database**: SQLite (default) — swap to PostgreSQL via `DATABASES` in `core/settings.py`
- **CORS**: `django-cors-headers` enabled (all origins in DEBUG mode)
- **Workflow**: `Django Backend` — `cd artifacts/django-backend && python manage.py runserver 0.0.0.0:8000`

### Key endpoints
- `GET /health/` — health check
- `GET /api/` — API root with endpoint listing
- `GET/POST /api/items/` — Items CRUD
- `GET/PUT/PATCH/DELETE /api/items/<id>/` — single Item
- `/admin/` — Django admin panel

### Django commands
- `cd artifacts/django-backend && python manage.py makemigrations` — create migrations
- `cd artifacts/django-backend && python manage.py migrate` — apply migrations
- `cd artifacts/django-backend && python manage.py createsuperuser` — create admin user
- `cd artifacts/django-backend && python manage.py shell` — interactive shell

### Adding a new app
```bash
cd artifacts/django-backend && python manage.py startapp <appname>
```
Then add `'<appname>'` to `INSTALLED_APPS` in `core/settings.py` and wire up its URLs in `core/urls.py`.
