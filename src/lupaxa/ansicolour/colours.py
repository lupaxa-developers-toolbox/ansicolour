"""Foreground and background ANSI colour sequences.

Constants are ordinary strings. They can be concatenated, interpolated,
and printed directly. They always contain the escape sequence, including
when high-level colour output is disabled.
"""

from __future__ import annotations

from typing import final

from lupaxa.ansicolour.codes import require_range, require_rgb, sgr, sgr_params
from lupaxa.ansicolour.convert import hex_to_rgb


@final
class FG:
    """Foreground colour sequences.

    Standard colours use SGR 30–37. Bright colours use SGR 90–97.
    ``DEFAULT`` uses SGR 39 and resets only the foreground.
    ``GREY`` and ``GRAY`` are ``BRIGHT_BLACK``. ``PURPLE`` is ``MAGENTA``.

    ``index``, ``rgb``, and ``hex`` build 256-colour and true-colour
    sequences. Invalid values raise; they are never clamped.
    """

    BLACK = sgr(30)
    RED = sgr(31)
    GREEN = sgr(32)
    YELLOW = sgr(33)
    BLUE = sgr(34)
    MAGENTA = sgr(35)
    CYAN = sgr(36)
    WHITE = sgr(37)
    BRIGHT_BLACK = sgr(90)
    BRIGHT_RED = sgr(91)
    BRIGHT_GREEN = sgr(92)
    BRIGHT_YELLOW = sgr(93)
    BRIGHT_BLUE = sgr(94)
    BRIGHT_MAGENTA = sgr(95)
    BRIGHT_CYAN = sgr(96)
    BRIGHT_WHITE = sgr(97)
    DEFAULT = sgr(39)
    GREY = BRIGHT_BLACK
    GRAY = BRIGHT_BLACK
    PURPLE = MAGENTA

    @staticmethod
    def index(number: int) -> str:
        """Return the 256-colour foreground sequence for ``number``.

        Parameters
        ----------
        number:
            Palette index from 0 to 255 inclusive.

        Returns
        -------
        str
            ``ESC[38;5;Nm``.

        Raises
        ------
        TypeError
            If ``number`` is not an integer. Boolean values are rejected.
        ValueError
            If ``number`` is outside 0..255.

        Examples
        --------
        >>> FG.index(196)
        '\\x1b[38;5;196m'
        """
        value = require_range(number, "colour index", 255)
        return sgr_params(38, 5, value)

    @staticmethod
    def rgb(red: int, green: int, blue: int) -> str:
        """Return the true-colour foreground sequence for an RGB triple.

        Parameters
        ----------
        red:
            Red component, 0..255.
        green:
            Green component, 0..255.
        blue:
            Blue component, 0..255.

        Returns
        -------
        str
            ``ESC[38;2;R;G;Bm``.

        Raises
        ------
        TypeError
            If a component is not an integer. Boolean values are rejected.
        ValueError
            If a component is outside 0..255.
        """
        red_i, green_i, blue_i = require_rgb(red, green, blue)
        return sgr_params(38, 2, red_i, green_i, blue_i)

    @staticmethod
    def hex(value: str) -> str:
        """Return the true-colour foreground sequence for a hexadecimal colour.

        Parameters
        ----------
        value:
            ``#RRGGBB``, ``RRGGBB``, ``#RGB``, or ``RGB``.

        Returns
        -------
        str
            The same sequence ``FG.rgb`` would return for the expanded colour.

        Raises
        ------
        TypeError
            If ``value`` is not a string.
        ValueError
            If ``value`` is not a supported hexadecimal colour.
        """
        red, green, blue = hex_to_rgb(value)
        return sgr_params(38, 2, red, green, blue)


@final
class BG:
    """Background colour sequences.

    Standard colours use SGR 40–47. Bright colours use SGR 100–107.
    ``DEFAULT`` uses SGR 49 and resets only the background.
    ``GREY`` and ``GRAY`` are ``BRIGHT_BLACK``. ``PURPLE`` is ``MAGENTA``.
    """

    BLACK = sgr(40)
    RED = sgr(41)
    GREEN = sgr(42)
    YELLOW = sgr(43)
    BLUE = sgr(44)
    MAGENTA = sgr(45)
    CYAN = sgr(46)
    WHITE = sgr(47)
    BRIGHT_BLACK = sgr(100)
    BRIGHT_RED = sgr(101)
    BRIGHT_GREEN = sgr(102)
    BRIGHT_YELLOW = sgr(103)
    BRIGHT_BLUE = sgr(104)
    BRIGHT_MAGENTA = sgr(105)
    BRIGHT_CYAN = sgr(106)
    BRIGHT_WHITE = sgr(107)
    DEFAULT = sgr(49)
    GREY = BRIGHT_BLACK
    GRAY = BRIGHT_BLACK
    PURPLE = MAGENTA

    @staticmethod
    def index(number: int) -> str:
        """Return the 256-colour background sequence for ``number``.

        Parameters
        ----------
        number:
            Palette index from 0 to 255 inclusive.

        Returns
        -------
        str
            ``ESC[48;5;Nm``.

        Raises
        ------
        TypeError
            If ``number`` is not an integer. Boolean values are rejected.
        ValueError
            If ``number`` is outside 0..255.
        """
        value = require_range(number, "colour index", 255)
        return sgr_params(48, 5, value)

    @staticmethod
    def rgb(red: int, green: int, blue: int) -> str:
        """Return the true-colour background sequence for an RGB triple.

        Parameters
        ----------
        red:
            Red component, 0..255.
        green:
            Green component, 0..255.
        blue:
            Blue component, 0..255.

        Returns
        -------
        str
            ``ESC[48;2;R;G;Bm``.

        Raises
        ------
        TypeError
            If a component is not an integer. Boolean values are rejected.
        ValueError
            If a component is outside 0..255.
        """
        red_i, green_i, blue_i = require_rgb(red, green, blue)
        return sgr_params(48, 2, red_i, green_i, blue_i)

    @staticmethod
    def hex(value: str) -> str:
        """Return the true-colour background sequence for a hexadecimal colour.

        Parameters
        ----------
        value:
            ``#RRGGBB``, ``RRGGBB``, ``#RGB``, or ``RGB``.

        Returns
        -------
        str
            The same sequence ``BG.rgb`` would return for the expanded colour.

        Raises
        ------
        TypeError
            If ``value`` is not a string.
        ValueError
            If ``value`` is not a supported hexadecimal colour.
        """
        red, green, blue = hex_to_rgb(value)
        return sgr_params(48, 2, red, green, blue)
