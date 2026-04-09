from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("plan/create/", views.create_plan, name="create_plan"),
    path("plan/<int:plan_id>/", views.plan_detail, name="plan_detail"),
    path("plan/<int:plan_id>/session/<int:session_index>/", views.workout_session, name="workout_session"),
    path("plan/<int:plan_id>/session/<int:session_index>/complete/", views.complete_session, name="complete_session"),
    path("exercises/", views.exercise_library, name="exercise_library"),
]
