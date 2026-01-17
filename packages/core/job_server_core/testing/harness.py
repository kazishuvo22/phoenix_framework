import importlib
import asyncio


class JobRunner:
    """A test utility to run jobs synchronously in the current process."""

    def run_job_in_process(self, task_path: str, *args, **kwargs):
        """
        Dynamically imports and executes a job's run method.
        Example: run_job_in_process("my_module.jobs.my_task", arg1="value")
        """
        try:
            module_path, task_name = task_path.rsplit('.', 1)
            module = importlib.import_module(module_path)
            task_func = getattr(module, task_name)

            print(f"--- Running '{task_path}' in-process ---")

            # Get the actual run method from the Celery task
            if hasattr(task_func, 'run'):
                run_method = task_func.run
            else:
                run_method = task_func

            # Check if it's async and handle accordingly
            if asyncio.iscoroutinefunction(run_method):
                # For async: run_method is bound to task_func, so just pass args/kwargs
                result = asyncio.run(run_method(*args, **kwargs))
            else:
                # For sync functions
                result = run_method(*args, **kwargs)

            print("--- Job finished ---")
            return result

        except (ImportError, AttributeError) as e:
            raise ValueError(f"Could not find task at path '{task_path}': {e}")