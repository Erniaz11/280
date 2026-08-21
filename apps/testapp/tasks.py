import time
from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail


@shared_task
def send_new_lesson_notification(lesson_id, lesson_title):
    """Фоновая рассылка email-уведомлений активным студентам о новом уроке"""
    time.sleep(3)  # Имитация задержки работы почтового сервера

    from apps.testapp.models import User

    student_emails = list(
        User.objects.filter(role='student', is_active=True)
        .exclude(email='')
        .values_list('email', flat=True)
    )

    if not student_emails:
        print(f"[NOTIFY SKIP] Урок #{lesson_id}: нет активных студентов с email")
        return "no_recipients"

    send_mail(
        subject=f"Новый урок: {lesson_title}",
        message=f"Здравствуйте!\n\nДобавлен новый урок «{lesson_title}». "
                f"Загляните в личный кабинет, чтобы ознакомиться с материалом.",
        from_email=getattr(settings, "DEFAULT_FROM_EMAIL", "noreply@lessons.local"),
        recipient_list=student_emails,
        fail_silently=False,
    )
    print(f"[NOTIFY SUCCESS] Урок #{lesson_id} разослан {len(student_emails)} студентам")
    return f"sent_to_{len(student_emails)}_students"


@shared_task
def send_welcome_email_task(user_email, username):
    """Фоновая отправка приветственного письма при регистрации"""
    time.sleep(3)  # Имитация работы с SMTP-сервером
    print(f"[EMAIL SUCCESS] Письмо отправлено на {user_email} для {username}")
    return True


@shared_task
def generate_and_send_lesson_report_task(lesson_id, teacher_email):
    """Тяжелая фоновая задача генерации отчета по уроку"""
    time.sleep(5)  # Имитация сбора аналитики и генерации PDF
    print(f"[REPORT SUCCESS] Отчет по уроку #{lesson_id} отправлен преподавателю на {teacher_email}")
    return f"Report_{lesson_id}_Ready"


@shared_task
def send_daily_teacher_analytics():
    """Ежедневная периодическая задача (Celery Beat)"""
    print("[BEAT SUCCESS] Ежедневная аналитика собрана и расслана всем учителям.")
    return True