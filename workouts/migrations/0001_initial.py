from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name="Exercise",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=120, unique=True)),
                ("primary_muscle", models.CharField(
                    choices=[
                        ("core", "Core / Obliques"),
                        ("shoulders", "Shoulders"),
                        ("chest", "Chest"),
                        ("back", "Back"),
                        ("legs", "Legs / Glutes"),
                        ("arms", "Arms"),
                        ("full_body", "Full Body"),
                        ("pelvic", "Pelvic Floor"),
                    ],
                    max_length=30,
                )),
                ("secondary_muscles", models.JSONField(default=list)),
                ("description", models.TextField()),
                ("instructions", models.JSONField(default=list)),
                ("duration_default", models.PositiveSmallIntegerField(default=40)),
                ("rest_after", models.PositiveSmallIntegerField(default=15)),
                ("difficulty", models.CharField(
                    choices=[("newbie", "Newbie"), ("medium", "Medium"), ("hard", "Hard")],
                    default="newbie",
                    max_length=10,
                )),
                ("equipment", models.CharField(default="none", max_length=60)),
                ("image_url", models.URLField(blank=True, default="")),
            ],
            options={"ordering": ["primary_muscle", "name"]},
        ),
        migrations.CreateModel(
            name="WorkoutPlan",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("duration_minutes", models.PositiveSmallIntegerField()),
                ("target_areas", models.JSONField(default=list)),
                ("days_per_week", models.PositiveSmallIntegerField(default=4)),
                ("sessions", models.JSONField(default=list)),
            ],
            options={"ordering": ["-created_at"]},
        ),
        migrations.CreateModel(
            name="WorkoutSession",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("session_index", models.PositiveSmallIntegerField()),
                ("day_label", models.CharField(max_length=30)),
                ("focus", models.CharField(max_length=80)),
                ("completed_at", models.DateTimeField(blank=True, null=True)),
                (
                    "plan",
                    models.ForeignKey(
                        on_delete=models.deletion.CASCADE,
                        related_name="workout_sessions",
                        to="workouts.workoutplan",
                    ),
                ),
            ],
            options={"ordering": ["session_index"]},
        ),
    ]
