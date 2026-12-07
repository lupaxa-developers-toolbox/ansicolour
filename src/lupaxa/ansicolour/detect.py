"""Terminal colour capability detection.

``supports_colour``, ``supports_256``, and ``supports_truecolour`` report
what a TTY claims to support. They ignore ``NO_COLOR``, ``FORCE_COLOR``,
and :func:`enable` / :func:`disable`.

:func:`enabled` and :func:`colour_depth` decide whether high-level
formatting should emit colour. Precedence, highest first:

1. The per-call ``force`` argument on formatting functions.
2. :func:`enable` or :func:`disable`.
3. A non-zero ``FORCE_COLOR`` or ``CLICOLOR_FORCE``.
4. A non-empty ``NO_COLOR``.
5. ``FORCE_COLOR=0`` or ``CLICOLOR=0``.
6. ``TERM=dumb``.
7. TTY and platform capability detection.

``FORCE_COLOR`` values ``0``, ``1``, ``2``, and ``3`` select disabled,
standard, 256-colour, and true colour. An empty ``FORCE_COLOR`` selects
standard colour. Unrecognised values enable standard colour and do not
raise. An empty ``NO_COLOR`` does not disable colour.

Importing this package does not read the console mode and does not
enable Windows virtual terminal processing. Call
:func:`enable_virtual_terminal` for that.
"""

from __future__ import annotations

import sys
from typing import Protocol, cast

_output_mode = "auto"


def configuration() -> str:
    """Return the process-local colour mode.

    Returns
    -------
    str
        ``auto``, ``enabled``, or ``disabled``.

    Examples
    --------
    >>> from lupaxa.ansicolour import auto, configuration
    >>> auto()
    >>> configuration()
    'auto'
    """
    if _output_mode == "on":
        return "enabled"
    if _output_mode == "off":
        return "disabled"
    return "auto"


def enable() -> None:
    """Enable high-level colour formatting for this process.

    This does not change environment variables or the console mode.

    Examples
    --------
    >>> from lupaxa.ansicolour import enable, configuration, auto
    >>> enable()
    >>> configuration()
    'enabled'
    >>> auto()
    """
    global _output_mode
    _output_mode = "on"


def disable() -> None:
    """Disable high-level colour formatting for this process.

    Raw colour constants are unchanged. :func:`lupaxa.ansicolour.colour`
    returns its text argument unchanged until :func:`auto` or
    :func:`enable` is called, unless a call passes ``force=True``.
    """
    global _output_mode
    _output_mode = "off"


def auto() -> None:
    """Restore automatic colour detection for this process."""
    global _output_mode
    _output_mode = "auto"


def _is_tty(stream: object) -> bool:
    isatty = getattr(stream, "isatty", None)
    if not callable(isatty):
        return False
    try:
        return bool(isatty())
    except OSError:
        return False


def _env(name: str) -> str | None:
    import os

    if name not in os.environ:
        return None
    return os.environ[name]


def _depth_from_force_color(value: str) -> int:
    if value in {"", "1"}:
        return 4
    if value == "2":
        return 8
    if value == "3":
        return 24
    return 4


def _hinted_depth() -> int:
    """Return the depth implied by ``COLORTERM`` and ``TERM``, ignoring the TTY."""
    colorterm = (_env("COLORTERM") or "").lower()
    if colorterm in {"truecolor", "24bit"}:
        return 24
    term = _env("TERM") or ""
    if "256color" in term:
        return 8
    return 0


def _recognised_tty(stream: object) -> bool:
    if not _is_tty(stream):
        return False
    term = _env("TERM")
    if term == "dumb":
        return False
    if term:
        return True
    if sys.platform == "win32":
        return True
    return False


def _capability_depth(stream: object) -> int:
    """Return 0, 4, 8, or 24 from the TTY and environment hints."""
    if not _recognised_tty(stream):
        return 0
    hinted = _hinted_depth()
    if hinted:
        return hinted
    return 4


def _depth_when_forced() -> int:
    force = _env("FORCE_COLOR")
    if force is not None and force != "0":
        return _depth_from_force_color(force)
    hinted = _hinted_depth()
    if hinted:
        return hinted
    return 4


def colour_depth(stream: object | None = None) -> int:
    """Return the colour depth that high-level formatting should use.

    Parameters
    ----------
    stream:
        Output stream. ``sys.stdout`` is used when this is omitted.
        The object only needs an ``isatty`` method.

    Returns
    -------
    int
        ``0`` when colour is disabled or unsupported, ``4`` for standard
        and bright ANSI colours, ``8`` for 256 colours, or ``24`` for
        true colour.

    Examples
    --------
    >>> from lupaxa.ansicolour import colour_depth
    >>> colour_depth() in {0, 4, 8, 24}
    True
    """
    target = sys.stdout if stream is None else stream
    if _output_mode == "off":
        return 0
    if _output_mode == "on":
        return _depth_when_forced()

    force = _env("FORCE_COLOR")
    cli_force = _env("CLICOLOR_FORCE")
    if force is not None and force != "0":
        return _depth_from_force_color(force)
    if cli_force is not None and cli_force != "0":
        return _depth_when_forced()

    no_colour = _env("NO_COLOR")
    if no_colour:
        return 0
    if force == "0" or _env("CLICOLOR") == "0":
        return 0
    if (_env("TERM") or "") == "dumb":
        return 0
    return _capability_depth(target)


