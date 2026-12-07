"""High-level colouring and reusable style composition.

Nested strings may already contain ANSI sequences. Those sequences are
preserved. An embedded reset is not repaired: after ``Style.RESET`` the
outer colour is not restored. Callers that need the outer colour to
continue should close the inner span with the specific attribute resets
(``FG.DEFAULT``, ``Style.NO_BOLD``, and so on) instead of ``Style.RESET``.
"""

from __future__ import annotations

from lupaxa.ansicolour.adapt import adapt
from lupaxa.ansicolour.detect import adaptation_depth, formatting_enabled
from lupaxa.ansicolour.style import Style


def compose(*codes: str) -> str:
    """Join formatting sequences without appending a reset.

    Parameters
    ----------
    codes:
        ANSI sequences, kept in the order they are given.

    Returns
    -------
    str
        The concatenated sequences. An empty call returns an empty string.

    Raises
    ------
    TypeError
        If any code is not a string.

    Examples
    --------
    >>> from lupaxa.ansicolour import FG, Style, compose, colour
    >>> error = compose(FG.RED, Style.BOLD)
    >>> colour("An error occurred", error, force=True).startswith(error)
    True
    """
    for code in codes:
        if type(code) is not str:
            raise TypeError(f"formatting codes must be strings, not {type(code).__name__}")
    return "".join(codes)


def colour(
    text: str,
    *codes: str,
    reset: bool = True,
    force: bool | None = None,
    fallback: bool = False,
) -> str:
    """Apply ANSI formatting sequences to ``text``.

    The function does not print. When no codes are supplied, when the
    combined sequence is empty, or when colour output is disabled, it
    returns ``text`` unchanged.

    Parameters
    ----------
    text:
        Text to format. Existing ANSI sequences are preserved.
    codes:
        Formatting sequences, applied in order.
    reset:
        Append ``Style.RESET`` when formatting was applied.
    force:
        ``True`` emits sequences even when colour output is disabled.
        ``False`` returns ``text`` unchanged. ``None`` follows the current
        configuration.
    fallback:
        Adapt colour sequences to the active colour depth before applying
        them. Raw constants themselves are never adapted.

    Returns
    -------
    str
        ``codes`` + ``text``, plus ``Style.RESET`` when requested.

    Raises
    ------
    TypeError
        If ``text`` or a formatting code is not a string.

    Examples
    --------
    >>> from lupaxa.ansicolour import FG, Style, colour
    >>> colour("Hello", FG.RED, force=True) == f"{FG.RED}Hello{Style.RESET}"
    True
    """
    if type(text) is not str:
        raise TypeError(f"text must be a string, not {type(text).__name__}")
    if not codes:
        return text
    for code in codes:
        if type(code) is not str:
            raise TypeError(f"formatting codes must be strings, not {type(code).__name__}")
    if not formatting_enabled(force):
        return text
    combined = compose(*codes)
    if fallback:
        combined = adapt(combined, depth=adaptation_depth(force))
    if not combined:
        return text
    if reset:
        return f"{combined}{text}{Style.RESET}"
    return f"{combined}{text}"
