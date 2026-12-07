"""Shared ANSI sequence builders and integer validation."""

from __future__ import annotations

ESC = "\x1b"
RESET = f"{ESC}[0m"


def sgr(code: int | str) -> str:
    """Return one Select Graphic Rendition sequence."""
    return f"{ESC}[{code}m"


def sgr_params(*parts: int | str) -> str:
    """Return an SGR sequence from numeric or textual parameters."""
    return f"{ESC}[{';'.join(str(part) for part in parts)}m"


def require_int(value: object, label: str) -> int:
    """Return ``value`` when it is an ``int`` and not a ``bool``.

    Raises
    ------
    TypeError
        If ``value`` is not an integer. Boolean values are rejected.
    """
    if type(value) is not int:
        raise TypeError(f"{label} must be an integer, not {type(value).__name__}")
    return value


def require_range(value: object, label: str, upper: int) -> int:
    """Return ``value`` when it is an integer in ``0..upper`` inclusive.

    Raises
    ------
    TypeError
        If ``value`` is not an integer.
    ValueError
        If ``value`` is outside the inclusive range. Values are never clamped.
    """
    number = require_int(value, label)
    if number < 0 or number > upper:
        raise ValueError(f"{label} {number} is outside 0..{upper}")
    return number


def require_rgb(red: object, green: object, blue: object) -> tuple[int, int, int]:
    """Validate three RGB components.

    Raises
    ------
    TypeError
        If a component is not an integer.
    ValueError
        If a component is outside 0..255.
    """
    return (
        require_range(red, "red component", 255),
        require_range(green, "green component", 255),
        require_range(blue, "blue component", 255),
    )
