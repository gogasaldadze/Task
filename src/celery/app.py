from celery import Celery

celery_app = Celery("quantum")

celery_app.config_from_object("src.config")

celery_app.autodiscover_tasks(["src.celery"])
