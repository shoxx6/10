from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ExerciseViewSet, WrongActionBookViewSet, TrainingLogViewSet
from django.urls import path
from . import views

# 自动生成接口网址
router = DefaultRouter()
router.register(r'exercises', ExerciseViewSet)
router.register(r'wrong-books', WrongActionBookViewSet)
router.register(r'training-logs', TrainingLogViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('wrong-book/toggle/', views.toggle_wrong_book, name='toggle_wrong_book'),
    path('wrong-book/list/', views.get_wrong_book_list, name='get_wrong_book_list'),
    path('wrong-book/update/', views.update_wrong_book, name='update_wrong_book'),
    path('wrong-book/review/', views.review_wrong_book, name='review_wrong_book'),
    path('training-log/month/', views.get_training_log_month, name='get_training_log_month'),
    path('training-log/detail/', views.get_training_log_detail, name='get_training_log_detail'),
    path('training-log/stats/', views.get_training_log_stats, name='get_training_log_stats'),
    path('training-log/record/', views.record_training_log_item, name='record_training_log_item'),
]
