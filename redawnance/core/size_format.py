"""Sizes as the window shows them (FormatUtils.formatBytes): 1536 → "1.5 KB"."""

_SIZE_UNITS = ("B", "KB", "MB", "GB", "TB")
_STEP = 1024


def describe_size(size_bytes: int) -> str:
    """Steps of 1024; one decimal below 10 of a unit (bytes whole)."""
    value, unit = float(size_bytes), 0
    while value >= _STEP and unit < len(_SIZE_UNITS) - 1:
        value /= _STEP
        unit += 1
    digits = 0 if unit == 0 or value >= 10 else 1
    return f"{value:.{digits}f} {_SIZE_UNITS[unit]}"
