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

### Stack
- **Framework**: Django 5.2 + Django REST Framework 3.17
- **Database**: SQLite (local) / PostgreSQL (production)
- **CORS**: `django-cors-headers`
- **Config**: `python-decouple` (reads from `.env`)
- **Workflow**: `Django Backend`

### Structure
```
artifacts/django-backend/
├── config/
│   ├── settings/
│   │   ├── base.py          # Shared settings
│   │   ├── local.py         # Dev overrides (DEBUG=True, CORS open)
│   │   └── production.py    # Prod overrides (PostgreSQL, HTTPS)
│   ├── urls.py              # Root URL config
│   ├── wsgi.py
│   └── asgi.py
├── apps/                    # All Django apps go here
├── requirements/
│   ├── base.txt
│   ├── local.txt
│   └── production.txt
├── templates/
├── static/
├── .env.example
├── Makefile                 # Shortcuts: make run, migrate, superuser, startapp
└── manage.py
```

### Key commands (run from `artifacts/django-backend/`)
- `python manage.py migrate` — apply migrations
- `python manage.py makemigrations` — create migrations
- `python manage.py createsuperuser` — create admin user
- `python manage.py shell` — interactive shell

### Adding a new app
```bash
cd artifacts/django-backend
mkdir -p apps/myapp && python manage.py startapp myapp apps/myapp
```
Then add `'apps.myapp'` to `INSTALLED_APPS` in `config/settings/base.py` and wire URLs in `config/urls.py`.