def enabled(stream: object | None = None) -> bool:
    """Return whether high-level formatting should emit colour.

    Parameters
    ----------
    stream:
        Output stream, or ``sys.stdout`` when omitted.

    Returns
    -------
    bool
        ``True`` when :func:`colour_depth` is greater than zero.
    """
    return colour_depth(stream) > 0


def formatting_enabled(force: bool | None = None, stream: object | None = None) -> bool:
    """Return whether one formatting call should emit sequences.

    Parameters
    ----------
    force:
        ``True`` or ``False`` overrides the global and automatic settings.
        ``None`` follows :func:`enabled`.
    stream:
        Stream used when ``force`` is ``None``.

    Returns
    -------
    bool
        Whether this call should apply formatting.
    """
    if force is True:
        return True
    if force is False:
        return False
    return enabled(stream)


def adaptation_depth(force: bool | None = None, stream: object | None = None) -> int:
    """Return the depth used when a formatting call adapts colours.

    Parameters
    ----------
    force:
        Per-call override. ``True`` uses the forced depth even when
        automatic detection is off.
    stream:
        Stream used for automatic detection.

    Returns
    -------
    int
        ``0``, ``4``, ``8``, or ``24``.
    """
    if force is True or _output_mode == "on":
        return _depth_when_forced()
    return colour_depth(stream)


def supports_colour(stream: object | None = None) -> bool:
    """Return whether ``stream`` looks like an ANSI colour TTY.

    Parameters
    ----------
    stream:
        Output stream, or ``sys.stdout`` when omitted.

    Returns
    -------
    bool
        ``True`` for a recognised colour TTY. Non-TTY streams return
        ``False`` even when ``FORCE_COLOR`` is set.
    """
    target = sys.stdout if stream is None else stream
    return _capability_depth(target) >= 4


def supports_256(stream: object | None = None) -> bool:
    """Return whether ``stream`` looks like a 256-colour TTY.

    Parameters
    ----------
    stream:
        Output stream, or ``sys.stdout`` when omitted.

    Returns
    -------
    bool
        ``True`` when the capability depth is 8 or 24.
    """
    target = sys.stdout if stream is None else stream
    return _capability_depth(target) >= 8


def supports_truecolour(stream: object | None = None) -> bool:
    """Return whether ``stream`` looks like a true-colour TTY.

    Parameters
    ----------
    stream:
        Output stream, or ``sys.stdout`` when omitted.

    Returns
    -------
    bool
        ``True`` when ``COLORTERM`` is ``truecolor`` or ``24bit`` on a
        recognised TTY.
    """
    target = sys.stdout if stream is None else stream
    return _capability_depth(target) >= 24


class _ConsoleKernel(Protocol):
    """The kernel32 calls used to enable virtual terminal processing."""

    def GetStdHandle(self, standard_handle: int) -> int:
        """Return a standard console handle."""
        raise NotImplementedError

    def GetConsoleMode(self, handle: int, mode: object) -> int:
        """Read the console mode into ``mode``."""
        raise NotImplementedError

    def SetConsoleMode(self, handle: int, mode: int) -> int:
        """Set the console mode."""
        raise NotImplementedError


def _windows_kernel32() -> _ConsoleKernel:
    import ctypes

    if sys.platform != "win32":
        raise OSError("Windows console access is unavailable on this platform")
    return cast(_ConsoleKernel, cast(object, ctypes.windll.kernel32))


def enable_virtual_terminal(stream: object | None = None) -> bool:
    """Enable Windows virtual terminal processing on a console stream.

    Importing the package does not call this function. On platforms other
    than Windows it returns ``False`` and does not touch the console.

    Parameters
    ----------
    stream:
        ``sys.stderr`` selects the standard-error console handle. Every
        other value, including ``None``, selects standard output.

    Returns
    -------
    bool
        ``True`` when the console mode was updated.

    Examples
    --------
    >>> from lupaxa.ansicolour import enable_virtual_terminal
    >>> isinstance(enable_virtual_terminal(), bool)
    True
    """
    if sys.platform != "win32":
        return False
    import ctypes

    kernel = _windows_kernel32()
    handle_id = -12 if stream is sys.stderr else -11
    handle = kernel.GetStdHandle(handle_id)
    if handle in {0, -1}:
        return False
    mode = ctypes.c_uint()
    if kernel.GetConsoleMode(handle, ctypes.byref(mode)) == 0:
        return False
    enable_vt = 0x0004
    return kernel.SetConsoleMode(handle, mode.value | enable_vt) != 0
