# Deployment implementation verification — 2026-12-05

Branch: `deploy/render`; base: `e05b870` (`iteracion-04`). Local commits only.
No Render resources, real email, shared databases, pushes, merges or PRs were used.

## Implemented

Render Blueprint with ordered API/SPA rewrites, shared settings, explicit deployment branch,
disabled subsequent automatic deployment, private PostgreSQL access and paid scheduled tasks.
Gunicorn respects PORT and defaults to one worker. Production startup validates settings,
waits for PostgreSQL, serializes migrations/reference initialization with an advisory lock,
optionally bootstraps ROOT, collects static files, checks settings and execs Gunicorn.
Scheduler guards exclude overlapping processors and concurrent initialization; it refuses
pending migrations and retains all eight processors. Compose development worker is retained.

Central Brevo HTTPS backend preserves text/HTML, sender identity, recipients, Reply-To,
base64 attachments, message counts and fail_silently. It sanitizes failures and sends no
blind HTTP retries. All existing outboxes retain their backoff and honor Retry-After.
Profile storage explicitly selects private filesystem or PostgreSQL binary storage.
Migration: `users/0010_privateprofileimage.py`, additive dedicated image table.
ROOT bootstrap is disabled by default, preserves credentials and creates no commercial wallet.
Registration approval gate, business roles, session/CSRF controls and existing React routes remain.

Iteration-04 fixes: historical catalogue loader no longer writes image columns before their
migration; redundant withdrawal definitions removed while retaining active behavior; schema
field type declared; lint/format errors corrected. Stale check-in test keyword, outbox test
transaction boundaries, expired OTP fixture constraints, stale force-authenticated profile
objects and environment-dependent configuration tests corrected. ROOT tests now verify the
requested absence of a commercial wallet. No tests were removed or thresholds reduced.

## Executed verification

Python 3.13.16 in new isolated `.venv-deploy` and `.venv-runtime`; development and production
requirements installed with `--require-hashes`. Existing `.venv` preserved. PostgreSQL **17.7**
compiled into `/tmp/alas-pg` and run with a new isolated cluster on loopback port 55439;
CI remains configured for PostgreSQL **17.11**. No SQLite substitution.

Commands executed from backend with `DJANGO_SETTINGS_MODULE=config.settings.test` and
`TEST_DATABASE_URL` pointing to the isolated `test_deploy` database:

```bash
python -m pip check
ruff check .
ruff format --check .
python manage.py check
python manage.py migrate --noinput
python manage.py migrate --check
python manage.py makemigrations --check --dry-run
pytest --cov --cov-report=term-missing --cov-fail-under=70
python manage.py spectacular --validate --fail-on-warn --file /tmp/schema.yaml
python manage.py initialize_runtime
python manage.py initialize_runtime
python manage.py run_background_tasks --once
```

All final checks pass. Full suite: **578 passed, 0 failed, 262.35 seconds**; coverage
**88.08%** against unchanged 70% threshold. The suite includes mocked Brevo errors/mapping,
outbox Retry-After/preservation, production settings rejection, bootstrap idempotency, private
storage authorization/persistence, task exclusion/readiness and real local HTTP proxy behavior.
An additional rerun of the proxy test, extended to a real authenticated boarding-pass PDF,
passed **1 test in 14.42 seconds**. Earlier full reproduction had 554 passes/20 failures;
those failures were corrected before the final complete run. No external HTTP email was sent.

Fresh migrations, repeated initialization and required geography catalogues succeeded
(250 countries, 5327 subdivisions, 172238 localities). All eight task processors completed
successfully with synthetic frontend URLs. First task attempt without those URLs correctly
failed; CI now supplies synthetic public links.

With actual production settings and synthetic values, `sh scripts/start-production.sh`
started Gunicorn using locked production requirements on **PORT=18081**, returned health
**200** backed by PostgreSQL, and terminated cleanly. `python manage.py check --deploy`
passed at its normal error threshold with **W005 and W021** visible: subdomain HSTS and preload
are deliberately not enabled without the operator decision. No warnings were silenced.

Frontend `npm ci` and `npm run build`: passed with Node **24.22.3**; 1970 modules built.
Existing output warns about a >500 kB bundle; npm reports two high dependency advisories.
No unrelated dependency upgrade or UI change was made. Browser API paths and credentials
remain relative/same-origin; the legacy home client now handles non-JSON errors consistently.

