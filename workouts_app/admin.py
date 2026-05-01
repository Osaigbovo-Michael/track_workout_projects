from django.contrib import admin
from .models import Workout, WorkoutLog, Exercise

# Register your models here.

admin.site.register(Exercise)
admin.site.register(Workout)
admin.site.register(WorkoutLog)