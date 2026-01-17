"""Celery Beat scheduler with multiple schedule types"""
from celery.schedules import crontab, schedule
from datetime import timedelta, datetime

beat_schedule = {}

def register_cron_schedule(name: str, task: str, cron_expression: dict, **kwargs):
    """
    Register a cron-based schedule
    
    Example:
        register_cron_schedule(
            'daily-report',
            'my_jobs.daily_report',
            {'hour': 9, 'minute': 0}  # Every day at 9:00 AM
        )
    """
    beat_schedule[name] = {
        'task': task,
        'schedule': crontab(**cron_expression),
        **kwargs
    }

def register_interval_schedule(name: str, task: str, interval: timedelta, **kwargs):
    """
    Register an interval-based schedule
    
    Example:
        register_interval_schedule(
            'every-5-minutes',
            'my_jobs.sync',
            timedelta(minutes=5)
        )
    """
    beat_schedule[name] = {
        'task': task,
        'schedule': interval,
        **kwargs
    }

def register_fixed_time_schedule(name: str, task: str, run_at: datetime, **kwargs):
    """
    Register a one-time schedule at fixed time
    
    Example:
        register_fixed_time_schedule(
            'maintenance-job',
            'my_jobs.maintenance',
            datetime(2025, 1, 15, 3, 0, 0)  # Jan 15, 2025 at 3 AM
        )
    """
    # Calculate seconds until run time
    now = datetime.utcnow()
    if run_at > now:
        seconds_until = (run_at - now).total_seconds()
        beat_schedule[name] = {
            'task': task,
            'schedule': schedule(run_every=timedelta(seconds=seconds_until), relative=False),
            'options': {'expires': (run_at - now).total_seconds() + 60},  # Expire 1 min after run time
            **kwargs
        }

def register_always_running(name: str, task: str, **kwargs):
    """
    Register an always-running task (starts immediately, runs continuously)
    
    Note: Always-running tasks should use AlwaysRunningJob base class
    
    Example:
        register_always_running(
            'stream-processor',
            'my_jobs.process_stream'
        )
    """
    beat_schedule[name] = {
        'task': task,
        'schedule': timedelta(seconds=1),  # Start immediately and continuously
        'options': {'expires': None},  # Never expire
        **kwargs
    }

# Helper function for common schedules
def every_minute(name: str, task: str, **kwargs):
    """Run every minute"""
    register_interval_schedule(name, task, timedelta(minutes=1), **kwargs)

def every_hour(name: str, task: str, **kwargs):
    """Run every hour"""
    register_cron_schedule(name, task, {'minute': 0}, **kwargs)

def daily_at(name: str, task: str, hour: int, minute: int = 0, **kwargs):
    """Run daily at specific time"""
    register_cron_schedule(name, task, {'hour': hour, 'minute': minute}, **kwargs)

def weekly_on(name: str, task: str, day_of_week: int, hour: int = 0, minute: int = 0, **kwargs):
    """Run weekly on specific day (0=Monday, 6=Sunday)"""
    register_cron_schedule(name, task, {
        'day_of_week': day_of_week,
        'hour': hour,
        'minute': minute
    }, **kwargs)
