import os
from celery import Celery

# Create the Celery app
celery_app = Celery("phoenix_job_server")

# Set initial config from environment variables if available
broker_url = os.getenv('CELERY_BROKER_URL') or \
             os.getenv('JOB_SERVER__CELERY__BROKER_URL') or \
             'redis://localhost:6379/0'

result_backend = os.getenv('CELERY_RESULT_BACKEND') or \
                 os.getenv('JOB_SERVER__CELERY__RESULT_BACKEND') or \
                 'redis://localhost:6379/0'

celery_app.conf.broker_url = broker_url
celery_app.conf.result_backend = result_backend

# Configure for beat scheduler
celery_app.conf.timezone = 'UTC'
celery_app.conf.enable_utc = True

# Beat schedule will be updated by scheduler module
from .scheduler import beat_schedule
celery_app.conf.beat_schedule = beat_schedule
