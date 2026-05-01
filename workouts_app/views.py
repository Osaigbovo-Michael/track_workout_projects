from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from .permissions import IsOwnerOfResourceOrReadonly
from rest_framework import viewsets
from django.shortcuts import get_object_or_404

from .serializers import ExerciseSerializers, WorkoutSerializer, WorkoutLogReadOnlySerializer, WorkoutLogCreateUpdateSerializer
from .models import Exercise, Workout, WorkoutLog

# Create your views here.

class ExerciseAPIView(APIView):
    queryset = Exercise.objects.all()
    permission_classes = [AllowAny]
    
    def get(self, request, id=None):
        if id:
            exercise = get_object_or_404(Exercise, id=id)
            serializer = ExerciseSerializers(exercise)
            return Response(serializer.data)
            # list view
        
        exercises = Exercise.objects.all()
        serializer = ExerciseSerializers(exercises, many=True)
        return Response(serializer.data)
    
    def post(self, request):
        serializer = ExerciseSerializers(data=request.data)
        if serializer.is_valid():
            exercise = serializer.save()
            return Response(ExerciseSerializers(exercise).data, status=201)
        return Response(serializer.errors, status=400)
    
    def update(self, request, id, partial=False):
        exercise = get_object_or_404(Exercise, id=id)
        serializer = ExerciseSerializers(exercise, data=request.data, partial=partial)
        if serializer.is_valid():
            exercise = serializer.save()
            return Response(ExerciseSerializers(exercise).data)
        return Response(serializer.errors, status=400)
    
    def put(self, request, id=None):
        # if id is None:
        #     return Response({"error": "ID is required for PUT requests"}, status=400)
        return self.update(request, id, partial=False)
    
    def patch(self, request, id=None):
        # if id is None:
        #     return Response({"error": "ID is required for PATCH requests"}, status=400)
        return self.update(request, id, partial=True)
    
    def delete(self, request, id):
        exercise = get_object_or_404(Exercise, id=id)
        exercise.delete()
        return Response(status=204)
    
class WorkoutViewSets(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticated]
    queryset = Workout.objects.all()
    serializer_class = WorkoutSerializer
    
    
class WorkoutLogAPIView(APIView):
    permission_classes = [IsOwnerOfResourceOrReadonly]
    def get_serializer_class(self):
        if self.request.method in ['POST', 'PUT', 'PATCH']:
            return WorkoutLogCreateUpdateSerializer
        return WorkoutLogReadOnlySerializer
    
    def get_queryset(self):
        return WorkoutLog.objects.filter(user=self.request.user)
    
    def get(self, request, id=None):
        if id:
            workout_log = get_object_or_404(WorkoutLog, id=id)
            serializer = self.get_serializer_class()(workout_log)
            return Response(serializer.data)
        workout_log = WorkoutLog.objects.all()
        serializer = self.get_serializer_class()(workout_log, many=True)
        return Response(serializer.data)
    
    def post(self, request):
        # get the serializer class based on the request method
        serializer = self.get_serializer_class()(data=request.data)
        if serializer.is_valid():
            workout_log = serializer.save(user=request.user)
            # return the workout log with the read only serializer to 
            # include the workout and exercise information in the response
            return Response(WorkoutLogReadOnlySerializer(workout_log).data, status=201)
        return Response(serializer.errors, status=400)
    
    def update(self, request, id, partial=False):
        workout_log = get_object_or_404(WorkoutLog, id=id)
        self.check_object_permissions(request, workout_log)
        serializer = self.get_serializer_class()(workout_log, data=request.data, partial=partial)
        if serializer.is_valid():
            workout_log = serializer.save(user=request.user)
            return Response(WorkoutLogReadOnlySerializer(workout_log).data)
        return Response(serializer.errors, status=400)
    
    def put(self, request, id):
        return self.update(request, id, partial=False)
    
    def patch(self, request, id):
        return self.update(request, id, partial=True)