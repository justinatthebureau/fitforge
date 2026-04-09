# FitForge 🏋️

A self-hosted BetterMe-style workout app. Set your duration, pick your targets, get a full-body weekly plan with a guided timer-based workout UI.

## Quick Start

```bash
# 1. Clone / place in your homelab directory
# 2. (Optional) Add Anthropic API key for AI-generated plans
# 3. Run it

docker compose up --build
```

Open → http://localhost:8000

That's it. The entrypoint auto-runs migrations, seeds exercises, and starts the server.

## Features

- **Plan builder** — choose session length (15–45 min), days/week (3–5), and target muscle groups
- **Smart planner** — AI-powered via Claude API (falls back to rule-based if no key)
- **Weekly schedule** — see all sessions at a glance, click to start any day
- **Guided workout** — exercise name, description, step-by-step instructions, countdown timer
- **Timer state machine** — Get Ready → Exercise → Rest → next exercise, with skip and pause
- **Exercise library** — all 50+ exercises filterable by muscle group
- **Session completion tracking**

## AI-powered plans (optional)

Add your Anthropic API key to `docker-compose.yml`:

```yaml
environment:
  - ANTHROPIC_API_KEY=sk-ant-...
```

Without it, the rule-based planner still builds solid plans.

## Architecture

```
fitforge/
├── fitforge/          Django project (settings, urls, wsgi)
├── workouts/
│   ├── models.py      Exercise, WorkoutPlan, WorkoutSession
│   ├── views.py       Home, plan builder, session UI, library
│   ├── planner.py     AI + rule-based plan generator
│   ├── exercise_data.py  50+ exercises with instructions
│   └── management/commands/seed_exercises.py
├── templates/workouts/
│   ├── home.html      Plan builder UI
│   ├── plan_detail.html  Weekly schedule
│   ├── workout_session.html  Active workout + JS timer
│   └── exercise_library.html
└── static/css/app.css  Dark industrial theme
```

# Running with docker
```
docker exec -it <container id> bash
python manage.py migrate
python manage.py seed_exercises
```

## Development (without Docker)

```bash
uv sync
createdb fitforge
python manage.py migrate
python manage.py seed_exercises
python manage.py runserver
```

## Your goals → what the planner does

- **Love handles** → core/obliques get extra sessions + exercises (Side Plank, Heel Taps, Scissor Kicks, Dynamic Side Bends, Side Crunch)
- **Broader shoulders** → shoulder sessions + Prone W/T/I Raises, Arm Circles, Scapular Push-Ups every week
- **Full body** → every muscle group hit across the week, no session is all-one-muscle
