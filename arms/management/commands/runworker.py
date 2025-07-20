from pgqueue.worker import WorkerCommand

from arms.task_queue import queue


class Command(WorkerCommand):
    queue = queue
