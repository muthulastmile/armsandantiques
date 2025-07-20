from functools import wraps


def expand_kwargs(func):
    @wraps(func)
    def wrapper(queue, job):
        return func(queue, job, **job.kwargs)
    return wrapper
