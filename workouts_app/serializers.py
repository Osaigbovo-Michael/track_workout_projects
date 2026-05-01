from rest_framework import serializers
from .models import Exercise, Workout, WorkoutLog
from django.conf import settings
from django.contrib.auth.models import User

class ExerciseSerializers(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    name = serializers.CharField(max_length=100)
    exercise_type = serializers.ChoiceField(choices=Exercise.EXERCISE_TYPES)
    
    def validate_name(self, value):
        INVALID_EXERCISE_NAMES = ['sitting', 'lying down']
        if value in INVALID_EXERCISE_NAMES:
            raise serializers.ValidationError('Exercise name is invalid')
        return value
    
    def create(self, validated_data):
        return Exercise.objects.create(**validated_data)
    
    def update(self, instance, validated_data):
        instance.name = validated_data.get('name', instance.name)
        instance.exercise_type = validated_data.get('exercise_type', instance.exercise_type)
        instance.save()
        return instance
    
class WorkoutSerializer(serializers.ModelSerializer):
    class Meta:
        model = Workout
        fields = '__all__'
        
class UserReadOnlySerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']
        
class WorkoutLogReadOnlySerializer(serializers.ModelSerializer):
    workout = WorkoutSerializer(read_only=True)
    exercise = ExerciseSerializers(read_only=True)
    user = UserReadOnlySerializer(read_only=True)
    
    class Meta:
        model = WorkoutLog
        fields =  [
            'id',
            'sets',
            'reps',
            'weight_kg',
            'time',
            # override the default
            'workout',
            'exercise',
            'user'
        ]
        depth=1
        
class WorkoutLogCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = WorkoutLog
        fields = [
            'id',
            'sets',
            'reps',
            'weight_kg',
            'time',
            # foreign key fields
            'workout',
            'exercise',
            'user'
        ]
        
    def validate(self, data):
        exercise = data.get('exercise')
        weight_kg = data.get('weight_kg')
        
         # skip this if a partial update (used for patch later on)
        if exercise is None or weight_kg is None:
            return data

        # we need to get the exercise from the database to check if it's a cardio exercise
        if exercise.exercise_type == "cardio" and weight_kg is not None:
            raise serializers.ValidationError("cardio exercises cannot have a weight")
        return data
    
    def validate_weight_kg(self, value):
        if value is not None and value < 0:
            raise serializers.ValidationError('Weight cannot be negative.')
        elif value is not None and value > 500:
            raise serializers.ValidationError('Weight cannot be more that 500kg.')
        return value