"""Advanced underline styles and independent underline colours.

Kitty, VTE, and a few other terminals implement colon-parameter underline
styles and SGR 58 underline colour. Other terminals ignore the sequences.
Setting an underline colour does not turn underlining on.
"""

from __future__ import annotations

from typing import final

from lupaxa.ansicolour.codes import require_range, require_rgb, sgr, sgr_params
from lupaxa.ansicolour.convert import hex_to_rgb


@final
class Underline:
    """Underline style and colour sequences.

    ``NONE`` is SGR 24. ``SINGLE`` is SGR 4. ``DOUBLE``, ``CURLY``,
    ``DOTTED``, and ``DASHED`` use the ``ESC[4:Nm`` extension.
    ``DEFAULT`` is SGR 59, which restores the default underline colour
    without clearing the underline itself.
    """

    NONE = sgr(24)
    SINGLE = sgr(4)
    DOUBLE = "\x1b[4:2m"
    CURLY = "\x1b[4:3m"
    DOTTED = "\x1b[4:4m"
    DASHED = "\x1b[4:5m"
    DEFAULT = sgr(59)

    @staticmethod
    def index(number: int) -> str:
        """Return an indexed underline-colour sequence.

        Parameters
        ----------
        number:
            Palette index from 0 to 255 inclusive.

        Returns
        -------
        str
            ``ESC[58;5;Nm``.

        Raises
        ------
        TypeError
            If ``number`` is not an integer. Boolean values are rejected.
        ValueError
            If ``number`` is outside 0..255.
        """
        value = require_range(number, "colour index", 255)
        return sgr_params(58, 5, value)

    @staticmethod
    def rgb(red: int, green: int, blue: int) -> str:
        """Return a true-colour underline-colour sequence.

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
            ``ESC[58;2;R;G;Bm``.

        Raises
        ------
        TypeError
            If a component is not an integer. Boolean values are rejected.
        ValueError
            If a component is outside 0..255.
        """
        red_i, green_i, blue_i = require_rgb(red, green, blue)
        return sgr_params(58, 2, red_i, green_i, blue_i)

    @staticmethod
    def hex(value: str) -> str:
        """Return a true-colour underline-colour sequence for a hexadecimal colour.

        Parameters
        ----------
        value:
            ``#RRGGBB``, ``RRGGBB``, ``#RGB``, or ``RGB``.

        Returns
        -------
        str
            The same sequence ``Underline.rgb`` would return.

        Raises
        ------
        TypeError
            If ``value`` is not a string.
        ValueError
            If ``value`` is not a supported hexadecimal colour.
        """
        red, green, blue = hex_to_rgb(value)
        return sgr_params(58, 2, red, green, blue)
