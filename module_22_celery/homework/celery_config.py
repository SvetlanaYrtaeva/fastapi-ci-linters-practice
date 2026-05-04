import sys
sys.modules['gssapi'] = None
from celery import Celery
from celery.schedules import crontab
from config import CELERY_BROKER_URL, CELERY_RESULT_BACKEND, CELERY_TIMEZONE
from image import blur_image
from mail import send_email

celery = Celery("homework", broker=CELERY_BROKER_URL, backend=CELERY_RESULT_BACKEND)
celery.conf.update(timezone=CELERY_TIMEZONE)

@celery.task(bind=True)
def blur_and_send_task(self, src_path, dst_path, order_id, email):
    blur_image(src_path, dst_path)
    send_email(order_id, email, dst_path)
    return {"status": "ok"}

@celery.task
def weekly_newsletter_task():
    return {"status": "newsletter_sent"}

@celery.on_after_configure.connect
def setup_periodic_tasks(sender, **kwargs):
    sender.add_periodic_task(crontab(day_of_week="0", hour=10), weekly_newsletter_task.s())