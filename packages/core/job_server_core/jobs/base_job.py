import asyncio
from celery import Task

class JobBase(Task):
    """Abstract base class for all jobs, with async support."""
    def __call__(self, *args, **kwargs):
        if asyncio.iscoroutinefunction(self.run):
            # If the job's run method is a coroutine, run it in a new event loop.
            return asyncio.run(self.run(*args, **kwargs))
        else:
            # Otherwise, run it synchronously as normal.
            return super().__call__(*args, **kwargs)