`render.yaml` passed the published JSON schema at
[Render's schema endpoint](https://render.com/schema/render.yaml.json), with semantic review
against the [official specification](https://render.com/docs/blueprint-spec). CI YAML parses.
`sh -n backend/scripts/start-production.sh`, Ruff and `git diff --check` passed.
Compose `config --quiet` passed using Windows Docker CLI with synthetic variables forwarded
through WSLENV. Existing Compose services and worker definitions were retained.

## Limits and remaining operator actions

- Docker daemon is unavailable in this WSL environment, including the Windows Docker CLI.
  **Production Docker build/start and actual Compose service startup were not executed.**
  CI now includes production image build/start, health, repeated initialization and tasks;
  these new remote CI jobs have not been run.
- Referenced GitHub run metadata confirms both failed jobs; log downloads return 404
  (BlobNotFound). Frontend failure did not reproduce locally; backend failures did.
- Official JSON schema validation does not replace authenticated Render-side Blueprint
  validation or prove account-specific plan/region/resource availability.
- Operator must review Cron charges, import Blueprint, supply identical stable backend secrets,
  replace assigned URLs/hosts/rewrite target, configure Brevo sender/key, provision ROOT and
  remove temporary bootstrap credentials. Approve/configure a real policy before enabling
  registration. Configure backup/restore and database expiry monitoring.
- Real Render rewrites, TLS edge behavior, browser acceptance, email provider acceptance and
  recipient delivery remain external acceptance requirements. Local proxy checks cover SPA
  fallback, methods, login/logout, session persistence, CSRF renewal, multipart/avatar and PDF
  transport; they do not prove Render behavior. If rewrites fail, use the approved common-origin
  proxy/integrated-service fallback. No JWT or relaxed authentication.
- Filesystem mode requires a paid persistent disk with non-root write access. PostgreSQL
  profile media is a limited academic trade-off; switching modes does not copy existing bytes.
- Deployment readiness remains conditional on the unexecuted Docker and external checks.

Required environment values and exact operator procedures are in
[RENDER_BREVO.md](RENDER_BREVO.md) and
[.env.production.example](../../.env.production.example).

## File manifest

Created:

- `.env.production.example`
- `backend/apps/users/management/commands/send_test_email.py`
- `backend/apps/users/migrations/0010_privateprofileimage.py`
- `backend/config/cache.py`
- `backend/config/email_backends/__init__.py`
- `backend/config/email_backends/brevo.py`
- `backend/config/email_backends/retry.py`
- `backend/config/tests/test_brevo.py`
- `backend/config/tests/test_deployment.py`
- `backend/config/tests/test_same_origin_proxy.py`
- `backend/scripts/production_smoke.py`
- `backend/scripts/start-production.sh`
- `docs/deployment/RENDER_BREVO.md`
- `docs/deployment/VERIFICATION.md`
- `render.yaml`

Modified:

- `.env.example`
- `.github/workflows/backend-ci.yml`
- `.gitignore`
- `README.md`
- `backend/.dockerignore`
- `backend/Dockerfile`
- `backend/README.md`
- `backend/apps/communications/management/commands/process_message_notifications.py`
- `backend/apps/communications/services.py`
- `backend/apps/communications/tests/test_hu018_hu019_news_and_messaging.py`
- `backend/apps/communications/views.py`
- `backend/apps/flights/catalogo.py`
- `backend/apps/flights/recommendations.py`
- `backend/apps/flights/serializers.py`
- `backend/apps/flights/tests/test_hu020_recommendations.py`
- `backend/apps/reference/management/commands/initialize_runtime.py`
- `backend/apps/sales/cancellations.py`
- `backend/apps/sales/history.py`
- `backend/apps/sales/journey_mail.py`
- `backend/apps/sales/journey_views.py`
- `backend/apps/sales/mail.py`
- `backend/apps/sales/management/commands/run_background_tasks.py`
- `backend/apps/sales/migrations/0011_rescheduling_resolution.py`
- `backend/apps/sales/tests/test_hu015_history.py`
- `backend/apps/users/administrator_mail.py`
- `backend/apps/users/images.py`
- `backend/apps/users/mail.py`
- `backend/apps/users/management/commands/create_root.py`
- `backend/apps/users/models.py`
- `backend/apps/users/recovery_mail.py`
- `backend/apps/users/services.py`
- `backend/apps/users/tests/test_administration.py`
- `backend/apps/users/tests/test_profile_and_subscription.py`
- `backend/apps/users/tests/test_user_model.py`
- `backend/apps/wallets/payment_services.py`
- `backend/apps/wallets/serializers.py`
- `backend/apps/wallets/services.py`
- `backend/apps/wallets/tests/test_withdrawals.py`
- `backend/apps/wallets/views.py`
- `backend/config/gunicorn.py`
- `backend/config/settings/base.py`
- `backend/config/settings/environment.py`
- `backend/config/settings/production.py`
- `backend/config/tests/test_security.py`
- `frontend/README.md`
- `frontend/src/home/api.ts`
