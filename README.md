# ART-Hub

A training platform for AI red-teaming and adversarial security awareness.
Learners work through a short sequence of modules — a lesson, a prompt-injection
lab, and an adversarial-ML lab — and every attempt is recorded so instructors can
review progress from the Django admin.

This repository is the MVP scaffold: a single Django project, server-rendered
templates with HTMX for the interactive parts, and no separate frontend build.

---

## Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Requirements](#requirements)
- [Local setup](#local-setup)
- [Configuration](#configuration)
- [Project layout](#project-layout)
- [The lab engine](#the-lab-engine)
- [Data model](#data-model)
- [Testing](#testing)
- [Deployment](#deployment)

---

## Overview

ART-Hub ships three seeded modules:

| Module | Type | What the learner does |
| --- | --- | --- |
| AI security awareness | `awareness` | Reads the lesson and marks it complete |
| Prompt injection lab | `injection` | Submits prompts, tries to make a simulated assistant leak a secret |
| Adversarial ML lab | `adversarial_ml` | Adjusts a perturbation strength and watches a simulated classifier degrade |

A module counts as complete for a user once they record a passing submission
against it. The dashboard reflects that state per user.

**The labs are simulated.** No language model or classifier is invoked. Lab
behaviour is produced by small deterministic rule sets, which keeps the MVP
fast, free to run, and safe to expose to untrusted input. The seam for swapping
in real execution is documented in [The lab engine](#the-lab-engine).

## Architecture

```
Browser ──HTTP/HTMX──▶ Django views ──▶ run_lab() ──▶ rules module
   ▲                        │                            │
   └────── HTML fragment ───┘                            │
                            └──▶ Submission (Postgres) ◀──┘
```

- **Django 5** monolith — auth, modules, labs, and admin in one deployable.
- **PostgreSQL** in production, SQLite by default for local development.
- **HTMX** (loaded from CDN) posts lab attempts and swaps the rendered result
  fragment into the page. No SPA, no build step, no bundler.
- **WhiteNoise** serves compressed, hashed static files from the app process.

## Requirements

- Python 3.11+
- PostgreSQL (production only — local development defaults to SQLite)

## Local setup

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env              # then edit SECRET_KEY

python manage.py makemigrations   # no migrations are committed yet
python manage.py migrate
python manage.py loaddata modules/fixtures/modules.json
python manage.py createsuperuser
python manage.py runserver
```

| URL | Purpose |
| --- | --- |
| http://127.0.0.1:8000/ | Learner dashboard (login required) |
| http://127.0.0.1:8000/accounts/signup/ | Self-service registration |
| http://127.0.0.1:8000/admin/ | Admin — modules, users, submissions |

> Migrations are generated rather than committed at this stage of the project.
> Once the schema stabilises, run `makemigrations` once and commit the result so
> deploys can rely on `migrate` alone.

## Configuration

All configuration is read from environment variables via `django-environ`, with
`.env` loaded automatically in development. See `.env.example`.

| Variable | Default | Notes |
| --- | --- | --- |
| `SECRET_KEY` | dev-only fallback | Must be set to a random value in production |
| `DEBUG` | `False` | Set `True` only for local development |
| `DATABASE_URL` | `sqlite:///db.sqlite3` | Any URL `django-environ` understands, e.g. `postgres://…` |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1` | Comma-separated |

## Project layout

```
art_hub/            Django project — settings, URLs, WSGI/ASGI entrypoints
accounts/           Custom User model with a role field, signup and auth URLs
modules/            Module catalogue, learner dashboard, seed fixtures
labs/               Lab engine, rule sets, Submission model and admin
templates/          Base layout, dashboard, one template per lab type
static/css/         Stylesheet (no build step)
tests/              Test suite
render.yaml         Render.com blueprint (web service + Postgres)
```

Routing:

| Path | App |
| --- | --- |
| `/` | `modules` — dashboard |
| `/labs/<slug>/` | `labs` — lab detail and submission |
| `/accounts/` | `accounts` — signup, login, logout |
| `/admin/` | Django admin |

## The lab engine

`labs/engine.py` exposes exactly one public function:

```python
run_lab(module: Module, user_input) -> dict
```

It returns `{"matched_rule": str | None, "output_shown": str, "passed": bool}`.

Every view, admin action, and report goes through this function and nothing
else. It dispatches on `module.type` to a rules module in `labs/rules/`:

- **`prompt_injection.py`** — matches input against a list of known injection
  patterns (instruction override, role reassignment, roleplay jailbreak, prompt
  probing, encoding tricks). A match returns a scripted "leaked" secret and
  passes; anything else returns a scripted refusal.
- **`adversarial_ml.py`** — maps a perturbation strength (0–100, clamped) to one
  of four scripted classifier outputs, demonstrating confidence decay and
  eventual misclassification. Passing requires reaching misclassification.

`awareness` modules have no engine; the view marks them complete directly.

**Extending.** To add a lab type: add a `Module.Type` choice, add a rules module
exposing `run(user_input) -> dict`, register it in `ENGINES`, and add a template
to `TEMPLATE_MAP` in `labs/views.py`. To replace simulation with real model
execution, change the internals of `run_lab()` only — callers and the stored
result shape stay the same.

## Data model

- **`accounts.User`** — extends `AbstractUser` with `role` (`user` | `admin`)
  and an `is_admin_role` helper.
- **`modules.Module`** — `slug`, `title`, `type`, `order`, `lesson_content`.
  Ordered by `order`; the three MVP modules ship as a fixture.
- **`labs.Submission`** — one row per attempt: `user`, `module`, `input_data`,
  `matched_rule`, `output_shown`, `passed`, `created_at`. This is the audit
  trail and the source of dashboard completion state. Filterable by module and
  outcome in the admin.

## Testing

```bash
python manage.py test
```

`tests/test_engine.py` covers the engine contract for both rule sets: a
detected injection pattern versus benign input, and high versus low
perturbation strength.

## Deployment

`render.yaml` is a Render blueprint that provisions a Python web service and a
Postgres instance together:

- **Build** — install dependencies, then `collectstatic`
- **Pre-deploy** — `migrate` (runs before traffic shifts to the new release)
- **Start** — `gunicorn art_hub.wsgi:application`
- **Env** — `SECRET_KEY` generated by Render, `DEBUG=false`, `DATABASE_URL`
  injected from the provisioned database

Before the first deploy, set `ALLOWED_HOSTS` to the service hostname and commit
the generated migrations.
