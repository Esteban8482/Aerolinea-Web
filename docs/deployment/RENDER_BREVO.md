# Render and Brevo deployment

This academic deployment uses Django sessions and CSRF with browser requests to `/api/v1`.
Read [render.yaml](../../render.yaml) before importing it: the Cron Job is paid. No resources
have been provisioned by this implementation. Names and `onrender.com` URLs are placeholders.

## Operator setup

1. Connect GitHub to Render and grant access to `Esteban8482/Aerolinea-Web`. Select
   **New → Blueprint**, repository branch `deploy/render`, root `render.yaml`.
2. Review the resource list and charges before confirming. `alas-api` is a Docker Web
   Service, `alas-web` a Static Site, `alas-db` PostgreSQL 17 in Oregon, and `alas-tasks`
   a `0.5c-512mb` Cron Job in Oregon. Omit the Cron service before import if its charge is
   not authorized; notification and expiry processing then remain unavailable until scheduled.
   `autoDeployTrigger: off` disables subsequent automatic deployments; importing a Blueprint
   can still create and deploy services. Do not import until configuration is ready.
3. Keep PostgreSQL external access disabled (`ipAllowList: []`). Services use the internal
   `fromDatabase.connectionString`; do not copy database credentials into source.
4. Set the shared environment group `alas-production` for common settings. Generate **one**
   strong random `DJANGO_SECRET_KEY` and enter the identical value at both service prompts
   during import, along with the same Brevo API key. Render does not support `sync: false`
   inside environment groups. After import, secrets may be moved to a manually maintained
   shared group after removing service overrides. Never put bootstrap credentials in the group or frontend service.
5. Replace `DJANGO_ALLOWED_HOSTS` with the actual API hostname and
   `DJANGO_CSRF_TRUSTED_ORIGINS` with the actual HTTPS frontend origin. Replace all four
   frontend link variables. Update the first Static Site rewrite destination to the actual
   API hostname before use. Keep `/api/*` before `/*`, both **rewrites**, never redirects.
6. Deploy the API first. Its startup runs `initialize_runtime`, which waits up to ten
   connection attempts, takes a bounded PostgreSQL session advisory lock, migrates and
   loads only versioned reference catalogues, optionally bootstraps ROOT, checks configuration,
   collects static assets and `exec`s Gunicorn. No SSH or paid pre-deploy command is required.
7. Confirm `https://<api>/api/health/` returns 200. Database failure returns sanitized 503.
   Set Render's health check to `/api/health/`. Then deploy frontend and enable tasks.
8. Cron uses the production Docker stage and command
   `python manage.py run_background_tasks --once`, scheduled `* * * * *`.
   It checks migration readiness and takes a separate advisory lock before running all eight
   existing processors, each with a batch size of 100. Failures preserve outbox records and
   return failure status. It never migrates. Prevent cron execution while deploying migrations; stop any permanent worker before
   starting web initialization, then restart it after migrations finish.
   Provider calls are bounded by `BREVO_TIMEOUT`; large backlogs can take longer than a minute.
   Render delays overlapping cron executions; application locking also protects other schedulers.

The alternative paid Background Worker command is
`python manage.py run_background_tasks --interval 30`. Use either cron or worker, never
both in production. The existing Compose development worker is preserved.

## Variables

[.env.production.example](../../.env.production.example) is a template, not a file automatically
loaded by production. Configure process variables in Render. Do not upload real `.env` files.

