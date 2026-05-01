from .views import ExerciseAPIView, WorkoutViewSets, WorkoutLogAPIView
from rest_framework.routers import DefaultRouter
from django.urls import path, include
from rest_framework.authtoken.views import obtain_auth_token

router = DefaultRouter()

router.register(r'workouts', WorkoutViewSets)

urlpatterns = [
    path('exercises/', ExerciseAPIView.as_view(), name='exercise-list'),
    path('exercises/<int:id>/', ExerciseAPIView.as_view(), name='exercise-details'),
    path('token-auth/', obtain_auth_token, name='api_token_auth'),
    path('workout-logs/', WorkoutLogAPIView.as_view(), name='workout-log-api'),
    path('workout-logs/<int:id>/', WorkoutLogAPIView.as_view(), name='workout-log-detail'),
] + router.urls