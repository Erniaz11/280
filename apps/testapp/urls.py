from django.urls import path
from apps.testapp.views import LessonCreateView, LessonReportExportView

urlpatterns = [
    # Создание урока преподавателем (фоновая рассылка уведомлений студентам)
    # Пример URL: http://127.0.0.1:8000/api/v1/lessons/create/
    path('lessons/create/', LessonCreateView.as_view(), name='lesson-create'),

    # Эндпоинт экспорта отчета по уроку (вызывает задачу Celery)
    # Пример URL: http://127.0.0.1:8000/api/v1/lessons/1/export/
    path('lessons/<int:lesson_id>/export/', LessonReportExportView.as_view(), name='lesson-export'),
]
