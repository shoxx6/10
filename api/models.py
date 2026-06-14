from django.db import models
from django.contrib.auth.models import User

# 1. 标准动作库
class Exercise(models.Model):
    CATEGORY_CHOICES = [
        ('chest', '胸部'),
        ('back', '背部'),
        ('shoulders', '肩部'),
        ('arms', '手臂'),
        ('abs', '腹部'),
        ('legs', '腿部'),
    ]

    # 动作基本信息
    name = models.CharField(max_length=100, verbose_name="动作名称")
    description = models.TextField(verbose_name="动作详情")
    
    # 删掉了 level，保留要点
    key_points = models.TextField(verbose_name="易错点标注") 

    # 分类字段
    category = models.CharField(
        max_length=20, 
        choices=CATEGORY_CHOICES, 
        default='chest', 
        verbose_name="部位分类"
    )

    # 媒体文件字段
    standard_image = models.ImageField(upload_to='exercises/', blank=True, null=True, verbose_name="标准关键帧图示")
    video = models.FileField(upload_to='exercise_videos/', null=True, blank=True, verbose_name="标准动作视频")

    def __str__(self):
        return self.name

# 2. 错题本
class WrongActionBook(models.Model):
    ERROR_CATEGORY_CHOICES = [
        ('form', '姿势不稳定'),
        ('muscle', '发力感差'),
        ('joint', '关节不舒服'),
        ('weight', '重量过大'),
        ('path', '动作轨迹错误'),
        ('breathing', '呼吸节奏错误'),
    ]
    STATUS_CHOICES = [
        ('unfixed', '未掌握'),
        ('practicing', '练习中'),
        ('mastered', '已掌握'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    exercise = models.ForeignKey(Exercise, on_delete=models.CASCADE)
    user_note = models.TextField(blank=True, verbose_name="我的错误笔记")
    error_category = models.CharField(
        max_length=24,
        choices=ERROR_CATEGORY_CHOICES,
        default='form',
        verbose_name="错误原因"
    )
    mastery_status = models.CharField(
        max_length=24,
        choices=STATUS_CHOICES,
        default='unfixed',
        verbose_name="掌握状态"
    )
    error_count = models.PositiveIntegerField(default=1, verbose_name="错误次数")
    review_count = models.PositiveIntegerField(default=0, verbose_name="复盘次数")
    success_streak = models.PositiveIntegerField(default=0, verbose_name="连续纠正次数")
    priority_remind = models.BooleanField(default=True, verbose_name="下次练习优先提醒")
    added_at = models.DateTimeField(auto_now_add=True)
    last_reviewed_at = models.DateTimeField(null=True, blank=True, verbose_name="最近复盘时间")

    class Meta:
        unique_together = ('user', 'exercise')


class TrainingLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField(verbose_name="训练日期")
    weekday = models.CharField(max_length=20, blank=True, verbose_name="星期")
    title = models.CharField(max_length=120, blank=True, verbose_name="训练标题")
    note = models.TextField(blank=True, verbose_name="训练备注")
    plan_goal = models.CharField(max_length=40, blank=True, verbose_name="计划目标")
    plan_frequency = models.PositiveIntegerField(default=0, verbose_name="每周频率")
    total_count = models.PositiveIntegerField(default=0, verbose_name="计划动作数")
    completed_count = models.PositiveIntegerField(default=0, verbose_name="完成动作数")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'date')
        ordering = ['-date']

    def __str__(self):
        return f"{self.user} {self.date} {self.title}"


class TrainingLogItem(models.Model):
    log = models.ForeignKey(TrainingLog, related_name='items', on_delete=models.CASCADE)
    exercise = models.ForeignKey(Exercise, on_delete=models.SET_NULL, null=True, blank=True)
    exercise_key = models.CharField(max_length=160, verbose_name="前端动作键")
    exercise_name = models.CharField(max_length=160, verbose_name="动作名称快照")
    focus_label = models.CharField(max_length=80, blank=True, verbose_name="目标肌群")
    sets = models.PositiveIntegerField(default=0, verbose_name="组数")
    reps = models.CharField(max_length=40, blank=True, verbose_name="次数")
    rest = models.CharField(max_length=80, blank=True, verbose_name="休息")
    completed_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('log', 'exercise_key')
        ordering = ['completed_at']

    def __str__(self):
        return self.exercise_name
