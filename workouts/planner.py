"""
Workout plan generator — uses Claude AI to build a personalized weekly plan.
Falls back to rule-based planner if no API key is configured.
"""

import json
import os
import random
from .models import Exercise, MuscleGroup


def generate_plan(duration_minutes: int, target_areas: list[str], days_per_week: int = 4) -> list[dict]:
    """
    Returns a list of session dicts:
    [
      {
        "day": "Monday",
        "focus": "Shoulders & Core",
        "exercises": [
          {"exercise_id": 42, "name": "...", "duration": 40, "rest": 15}
        ]
      },
      ...
    ]
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if api_key:
        try:
            return _ai_plan(duration_minutes, target_areas, days_per_week, api_key)
        except Exception:
            pass
    return _rule_based_plan(duration_minutes, target_areas, days_per_week)


# ── AI planner ────────────────────────────────────────────────────────────────

def _ai_plan(duration_minutes, target_areas, days_per_week, api_key):
    import anthropic

    exercises = list(Exercise.objects.values("id", "name", "primary_muscle", "secondary_muscles", "duration_default", "difficulty"))

    prompt = f"""You are a personal trainer building a {days_per_week}-day/week workout plan.

User goals:
- Session length: {duration_minutes} minutes each
- Priority areas: {', '.join(target_areas)} (these should get MORE volume)
- Full body balance required across the week

Available exercises (JSON):
{json.dumps(exercises, indent=2)}

Rules:
- Each session: a warm-up block (2-3 exercises), main block, cool-down block (2-3 stretches)
- Total exercise time per session ≈ {duration_minutes} minutes (each exercise has duration + ~15s rest)
- Prioritize the target areas but hit ALL muscle groups across the week
- Vary exercises across days — don't repeat the same exercise more than twice/week
- Use ONLY exercise IDs from the provided list

Return ONLY valid JSON in this exact format, no commentary:
[
  {{
    "day": "Monday",
    "focus": "Short focus label (e.g. Shoulders & Core)",
    "exercises": [
      {{"exercise_id": 1, "name": "...", "duration": 40, "rest": 15}}
    ]
  }}
]"""

    client = anthropic.Anthropic(api_key=api_key)
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        messages=[{"role": "user", "content": prompt}],
    )
    text = response.content[0].text.strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    return json.loads(text.strip())


# ── Rule-based planner ────────────────────────────────────────────────────────

DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

MUSCLE_FOCUS_PLANS = {
    4: [
        {"focus_muscles": ["shoulders", "core"], "label": "Shoulders & Core"},
        {"focus_muscles": ["legs", "full_body"], "label": "Lower Body & Cardio"},
        {"focus_muscles": ["chest", "back"], "label": "Chest & Back"},
        {"focus_muscles": ["core", "full_body"], "label": "Core & Full Body"},
    ],
    3: [
        {"focus_muscles": ["shoulders", "core"], "label": "Shoulders & Core"},
        {"focus_muscles": ["legs", "chest"], "label": "Lower Body & Push"},
        {"focus_muscles": ["back", "core", "full_body"], "label": "Back & Full Body"},
    ],
    5: [
        {"focus_muscles": ["shoulders", "core"], "label": "Shoulders & Core"},
        {"focus_muscles": ["legs"], "label": "Leg Day"},
        {"focus_muscles": ["chest", "arms"], "label": "Push Day"},
        {"focus_muscles": ["back", "shoulders"], "label": "Pull & Shoulders"},
        {"focus_muscles": ["core", "full_body"], "label": "Core & Cardio"},
    ],
}


def _rule_based_plan(duration_minutes: int, target_areas: list[str], days_per_week: int) -> list[dict]:
    exercises_by_muscle: dict[str, list[Exercise]] = {}
    for ex in Exercise.objects.all():
        exercises_by_muscle.setdefault(ex.primary_muscle, []).append(ex)

    # Boost target areas — duplicate their exercise lists so they're picked more often
    for area in target_areas:
        if area in exercises_by_muscle:
            exercises_by_muscle[area] = exercises_by_muscle[area] * 2

    day_templates = MUSCLE_FOCUS_PLANS.get(days_per_week, MUSCLE_FOCUS_PLANS[4])
    # Further boost sessions that already target our priority areas
    weighted_templates = []
    for t in day_templates:
        weight = 1 + sum(1 for m in t["focus_muscles"] if m in target_areas)
        weighted_templates.extend([t] * weight)

    sessions = []
    used_exercises: set[int] = set()

    for i in range(days_per_week):
        template = day_templates[i % len(day_templates)]
        focus_muscles = template["focus_muscles"]
        label = template["label"]

        # Calculate how many exercises fit in duration
        avg_exercise_seconds = 45 + 15  # duration + rest
        total_exercises = max(8, (duration_minutes * 60) // avg_exercise_seconds)
        warm_up_count = 3
        cool_down_count = 3
        main_count = total_exercises - warm_up_count - cool_down_count

        # Pick warm-up: cardio/full_body exercises
        warm_up = _pick_exercises(exercises_by_muscle, ["full_body"], warm_up_count, used_exercises)
        # Pick main: focus muscles + target areas
        main_muscles = list(set(focus_muscles + target_areas))
        main = _pick_exercises(exercises_by_muscle, main_muscles, main_count, used_exercises)
        # Pick cool-down: stretches from back/legs
        cool_down = _pick_exercises(exercises_by_muscle, ["back", "legs"], cool_down_count, set())

        exercise_list = []
        for ex in warm_up + main + cool_down:
            if ex.id in used_exercises:
                continue
            # always add left/right variants together
            if 'left' in ex.name.lower() or 'right' in ex.name.lower():
                pair_name = ex.name.lower().replace('left', '').replace('right', '').strip()
                pair_ex = next((e for e in exercises_by_muscle.get(ex.primary_muscle, []) if e.name.lower().replace('left', '').replace('right', '').strip() == pair_name and e.id != ex.id), None)
                if pair_ex and pair_ex.id not in used_exercises:
                    exercise_list.append({
                        "exercise_id": pair_ex.id,
                        "name": pair_ex.name,
                        "duration": pair_ex.duration_default,
                        "rest": 15,
                    })
                    used_exercises.add(pair_ex.id)
            exercise_list.append({
                "exercise_id": ex.id,
                "name": ex.name,
                "duration": ex.duration_default,
                "rest": 15,
            })
            used_exercises.add(ex.id)

        sessions.append({
            "day": DAYS[i],
            "focus": label,
            "exercises": exercise_list,
        })

    return sessions


def _pick_exercises(
    exercises_by_muscle: dict,
    muscles: list[str],
    count: int,
    used: set[int],
) -> list[Exercise]:
    candidates = []
    for m in muscles:
        candidates.extend(exercises_by_muscle.get(m, []))

    # Prefer unused
    unused = [e for e in candidates if e.id not in used]
    pool = unused if len(unused) >= count else candidates

    # Deduplicate by id
    seen = set()
    deduped = []
    for e in pool:
        if e.id not in seen:
            seen.add(e.id)
            deduped.append(e)

    random.shuffle(deduped)
    return deduped[:count]
