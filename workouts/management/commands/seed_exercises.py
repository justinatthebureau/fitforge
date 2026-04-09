from django.core.management.base import BaseCommand
from workouts.models import Exercise
from workouts.exercise_data import EXERCISES


class Command(BaseCommand):
    help = "Seed the database with the exercise library"

    def handle(self, *args, **options):
        created, updated = 0, 0
        for data in EXERCISES:
            obj, was_created = Exercise.objects.update_or_create(
                name=data["name"],
                defaults={
                    "primary_muscle": data["primary_muscle"],
                    "secondary_muscles": data.get("secondary_muscles", []),
                    "description": data["description"],
                    "instructions": data["instructions"],
                    "duration_default": data.get("duration_default", 40),
                    "rest_after": data.get("rest_after", 15),
                    "difficulty": data.get("difficulty", "newbie"),
                    "equipment": data.get("equipment", "none"),
                },
            )
            if was_created:
                created += 1
            else:
                updated += 1

        self.stdout.write(
            self.style.SUCCESS(f"Done: {created} created, {updated} updated ({created + updated} total exercises)")
        )
