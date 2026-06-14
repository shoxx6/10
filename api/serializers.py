from rest_framework import serializers
from .models import Exercise, WrongActionBook, TrainingLog, TrainingLogItem
from django.contrib.auth.models import User

# 1. 用户序列化器（基础信息）
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']

# 2. 动作库序列化器
class ExerciseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Exercise
        fields = ['id', 'name', 'description', 'category', 'key_points', 'standard_image', 'video']

# 3. 错题本序列化器（核心）
class WrongActionBookSerializer(serializers.ModelSerializer):
    # 这里有个进阶写法：嵌套显示动作详情，而不只是显示一个 ID
    exercise_detail = ExerciseSerializer(source='exercise', read_only=True)

    class Meta:
        model = WrongActionBook
        fields = [
            'id', 'user', 'exercise', 'exercise_detail', 
            'user_note', 'error_category', 'mastery_status',
            'error_count', 'review_count', 'success_streak',
            'priority_remind', 'last_reviewed_at', 'added_at'
        ]


class TrainingLogItemSerializer(serializers.ModelSerializer):
    exercise_detail = ExerciseSerializer(source='exercise', read_only=True)

    class Meta:
        model = TrainingLogItem
        fields = [
            'id', 'exercise', 'exercise_detail', 'exercise_key',
            'exercise_name', 'focus_label', 'sets', 'reps', 'rest',
            'completed_at',
        ]


class TrainingLogSerializer(serializers.ModelSerializer):
    items = TrainingLogItemSerializer(many=True, read_only=True)

    class Meta:
        model = TrainingLog
        fields = [
            'id', 'date', 'weekday', 'title', 'note', 'plan_goal',
            'plan_frequency', 'total_count', 'completed_count',
            'created_at', 'updated_at', 'items',
        ]
