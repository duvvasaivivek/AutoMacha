# AutoMacha Setup Instructions

## Backend Setup

```bash
# 1. Virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1          # Windows
source venv/bin/activate              # macOS / Linux

# 2. Install
pip install -r backend/requirements.txt

# 3. Environment
cp backend/.env.example backend/.env
# → Fill in SECRET_KEY, DB_NAME, DB_USER, DB_PASSWORD

# 4. Database
python backend/manage.py migrate

# 5. Launch
python backend/manage.py runserver
# → API live at http://127.0.0.1:8000/api/
```

## Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
# → App live at http://localhost:5173
```

> **Tip**: Celery runs in eager mode locally (`CELERY_TASK_ALWAYS_EAGER=True`), so all background tasks execute synchronously — no Redis or worker process needed for development.

## Production deployment

The Render Blueprint defines paid web, worker, scheduler, Redis, and PostgreSQL resources. Review costs before applying it. Migrations run during pre-deployment, after building the application. Keep exactly one Beat scheduler running.

Set `DEBUG=False`, a unique random `SECRET_KEY` with at least 50 characters, explicit `ALLOWED_HOSTS`, frontend `CORS_ALLOWED_ORIGINS`, and `CSRF_TRUSTED_ORIGINS`. Set `USE_REDIS_CACHE=True`, `REDIS_URL`, and `CELERY_TASK_ALWAYS_EAGER=False` on every backend process. Use the same secret and database settings across web and worker processes. Production startup rejects unsafe cache, task, host, and secret settings.

New accounts start pending. Production login requires an administrator to verify their institute identity and set `verification_status` to `verified`. Email ownership verification is not implemented; entering an institute address does not prove ownership. Audit existing accounts because older registrations defaulted to verified.

`WEBSOCKET_ENABLED` defaults to false in production. Keep it disabled until chat uses secure participant key exchange: the current client derives encryption keys from predictable room IDs. Enabling the flag restores WebSockets with origin and active-user checks, but does not fix encryption. Historical messages also require a migration strategy before changing encryption keys.

Configure durable avatar storage and a media-serving endpoint before enabling uploads. The default filesystem is temporary on Render and production Django does not serve media files. `MEDIA_ROOT` may point at a mounted volume; configure a separate media server or replace the default storage backend with object storage. Configure SMTP and Web Push credentials separately if those features are enabled.

Before releasing, run CI against PostgreSQL, verify Redis and worker/Beat connectivity, test backup restoration, and exercise registration, verification, login, ride acceptance, and logout in staging over HTTPS. `/health/live/` checks process liveness; `/health/ready/` checks database and cache round trips. Confirm the health probe succeeds behind the HTTPS proxy.

Local checks from the repository root:

```powershell
venv\Scripts\python.exe backend/manage.py test apps --settings=config.test_settings --noinput
venv\Scripts\python.exe backend/manage.py makemigrations --check --dry-run --settings=config.test_settings
```

From `frontend`, run `npm ci`, `npm run lint`, and `npm run build`. CI uses PostgreSQL 16; local isolated tests default to SQLite, or use `TEST_DATABASE_URL` to select a disposable PostgreSQL database. Never point it at production. Deployment security checks require production environment variables: `python manage.py check --deploy --fail-level WARNING`.

Backend requirements currently use version ranges. Produce and review a platform-specific dependency lock and vulnerability scan before release; the frontend uses `package-lock.json` with `npm ci`.

References: [Django deployment checks](https://docs.djangoproject.com/en/5.2/ref/checks/), [Channels origin validation](https://channels.readthedocs.io/en/latest/topics/security.html), and [Render Blueprint fields](https://render.com/docs/blueprint-spec).
