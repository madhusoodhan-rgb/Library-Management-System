# Deployment guide

## Current deployment status

This is a Django 6.1.2 application with server-rendered templates, Django
admin, and a SQLite database. Vercel supports Django through its Python runtime,
but this project is **not ready for a working production deployment yet**:

- The project uses `db.sqlite3`, and `.gitignore` excludes SQLite files. The
  database currently present on the developer's machine is therefore not in
  the Git repository Vercel deploys.
- Vercel Functions are not a durable place to keep a writable SQLite database.
  Function instances can be replaced or scaled independently, so local file
  changes are not a reliable shared database.
- The Vercel project currently has no configured managed database or project
  environment variables.
- PostgreSQL support now uses `DATABASE_URL` when supplied and keeps SQLite
  for local development. Vercel intentionally fails configuration without
  `DATABASE_URL`; a database provider and its environment variables still need
  to be connected before deployment.
- The existing SQLite records are not automatically copied to PostgreSQL.
  Moving any records requires a separate data migration.

The framework, models, and user-facing features are unchanged. SQLite remains
the local default; PostgreSQL is selected only when `DATABASE_URL` is set.

## Files prepared

- `requirements.txt` declares the Django and Django REST Framework versions
  already installed for this project, plus the PostgreSQL driver.
- `.python-version` selects Python 3.14, matching the local runtime and a
  version supported by Vercel's Python runtime.
- `config/settings.py` keeps local SQLite as-is, uses environment-driven
  production security settings, and defines `STATIC_ROOT` so Vercel can collect
  Django static assets (including Django admin assets).
- A custom `vercel.json` is not required: Vercel detects `manage.py`, Django's
  WSGI application, the Python dependency manifest, and collects static assets
  when `STATIC_ROOT` is configured.

## Deploy to the existing Vercel project

1. Commit and push these local changes to the existing GitHub repository's
   `main` branch only after the repository owner authorizes that action.
2. In the Vercel team `maddy-6173`, open the existing
   `Library-Management-System` project. Do **not** choose **Add New → Project**.
   Verify that the project's Git repository is
   `madhusoodhan-rgb/Library-Management-System` and its production branch is
   `main`. If the existing project is not visible, stop and resolve team
   access; do not create or import a replacement project.
3. Keep the **Root Directory** at the repository root (`.`), which contains
   `manage.py`, `config/`, and `library/`.
4. Let Vercel detect Django/Python. Leave the build command and output
   directory unset; Vercel detects Django and runs static collection. The
   Python version is selected by `.python-version`.
5. Before deploying, add the environment variables below to the applicable
   Vercel environments. Then deploy from the existing project's
   **Deployments** page or let its Git integration build the updated `main`.

## Environment variables

Configure these under **Project → Settings → Environment Variables**:

| Name | Value |
| --- | --- |
| `DJANGO_SECRET_KEY` | Generate a unique value locally, for example with `python -c "import secrets; print(secrets.token_urlsafe(50))"`. Paste it directly into Vercel; do not commit it or put it in this guide. |
| `DJANGO_DEBUG` | `False` in Preview and Production. |
| `DATABASE_URL` | PostgreSQL connection URL from the managed database provider. Add it as a secret in Vercel; never commit it or paste it into chat. |
| `DJANGO_ALLOWED_HOSTS` | Optional comma-separated custom hostnames, without `https://` (for example `library.example.com`). Vercel's `VERCEL_URL` is included automatically. |
| `CSRF_TRUSTED_ORIGINS` | Optional comma-separated full origins, including scheme (for example `https://library.example.com`). Vercel's `VERCEL_URL` origin is included automatically. |

For local development, set `DJANGO_SECRET_KEY` and optionally `DJANGO_DEBUG=True`
in your shell. Never commit `.env`, `.env.local`, or real credentials.

## Required database decision before production

Connect a PostgreSQL database through the Vercel Marketplace or another
managed provider, then add its PostgreSQL connection URL as `DATABASE_URL` to
the Vercel project. The app requires TLS on Vercel when the connection URL does
not specify an `sslmode`.

Run the schema migrations once against the managed database before using the
app, then create an administrator account:

```bash
python manage.py migrate
python manage.py createsuperuser
```

Run these commands from an environment where `DATABASE_URL` and
`DJANGO_SECRET_KEY` are set privately to the same values used in Vercel. The
SQLite file is ignored by Git; no records or admin users have been copied to
PostgreSQL by these deployment changes. Export existing records separately
only if you need to preserve them. If you decide to keep SQLite instead, use a
host with a persistent disk/volume rather than Vercel Functions.

## Local verification

From the project directory, set a temporary local key and run:

```bash
export DJANGO_SECRET_KEY='local-only-test-key'
python manage.py check
python manage.py test
```

Use a unique generated key for an actual deployment, not the example value
above.