| Variables | Requirement and scope |
|---|---|
| `DJANGO_SETTINGS_MODULE`, `DJANGO_DEBUG` | Both backend processes: production module, false. |
| `DJANGO_SECRET_KEY` | Mandatory sensitive shared stable secret, at least 50 characters. |
| `DATABASE_URL` | Mandatory sensitive internal PostgreSQL URL, both processes. |
| `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS` | Mandatory explicit hosts/HTTPS origins, no wildcards. |
| `DJANGO_TRUST_PROXY` | true only behind Render's trusted TLS proxy. |
| `DJANGO_SECURE_HSTS_SECONDS` | Positive; initially 3600; subdomain/preload disabled. W005/W021 are deliberately reported; the operator has not authorized subdomain policy or preload enrollment. |
| `DB_CONN_MAX_AGE`, `WEB_CONCURRENCY`, `PORT` | Optional 60, 1, Render-assigned port respectively; worker count is web-only. |
| `EMAIL_BACKEND` | Mandatory `config.email_backends.brevo.BrevoEmailBackend`. |
| `BREVO_API_KEY` | Mandatory sensitive backend-only Brevo transactional key. |
| `BREVO_SENDER_NAME`, `BREVO_SENDER_EMAIL`, `BREVO_REPLY_TO` | Mandatory Alas / alasaerolinea@gmail.com / same address. |
| `BREVO_TIMEOUT`, `DEFAULT_FROM_EMAIL` | Timeout 1–30 seconds, default 10; explicit sender identity. |
| Four `*_FRONTEND_URL` variables | Mandatory public HTTPS URLs, no credentials, query or fragment. |
| `PRIVATE_PROFILE_STORAGE` | `postgresql` for academic diskless deployment; `filesystem` for local/disk mode. |
| `PRIVATE_MEDIA_ROOT` | Filesystem mode: `/var/lib/aerolinea/private-media`. |
| `BOOTSTRAP_ROOT_*` | Web-only, temporary secrets, described below. |
| `REGISTRATION_POLICY_*` | Gate settings, described below; not an approval. |
| `NODE_VERSION` | Frontend only: 24. Frontend gets no backend secrets. |

Production also retains SMTP as an explicit alternative with its existing TLS/SSL checks;
Brevo does not require any SMTP variables. Development console and test locmem backends remain.
Session/CSRF cookies are secure, SameSite=Lax; session cookies remain HttpOnly. The trusted
proxy must replace `X-Forwarded-Proto` so HTTPS detection does not loop. No CORS/JWT workaround.

## Brevo

Create a Brevo transactional API key and configure verified sender `Alas
<alasaerolinea@gmail.com>` and Reply-To `alasaerolinea@gmail.com`. The project cannot authenticate
the Gmail domain; Brevo can replace the visible From address. This is accepted for academic use.
The centralized Django backend sends HTTPS requests to `https://api.brevo.com/v3/smtp/email`
with `api-key`, text/HTML, To/CC/BCC, Reply-To and inline base64 attachments. It never publishes
attachments. Separate notification messages remain separate requests.

A 201 with `messageId` means provider acceptance, not recipient delivery. Errors are sanitized;
400/401/403 are classified permanent and 429/5xx transient. Existing outboxes retain unsuccessful
jobs and their bounded backoff, extended by valid `Retry-After`. Permanent errors still require
operator correction and remain subject to the existing outbox expiry rules. There are no blind
HTTP retries. Ambiguous timeouts and process crashes can still cause duplicate emails on later
outbox attempts; this transport does not promise exactly-once delivery.

Only after explicit authorization, invoke on the configured runtime:

```bash
python manage.py send_test_email --to recipient@example.com --pdf
```

This explicitly sends a real email, plain text/HTML with an optional synthetic PDF. Nonzero exit
means transport failure. Check Brevo events and the recipient inbox/spam separately for delivery.
Never paste provider keys, bodies, tokens or recipient addresses into logs or support reports.

## ROOT, policy and data

Set web-only `BOOTSTRAP_ROOT_ENABLED=true`, explicit `BOOTSTRAP_ROOT_ID`, optional
`BOOTSTRAP_ROOT_EMAIL`, and strong `BOOTSTRAP_ROOT_PASSWORD`. Restart/deploy the API.
Bootstrap uses the existing provisioning service, validates credentials and never changes an
existing ROOT or its password. ROOT receives no commercial wallet. After confirming login,
set enabled=false and remove all temporary bootstrap values from Render. Existing interactive
`python manage.py create_root --root-id <id>` remains available in runtimes with shell access.

Registration remains disabled until an authorized operator supplies a real policy reference,
version and public URL and sets `REGISTRATION_POLICY_APPROVED=true` and
`REGISTRATION_POLICY_IS_TEST=false`. Do not use development synthetic policies in production.
No approved document is supplied or implied by deployment configuration.

Startup never loads demo accounts, flights, balances or payment data. To load synthetic data
into a deliberately designated demonstration environment, inspect the existing commands first:

