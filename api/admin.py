from django.contrib import admin
from .models import Exercise, WrongActionBook

# 必须确保这里的类名 ExerciseAdmin 唯一，且 fields 里的字段名和 models.py 完全一致
@admin.register(Exercise)
class ExerciseAdmin(admin.ModelAdmin):
    # 列表页显示
    list_display = ('name', 'category')
    
    # 表单页显示（请仔细核对每个单词）
    fields = (
        'name', 
        'description', 
        'category', 
        'key_points', 
        'standard_image', 
        'video'
    )

@admin.register(WrongActionBook)
class WrongActionBookAdmin(admin.ModelAdmin):
    list_display = ('user', 'exercise', 'added_at')