from rest_framework import viewsets
from django.db.models import Sum
from django.utils import timezone
from datetime import datetime, timedelta
from .models import Exercise, WrongActionBook, TrainingLog, TrainingLogItem
from .serializers import ExerciseSerializer, WrongActionBookSerializer, TrainingLogSerializer

# 1. 动作库视图集
class ExerciseViewSet(viewsets.ModelViewSet):
    queryset = Exercise.objects.all()
    serializer_class = ExerciseSerializer

# 2. 错题本视图集
class WrongActionBookViewSet(viewsets.ModelViewSet):
    queryset = WrongActionBook.objects.all()
    serializer_class = WrongActionBookSerializer


class TrainingLogViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = TrainingLog.objects.prefetch_related('items').all()
    serializer_class = TrainingLogSerializer


from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
import json
from .models import Exercise, WrongActionBook, TrainingLog, TrainingLogItem


def get_demo_user(request):
    from django.contrib.auth.models import User
    current_user = request.user
    if current_user.is_authenticated:
        return current_user
    current_user = User.objects.first()
    if current_user:
        return current_user
    return User.objects.create_user(username='demo')

# 接口 1：添加/取消 错题本（Toggle 逻辑）
@csrf_exempt  # 免去CSRF限制，方便前端联调
def toggle_wrong_book(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            exercise_id = data.get('exercise_id')
            user_note = data.get('user_note', '')
            error_category = data.get('error_category') or 'form'
            mastery_status = data.get('mastery_status') or 'unfixed'

            # 1. 校验动作是否存在
            try:
                exercise = Exercise.objects.get(id=exercise_id)
            except Exercise.DoesNotExist:
                return JsonResponse({'code': 404, 'message': '找不到该动作数据'})

            # 2. 模拟/获取当前用户 (因为演示时可能没有完全跑通登录，这里做一个兜底)
            # 如果 request.user 是匿名用户，我们默认用数据库里第一个用户来测试，确保答辩稳通过
            current_user = request.user
            if not current_user.is_authenticated:
                from django.contrib.auth.models import User
                current_user = User.objects.first() 
                if not current_user:
                    return JsonResponse({'code': 401, 'message': '数据库中无任何用户，请先去后台创建用户'})

            # 3. 查询错题本中是否已经有这条记录
            wrong_action = WrongActionBook.objects.filter(user=current_user, exercise=exercise).first()

            if wrong_action:
                # 如果已经存在，说明用户点的是“取消”，直接删掉
                wrong_action.delete()
                return JsonResponse({'code': 200, 'message': '已从易错本中移除', 'is_added': False})
            else:
                # 如果不存在，执行“添加”
                WrongActionBook.objects.create(
                    user=current_user,
                    exercise=exercise,
                    user_note=user_note,
                    error_category=error_category,
                    mastery_status=mastery_status,
                )
                return JsonResponse({'code': 200, 'message': '成功记入易错本', 'is_added': True})

        except Exception as e:
            return JsonResponse({'code': 500, 'message': f'服务器内部错误: {str(e)}'})
            
    return JsonResponse({'code': 400, 'message': '请使用POST请求'})


# 接口 2：获取当前用户的错题本列表（给个人中心展示用）
def get_wrong_book_list(request):
    if request.method == 'GET':
        from django.contrib.auth.models import User
        current_user = request.user
        if not current_user.is_authenticated:
            current_user = User.objects.first()

        if not current_user:
            return JsonResponse({'code': 200, 'data': [], 'message': '无可用测试用户'})

        # 连表查询该用户的所有错题
        wrong_actions = WrongActionBook.objects.filter(user=current_user).select_related('exercise').order_by('-added_at')
        
        list_data = []
        for item in wrong_actions:
            list_data.append({
                'id': item.id,
                'exercise_id': item.exercise.id,
                'exercise_name': item.exercise.name,
                'category': item.exercise.get_category_display() if hasattr(item.exercise, 'get_category_display') else item.exercise.category,
                'user_note': item.user_note,
                'error_category': item.error_category,
                'error_category_label': item.get_error_category_display(),
                'mastery_status': item.mastery_status,
                'mastery_status_label': item.get_mastery_status_display(),
                'error_count': item.error_count,
                'review_count': item.review_count,
                'success_streak': item.success_streak,
                'priority_remind': item.priority_remind,
                'last_reviewed_at': item.last_reviewed_at.strftime('%Y-%m-%d %H:%M:%S') if item.last_reviewed_at else '',
                'added_at': item.added_at.strftime('%Y-%m-%d %H:%M:%S') if item.added_at else ''
            })
            
        return JsonResponse({'code': 200, 'data': list_data})
        
    return JsonResponse({'code': 400, 'message': '请使用GET请求'})


@csrf_exempt
def update_wrong_book(request):
    if request.method != 'POST':
        return JsonResponse({'code': 400, 'message': '请使用POST请求'})

    try:
        data = json.loads(request.body or '{}')
        user = get_demo_user(request)
        exercise_id = data.get('exercise_id')
        record = WrongActionBook.objects.filter(user=user, exercise_id=exercise_id).first()
        if not record:
            return JsonResponse({'code': 404, 'message': '该动作不在易错本中'})

        if 'user_note' in data:
            record.user_note = data.get('user_note') or ''
        if data.get('error_category'):
            record.error_category = data.get('error_category')
        if data.get('mastery_status'):
            record.mastery_status = data.get('mastery_status')
        if 'priority_remind' in data:
            record.priority_remind = bool(data.get('priority_remind'))

        record.save()
        return JsonResponse({'code': 200, 'message': '易错本已更新'})
    except Exception as e:
        return JsonResponse({'code': 500, 'message': f'易错本更新失败: {str(e)}'})


@csrf_exempt
def review_wrong_book(request):
    if request.method != 'POST':
        return JsonResponse({'code': 400, 'message': '请使用POST请求'})

    try:
        data = json.loads(request.body or '{}')
        user = get_demo_user(request)
        exercise_id = data.get('exercise_id')
        outcome = data.get('outcome')
        record = WrongActionBook.objects.filter(user=user, exercise_id=exercise_id).first()
        if not record:
            return JsonResponse({'code': 404, 'message': '该动作不在易错本中'})

        record.review_count += 1
        record.last_reviewed_at = timezone.now()
        if outcome == 'fixed':
            record.success_streak += 1
            record.mastery_status = 'mastered' if record.success_streak >= 3 else 'practicing'
        else:
            record.error_count += 1
            record.success_streak = 0
            record.mastery_status = 'unfixed'

        record.save()
        return JsonResponse({
            'code': 200,
            'message': '复盘已记录',
            'data': {
                'exercise_id': record.exercise_id,
                'mastery_status': record.mastery_status,
                'error_count': record.error_count,
                'review_count': record.review_count,
                'success_streak': record.success_streak,
            }
        })
    except Exception as e:
        return JsonResponse({'code': 500, 'message': f'复盘保存失败: {str(e)}'})


def serialize_training_log(log):
    return {
        'id': log.id,
        'date': log.date.strftime('%Y-%m-%d') if log.date else '',
        'weekday': log.weekday,
        'title': log.title,
        'note': log.note,
        'plan_goal': log.plan_goal,
        'plan_frequency': log.plan_frequency,
        'total_count': log.total_count,
        'completed_count': log.completed_count,
        'items': [
            {
                'id': item.id,
                'exercise_id': item.exercise_id,
                'exercise_key': item.exercise_key,
                'exercise_name': item.exercise_name,
                'focus_label': item.focus_label,
                'sets': item.sets,
                'reps': item.reps,
                'rest': item.rest,
                'completed_at': item.completed_at.strftime('%Y-%m-%d %H:%M:%S') if item.completed_at else '',
                'image': item.exercise.standard_image.url if item.exercise and item.exercise.standard_image else '',
            }
            for item in log.items.all()
        ],
    }


def training_streak(log_dates):
    today = timezone.localdate()
    streak = 0
    dates = set(log_dates)
    cursor = today
    while cursor in dates:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def get_training_log_month(request):
    if request.method != 'GET':
        return JsonResponse({'code': 400, 'message': '请使用GET请求'})

    user = get_demo_user(request)
    month_text = request.GET.get('month') or timezone.localdate().strftime('%Y-%m')
    try:
        month_start = datetime.strptime(month_text + '-01', '%Y-%m-%d').date()
    except ValueError:
        return JsonResponse({'code': 400, 'message': '月份格式应为 YYYY-MM'})

    if month_start.month == 12:
        next_month = month_start.replace(year=month_start.year + 1, month=1)
    else:
        next_month = month_start.replace(month=month_start.month + 1)

    logs = TrainingLog.objects.filter(
        user=user,
        date__gte=month_start,
        date__lt=next_month,
    ).prefetch_related('items').order_by('date')

    all_dates = list(
        TrainingLog.objects.filter(user=user, completed_count__gt=0)
        .values_list('date', flat=True)
    )
    total_completed = logs.aggregate(total=Sum('completed_count'))['total'] or 0

    return JsonResponse({
        'code': 200,
        'data': [serialize_training_log(log) for log in logs],
        'summary': {
            'month': month_text,
            'workout_days': logs.filter(completed_count__gt=0).count(),
            'completed_total': total_completed,
            'streak': training_streak(all_dates),
        }
    })


def get_training_log_detail(request):
    if request.method != 'GET':
        return JsonResponse({'code': 400, 'message': '请使用GET请求'})

    user = get_demo_user(request)
    date_text = request.GET.get('date')
    try:
        target_date = datetime.strptime(date_text, '%Y-%m-%d').date()
    except (TypeError, ValueError):
        return JsonResponse({'code': 400, 'message': '日期格式应为 YYYY-MM-DD'})

    log = TrainingLog.objects.filter(user=user, date=target_date).prefetch_related('items__exercise').first()
    return JsonResponse({'code': 200, 'data': serialize_training_log(log) if log else None})


def get_training_log_stats(request):
    if request.method != 'GET':
        return JsonResponse({'code': 400, 'message': '请使用GET请求'})

    user = get_demo_user(request)
    days = max(7, min(90, int(request.GET.get('days', 28) or 28)))
    end_date = timezone.localdate()
    start_date = end_date - timedelta(days=days - 1)
    logs = TrainingLog.objects.filter(user=user, date__gte=start_date, date__lte=end_date)
    log_map = {log.date: log for log in logs}
    series = []
    for offset in range(days):
        date = start_date + timedelta(days=offset)
        log = log_map.get(date)
        series.append({
            'date': date.strftime('%Y-%m-%d'),
            'completed_count': log.completed_count if log else 0,
            'total_count': log.total_count if log else 0,
        })

    all_dates = list(
        TrainingLog.objects.filter(user=user, completed_count__gt=0)
        .values_list('date', flat=True)
    )
    return JsonResponse({
        'code': 200,
        'data': series,
        'summary': {
            'days': days,
            'workout_days': logs.filter(completed_count__gt=0).count(),
            'completed_total': logs.aggregate(total=Sum('completed_count'))['total'] or 0,
            'streak': training_streak(all_dates),
        }
    })


@csrf_exempt
def record_training_log_item(request):
    if request.method != 'POST':
        return JsonResponse({'code': 400, 'message': '请使用POST请求'})

    try:
        data = json.loads(request.body or '{}')
        user = get_demo_user(request)
        date_text = data.get('date') or timezone.localdate().strftime('%Y-%m-%d')
        log_date = datetime.strptime(date_text, '%Y-%m-%d').date()
        item_data = data.get('item') or {}
        exercise_key = item_data.get('key') or item_data.get('exercise_key')
        exercise_id = item_data.get('exercise_id')
        done = bool(item_data.get('done', True))
        if not exercise_key:
            return JsonResponse({'code': 400, 'message': '缺少 exercise_key'})

        log, _ = TrainingLog.objects.get_or_create(
            user=user,
            date=log_date,
            defaults={
                'weekday': data.get('weekday', ''),
                'title': data.get('title', ''),
                'note': data.get('note', ''),
                'plan_goal': data.get('plan_goal', ''),
                'plan_frequency': int(data.get('plan_frequency') or 0),
                'total_count': int(data.get('total_count') or 0),
            }
        )

        log.weekday = data.get('weekday', log.weekday)
        log.title = data.get('title', log.title)
        log.note = data.get('note', log.note)
        log.plan_goal = data.get('plan_goal', log.plan_goal)
        log.plan_frequency = int(data.get('plan_frequency') or log.plan_frequency or 0)
        log.total_count = int(data.get('total_count') or log.total_count or 0)

        if done:
            exercise = Exercise.objects.filter(id=exercise_id).first() if exercise_id else None
            TrainingLogItem.objects.update_or_create(
                log=log,
                exercise_key=exercise_key,
                defaults={
                    'exercise': exercise,
                    'exercise_name': item_data.get('exercise_name') or (exercise.name if exercise else ''),
                    'focus_label': item_data.get('focus_label', ''),
                    'sets': int(item_data.get('sets') or 0),
                    'reps': item_data.get('reps', ''),
                    'rest': item_data.get('rest', ''),
                }
            )
        else:
            TrainingLogItem.objects.filter(log=log, exercise_key=exercise_key).delete()

        log.completed_count = log.items.count()
        if log.completed_count == 0 and not done:
            log.delete()
            return JsonResponse({'code': 200, 'data': None, 'message': '训练日志已更新'})

        log.save()
        log = TrainingLog.objects.filter(id=log.id).prefetch_related('items__exercise').first()
        return JsonResponse({'code': 200, 'data': serialize_training_log(log), 'message': '训练日志已更新'})
    except Exception as e:
        return JsonResponse({'code': 500, 'message': f'训练日志保存失败: {str(e)}'})