```bash
DJANGO_SETTINGS_MODULE=config.settings.development python manage.py cargar_datos_demostracion
```

This existing loader requires DEBUG=True and creates synthetic accounts and balances. Run it
only against a separate local demonstration database, never the production database; do not
enable production DEBUG to bypass the guard. Never use real card data. Free services do not provide administrative SSH;
use an explicitly provisioned administrative job/runtime if an operator needs management commands.
Do not replace normal startup with demo loaders.

## Private media

`filesystem` preserves Django's private storage and authenticated avatar endpoint. A paid Render
persistent disk must be mounted at `/var/lib/aerolinea/private-media`; verify ownership/write
access for the image's non-root `app` user before use. Ephemeral local disk loses uploads on
redeploy. Do not mount this directory as public static media.

`postgresql` stores only sanitized profile images in the dedicated `PrivateProfileImage` binary
model. Existing validation, random filenames, owner-only endpoint and replacement cleanup remain.
There are no public URLs or User base64 fields. This is a small-scale academic trade-off: images
increase database size and backup traffic. It is not storage for unrelated or large documents.
Switching modes does not migrate existing image bytes; explicitly migrate files before switching
an existing installation, or retain the original mode. No automatic destructive conversion occurs.

## Acceptance and operations

After deployment, verify the actual Static Site external rewrites with a browser and preserved
network log: direct navigation/reload for every existing React route, API GET/POST/PATCH/DELETE,
CSRF acquisition before login and renewal after login/logout, session persistence and expiry,
private profile multipart upload/replacement/download, boarding-pass PDF download, email links,
non-JSON error behavior, and `Cache-Control: private, no-store` for API responses. Confirm Set-Cookie
reaches the browser under the frontend origin. Never mark these verified from local tests.

If Render rewrites fail to preserve methods, cookies, CSRF or uploads, deployment is blocked.
The approved fallback is a dedicated reverse proxy or integrated web service serving frontend
and API on one origin. Preserve session authentication and CSRF. Do not switch to JWT.

For local verification use a reverse proxy mapping `/api/` to Django and all other paths to
`frontend/dist`, with SPA fallback; the Vite development proxy remains available. Local checks
cannot prove Render edge behavior. Tests use mocked Brevo HTTP and isolated PostgreSQL only.

Before every redeploy, back up PostgreSQL and record deployed commit and migration state.
Deploy web/migrations before task processes, then frontend and acceptance smoke checks. Rolling
back code does not reverse schema/data migrations; prefer a compatible forward fix. Never reset
a database to repair a deployment. Coordinate incompatible migrations with a maintenance window.

From an authorized machine with network access and matching PostgreSQL tools:

```bash
pg_dump --format=custom --file=alas-backup.dump "$DATABASE_URL"
pg_restore --list alas-backup.dump
# Restore into a separate, empty recovery database first:
pg_restore --no-owner --no-acl --dbname="$RECOVERY_DATABASE_URL" alas-backup.dump
```

Encrypt backups and restrict access: they include private profiles, account data and tokens.
If external access must be enabled temporarily, restrict to the operator's IP and remove it
afterward. Verify restore and application behavior before a controlled recovery cutover.
Do not run `--clean` against the live database. Plan backups before free database expiration.

Free web services cold-start after inactivity suspension and have limited resources. Their
filesystem is ephemeral; persistent disks and scheduled tasks are paid. Free PostgreSQL has
storage/resource limits and expires; check the current dashboard retention/expiry date. Free
services restrict administrative access and SMTP egress; HTTPS Brevo avoids SMTP dependency.
The complete architecture is **not free**. Monitor Cron costs, database expiry and outbox backlog.

Common failures: missing/weak secret or invalid public links fail settings import; 400 responses
can indicate hosts/origins or provider validation; redirect loops indicate proxy trust mismatch;
403 login indicates CSRF/cookie forwarding; task readiness failures mean web migrations have not
finished; 401/403 Brevo needs key/sender correction; 429 needs rate-limit/backoff review; avatar
404 after redeploy means an ephemeral filesystem or an unplanned storage-mode switch.

References: [Render Blueprint specification](https://render.com/docs/blueprint-spec),
[Render free services](https://render.com/docs/free),
[Brevo transactional endpoint](https://developers.brevo.com/reference/send-transac-email).
