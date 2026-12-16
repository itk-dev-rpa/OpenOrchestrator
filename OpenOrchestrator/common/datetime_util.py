"""A module for performing common tasks regarding datetimes."""


from datetime import datetime


def format_datetime(datetime_: datetime | None, default: str = 'N/A') -> str:
    """Format a datetime to a string.

    Args:
        datetime_: The datetime to format.
        default: A default string to return if the datetime is None. Defaults to 'N/A'.

    Returns:
        A datetime string in the format %d-%m-%Y %H:%M:%S.
    """
    if not datetime_:
        return default

    return datetime_.strftime("%d-%m-%Y %H:%M:%S")


def to_iso_string(datetime_: datetime | None) -> str | None:
    """Convert a datetime to an ISO 8601 string with second precision.
    ISO 8601 strings sort chronologically when sorted alphabetically.

    Args:
        datetime_: The datetime to convert.

    Returns:
        A datetime string in the format YYYY-mm-ddTHH:MM:SS or None if the datetime is None.
    """
    if not datetime_:
        return None

    return datetime_.isoformat(timespec='seconds')
