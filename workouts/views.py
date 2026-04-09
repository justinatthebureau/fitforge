import json
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.utils import timezone

from .models import Exercise, WorkoutPlan, MuscleGroup
from .planner import generate_plan


def home(request):
    recent_plans = WorkoutPlan.objects.prefetch_related("workout_sessions")[:5]
    muscle_choices = MuscleGroup.choices
    return render(request, "workouts/home.html", {
        "recent_plans": recent_plans,
        "muscle_choices": muscle_choices,
        "duration_options": [5, 10, 15, 20, 30, 45, 60],
        "days_options": [3, 4, 5],
    })


@require_POST
def create_plan(request):
    duration = int(request.POST.get("duration_minutes", 20))
    days = int(request.POST.get("days_per_week", 4))
    targets = request.POST.getlist("target_areas")

    sessions = generate_plan(duration, targets, days)

    plan = WorkoutPlan.objects.create(
        duration_minutes=duration,
        target_areas=targets,
        days_per_week=days,
        sessions=sessions,
    )
    return redirect("plan_detail", plan_id=plan.id)


def plan_detail(request, plan_id):
    plan = get_object_or_404(WorkoutPlan, id=plan_id)
    return render(request, "workouts/plan_detail.html", {"plan": plan})


def workout_session(request, plan_id, session_index):
    plan = get_object_or_404(WorkoutPlan, id=plan_id)
    try:
        session = plan.sessions[session_index]
    except IndexError:
        return redirect("plan_detail", plan_id=plan_id)

    exercise_ids = [e["exercise_id"] for e in session["exercises"]]
    exercise_map = {ex.id: ex for ex in Exercise.objects.filter(id__in=exercise_ids)}

    enriched = []
    for item in session["exercises"]:
        ex = exercise_map.get(item["exercise_id"])
        if ex:
            enriched.append({
                "id": ex.id,
                "name": ex.name,
                "description": ex.description,
                "instructions": ex.instructions,
                "duration": item["duration"],
                "rest": item["rest"],
                "primary_muscle": ex.get_primary_muscle_display(),
                "equipment": ex.equipment,
            })

    return render(request, "workouts/workout_session.html", {
        "plan": plan,
        "session": session,
        "session_index": session_index,
        "exercises_json": json.dumps(enriched),
        "exercises": enriched,
    })


@require_POST
def complete_session(request, plan_id, session_index):
    plan = get_object_or_404(WorkoutPlan, id=plan_id)
    ws, _ = plan.workout_sessions.get_or_create(
        session_index=session_index,
        defaults={
            "day_label": plan.sessions[session_index].get("day", ""),
            "focus": plan.sessions[session_index].get("focus", ""),
        }
    )
    ws.completed_at = timezone.now()
    ws.save()
    return redirect("plan_detail", plan_id=plan_id)


def exercise_library(request):
    exercises = Exercise.objects.all()
    muscle_filter = request.GET.get("muscle", "")
    if muscle_filter:
        exercises = exercises.filter(primary_muscle=muscle_filter)
    return render(request, "workouts/exercise_library.html", {
        "exercises": exercises,
        "muscle_choices": MuscleGroup.choices,
        "current_filter": muscle_filter,
    })
