"""Enhanced job base with monitoring, auto-retry, and metrics"""
import asyncio
import time
from celery import Task
from prometheus_client import Counter, Histogram, Gauge
from datetime import datetime
import traceback

# Prometheus Metrics
job_execution_counter = Counter(
    'phoenix_job_executions_total',
    'Total job executions',
    ['job_name', 'status']
)

job_duration_histogram = Histogram(
    'phoenix_job_duration_seconds',
    'Job execution duration',
    ['job_name']
)

job_error_counter = Counter(
    'phoenix_job_errors_total',
    'Total job errors',
    ['job_name', 'error_type']
)

active_jobs_gauge = Gauge(
    'phoenix_active_jobs',
    'Currently active jobs',
    ['job_name']
)

consecutive_failures_gauge = Gauge(
    'phoenix_consecutive_failures',
    'Consecutive job failures',
    ['job_name']
)

class MonitoredJob(Task):
    """Base class for monitored jobs with auto-retry and metrics"""
    
    # Default settings (can be overridden per job)
    autoretry_for = (Exception,)
    max_retries = 3
    retry_backoff = True
    retry_backoff_max = 600  # 10 minutes
    retry_jitter = True
    
    def __call__(self, *args, **kwargs):
        """Execute job with monitoring"""
        job_name = self.name
        start_time = time.time()
        
        # Track active jobs
        active_jobs_gauge.labels(job_name=job_name).inc()
        
        try:
            # Check if async
            if asyncio.iscoroutinefunction(self.run):
                result = asyncio.run(self.run(*args, **kwargs))
            else:
                result = super().__call__(*args, **kwargs)
            
            # Success metrics
            duration = time.time() - start_time
            job_execution_counter.labels(job_name=job_name, status='success').inc()
            job_duration_histogram.labels(job_name=job_name).observe(duration)
            
            # Reset consecutive failures on success
            consecutive_failures_gauge.labels(job_name=job_name).set(0)
            
            return result
            
        except Exception as e:
            # Error metrics
            duration = time.time() - start_time
            job_execution_counter.labels(job_name=job_name, status='failure').inc()
            job_duration_histogram.labels(job_name=job_name).observe(duration)
            job_error_counter.labels(job_name=job_name, error_type=type(e).__name__).inc()
            
            # Track consecutive failures
            current_failures = consecutive_failures_gauge.labels(job_name=job_name)._value.get() or 0
            consecutive_failures_gauge.labels(job_name=job_name).set(current_failures + 1)
            
            raise
        finally:
            # Decrease active jobs
            active_jobs_gauge.labels(job_name=job_name).dec()


class AlwaysRunningJob(Task):
    """Base class for always-running (24/7) jobs with auto-restart"""
    
    max_consecutive_failures = 5  # Stop after this many failures
    restart_delay = 5  # Seconds to wait before restart
    
    def __call__(self, *args, **kwargs):
        """Run job continuously with auto-restart"""
        job_name = self.name
        consecutive_failures = 0
        
        while True:
            start_time = time.time()
            active_jobs_gauge.labels(job_name=job_name).inc()
            
            try:
                print(f"[{job_name}] Starting continuous execution...")
                
                if asyncio.iscoroutinefunction(self.run):
                    result = asyncio.run(self.run(*args, **kwargs))
                else:
                    result = self.run(*args, **kwargs)
                
                # Success - reset failure counter
                consecutive_failures = 0
                consecutive_failures_gauge.labels(job_name=job_name).set(0)
                
                duration = time.time() - start_time
                job_execution_counter.labels(job_name=job_name, status='success').inc()
                job_duration_histogram.labels(job_name=job_name).observe(duration)
                
                print(f"[{job_name}] Execution completed successfully")
                
            except Exception as e:
                consecutive_failures += 1
                consecutive_failures_gauge.labels(job_name=job_name).set(consecutive_failures)
                
                duration = time.time() - start_time
                job_execution_counter.labels(job_name=job_name, status='failure').inc()
                job_duration_histogram.labels(job_name=job_name).observe(duration)
                job_error_counter.labels(job_name=job_name, error_type=type(e).__name__).inc()
                
                error_details = {
                    'job_name': job_name,
                    'error_type': type(e).__name__,
                    'error_message': str(e),
                    'traceback': traceback.format_exc(),
                    'consecutive_failures': consecutive_failures,
                    'timestamp': datetime.utcnow().isoformat()
                }
                
                print(f"[{job_name}] Error occurred: {e}")
                print(f"[{job_name}] Consecutive failures: {consecutive_failures}/{self.max_consecutive_failures}")
                
                # Check if we should stop
                if consecutive_failures >= self.max_consecutive_failures:
                    print(f"[{job_name}] Max consecutive failures reached. Stopping job.")
                    
                    # Store error in database
                    asyncio.run(self._store_error_to_db(error_details))
                    
                    active_jobs_gauge.labels(job_name=job_name).dec()
                    raise Exception(f"Job stopped after {consecutive_failures} consecutive failures")
                
                # Wait before restart
                print(f"[{job_name}] Restarting in {self.restart_delay} seconds...")
                time.sleep(self.restart_delay)
            
            finally:
                active_jobs_gauge.labels(job_name=job_name).dec()
    
    async def _store_error_to_db(self, error_details: dict):
        """Store error details to database"""
        try:
            from job_server_core.framework import datasource_manager
            from job_server_core.config import settings
            
            # Try to get database session
            if 'error_logs' in settings.datasources:
                db = await datasource_manager.get_session('error_logs')
                
                # Store error (implementation depends on your DB)
                # Example for MongoDB:
                if hasattr(db, 'job_errors'):
                    await db.job_errors.insert_one(error_details)
                
                # Example for PostgreSQL:
                # await db.execute(
                #     "INSERT INTO job_errors (job_name, error_type, error_message, traceback, consecutive_failures, timestamp) "
                #     "VALUES (:job_name, :error_type, :error_message, :traceback, :consecutive_failures, :timestamp)",
                #     error_details
                # )
                
                await db.close()
                print(f"[{error_details['job_name']}] Error stored to database")
            else:
                print(f"[{error_details['job_name']}] No error_logs datasource configured")
        except Exception as e:
            print(f"Failed to store error to DB: {e}")
