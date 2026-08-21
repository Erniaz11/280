from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404

from apps.testapp.models import Lesson
from apps.testapp.permission import IsTeacherOrReadOnly
from apps.testapp.serializers import LessonCreateSerializer
from apps.testapp.tasks import (
    generate_and_send_lesson_report_task,
    send_new_lesson_notification,
    send_welcome_email_task,
)


class LessonCreateView(APIView):
    """
    POST /api/v1/lessons/create/
    Создает урок (только для teacher) и запускает фоновую Celery-задачу
    рассылки email-уведомлений студентам. Ответ клиенту возвращается
    мгновенно, не дожидаясь завершения отправки писем.
    """
    permission_classes = [IsTeacherOrReadOnly]

    def post(self, request):
        serializer = LessonCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        lesson = serializer.save(teacher=request.user)

        # Асинхронный вызов через .delay() — не блокирует ответ API
        send_new_lesson_notification.delay(lesson.id, lesson.title)

        return Response(
            {
                "status": "Урок создан, уведомления отправляются",
                "lesson": serializer.data,
            },
            status=status.HTTP_201_CREATED,
        )


class LessonReportExportView(APIView):
    """Эндпоинт генерации отчета по уроку"""
    permission_classes = [IsTeacherOrReadOnly]

    def post(self, request, lesson_id):
        # 1. Проверяем наличие урока в БД
        lesson = get_object_or_404(Lesson, id=lesson_id)

        # 2. Передаем задачу в Redis через .delay()
        # Django сразу идет дальше, не дожидаясь выполнения 5 секунд
        generate_and_send_lesson_report_task.delay(lesson.id, request.user.email)

        # 3. Мгновенный ответ клиенту
        return Response(
            {"detail": f"Отчет по уроку '{lesson.title}' формируется и будет отправлен на {request.user.email}."},
            status=status.HTTP_202_ACCEPTED
        )