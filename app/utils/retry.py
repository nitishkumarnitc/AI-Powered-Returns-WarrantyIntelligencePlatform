import time
import random
from typing import Callable, Type, Tuple

def retry(
    fn: Callable,
    exceptions: Tuple[Type[Exception], ...],
    retries: int = 3,
    base_delay: float = 0.5,
    max_delay: float = 5.0,
):
    """
    Generic retry with exponential backoff + jitter.
    """
    for attempt in range(1, retries + 1):
        try:
            return fn()
        except exceptions as e:
            if attempt == retries:
                raise

            delay = min(max_delay, base_delay * (2 ** (attempt - 1)))
            delay += random.uniform(0, 0.3)
            time.sleep(delay)
