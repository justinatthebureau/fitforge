from django.db import models


class MuscleGroup(models.TextChoices):
    CORE = "core", "Core / Obliques"
    SHOULDERS = "shoulders", "Shoulders"
    CHEST = "chest", "Chest"
    BACK = "back", "Back"
    LEGS = "legs", "Legs / Glutes"
    ARMS = "arms", "Arms"
    FULL_BODY = "full_body", "Full Body"
    PELVIC = "pelvic", "Pelvic Floor"


class Difficulty(models.TextChoices):
    NEWBIE = "newbie", "Newbie"
    MEDIUM = "medium", "Medium"
    HARD = "hard", "Hard"


class Exercise(models.Model):
    name = models.CharField(max_length=120, unique=True)
    primary_muscle = models.CharField(max_length=30, choices=MuscleGroup.choices)
    secondary_muscles = models.JSONField(default=list)
    description = models.TextField()
    instructions = models.JSONField(default=list, help_text="List of step strings")
    duration_default = models.PositiveSmallIntegerField(default=40, help_text="seconds")
    rest_after = models.PositiveSmallIntegerField(default=15, help_text="seconds")
    difficulty = models.CharField(max_length=10, choices=Difficulty.choices, default=Difficulty.NEWBIE)
    equipment = models.CharField(max_length=60, default="none")
    image_url = models.URLField(blank=True, default="")

    class Meta:
        ordering = ["primary_muscle", "name"]

    def __str__(self):
        return self.name


class WorkoutPlan(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    duration_minutes = models.PositiveSmallIntegerField()
    target_areas = models.JSONField(default=list, help_text="list of MuscleGroup values")
    days_per_week = models.PositiveSmallIntegerField(default=4)
    sessions = models.JSONField(default=list, help_text="list of session dicts")
    # sessions structure: [{day, focus, exercises: [{exercise_id, duration, rest}]}]

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Plan {self.id} — {self.duration_minutes}min @ {self.created_at:%Y-%m-%d}"


class WorkoutSession(models.Model):
    plan = models.ForeignKey(WorkoutPlan, on_delete=models.CASCADE, related_name="workout_sessions")
    session_index = models.PositiveSmallIntegerField()
    day_label = models.CharField(max_length=30)
    focus = models.CharField(max_length=80)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["session_index"]

    def __str__(self):
        return f"{self.day_label}: {self.focus}"
