import datetime

startup_time = datetime.datetime.now()


def get_uptime():
    return (datetime.datetime.now() - startup_time).total_seconds()

# Monkey patch for compatibility with Python 3.10+
import sys
if sys.version_info >= (3, 10):
    import collections.abc
    import collections
    collections.Sequence = collections.abc.Sequence
    collections.MutableMapping = collections.abc.MutableMapping
    collections.Mapping = collections.abc.Mapping
    collections.Iterable = collections.abc.Iterable
    collections.Callable = collections.abc.Callable
