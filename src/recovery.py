"""Bounded recovery from temporary API errors."""


TRANSIENT_ERROR_NAMES = {
    "APIConnectionError",
    "APITimeoutError",
    "InternalServerError",
}


def is_transient_error(error):
    """Identify errors that can be retried safely."""
    return (
        isinstance(error, (TimeoutError, ConnectionError))
        or type(error).__name__ in TRANSIENT_ERROR_NAMES
    )


def request_with_retry(request, max_retries=1, on_retry=None):
    """Retry a failed API request within a strict limit."""

    if (
        not isinstance(max_retries, int)
        or isinstance(max_retries, bool)
        or not 0 <= max_retries <= 2
    ):
        raise ValueError("Invalid retry limit.")

    for attempt in range(max_retries + 1):
        try:
            return request()

        except Exception as error:
            if (
                not is_transient_error(error)
                or attempt == max_retries
            ):
                raise

            if on_retry is not None:
                on_retry(
                    type(error).__name__,
                    attempt + 1
                )
