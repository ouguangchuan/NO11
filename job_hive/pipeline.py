import uuid
import pickle
from typing import TYPE_CHECKING, Any, Optional, List

from job_hive.utils import import_attribute

if TYPE_CHECKING:
    from job_hive import Job


class Pipeline:
    """
    Represents a pipeline of jobs that execute sequentially.
    The output of each job becomes the input of the next job.
    """

    def __init__(self, *args: 'Job') -> None:
        self._pipeline_id = str(uuid.uuid4())
        self._jobs: List['Job'] = list(args)
        self._locked = False
        self._initial_args: tuple = ()
        self._initial_kwargs: dict = {}

    def add_task(self, delay_job: 'Job'):
        """
        Adds a job to the pipeline.
        """
        self._jobs.append(delay_job)

    @property
    def pipeline_id(self) -> str:
        return self._pipeline_id

    @property
    def jobs(self) -> List['Job']:
        return self._jobs

    @property
    def lock(self) -> bool:
        return self._locked

    @property
    def initial_args(self) -> tuple:
        return self._initial_args

    @property
    def initial_kwargs(self) -> dict:
        return self._initial_kwargs

    @property
    def first_job(self) -> Optional['Job']:
        return self._jobs[0] if self._jobs else None

    @property
    def last_job(self) -> Optional['Job']:
        return self._jobs[-1] if self._jobs else None

    def set_initial_params(self, *args, **kwargs):
        """
        Set the initial parameters for the first job in the pipeline.
        """
        self._initial_args = args
        self._initial_kwargs = kwargs

    def get_job_index(self, job: 'Job') -> int:
        """
        Get the index of a job in the pipeline.
        """
        for i, j in enumerate(self._jobs):
            if j.job_id == job.job_id:
                return i
        return -1

    def get_next_job(self, current_job: 'Job') -> Optional['Job']:
        """
        Get the next job in the pipeline.
        """
        index = self.get_job_index(current_job)
        if index >= 0 and index < len(self._jobs) - 1:
            return self._jobs[index + 1]
        return None

    def is_first_job(self, job: 'Job') -> bool:
        """
        Check if a job is the first job in the pipeline.
        """
        if not self._jobs:
            return False
        return self._jobs[0].job_id == job.job_id

    def is_last_job(self, job: 'Job') -> bool:
        """
        Check if a job is the last job in the pipeline.
        """
        if not self._jobs:
            return False
        return self._jobs[-1].job_id == job.job_id

    @staticmethod
    def _execute_job(job: 'Job', *args, **kwargs) -> Any:
        """
        Execute a job with the given arguments.
        """
        func = import_attribute(job.func)
        if hasattr(func, '__wrapped__'):
            func = func.__wrapped__
        return func(*args, **kwargs)

    def execute(self) -> Any:
        """
        Execute all jobs in the pipeline sequentially.
        The output of each job becomes the input of the next job.
        Returns the result of the last job.
        """
        if not self._jobs:
            return None

        result = None
        for i, job in enumerate(self._jobs):
            if i == 0:
                result = self._execute_job(job, *self._initial_args, **self._initial_kwargs)
            else:
                if result is None:
                    result = self._execute_job(job)
                elif isinstance(result, tuple):
                    result = self._execute_job(job, *result)
                else:
                    result = self._execute_job(job, result)
        return result

    def __enter__(self):
        if self._locked:
            raise RuntimeError("Pipeline cannot reuse commit")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            raise RuntimeError("Pipeline commit failed") from exc_val
        self._locked = True

    def __len__(self):
        return len(self._jobs)

    def __repr__(self):
        return f"Pipeline(id={self._pipeline_id}, jobs={len(self._jobs)})"
