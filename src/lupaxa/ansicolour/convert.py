"""Colour conversion between hexadecimal, RGB, and the xterm palette.

The first 16 colours of a real terminal follow the user's theme. These
helpers use a fixed reference palette (the classic xterm / VGA values for
indices 0–15, the standard 6×6×6 cube, and the standard greyscale ramp).
They do not read the terminal's actual palette.
"""

from __future__ import annotations

from functools import lru_cache

from lupaxa.ansicolour.codes import require_range, require_rgb

_HEX_DIGITS = frozenset("0123456789abcdefABCDEF")
_CUBE_LEVELS = (0, 95, 135, 175, 215, 255)
_ANSI16: tuple[tuple[int, int, int], ...] = (
    (0, 0, 0),
    (128, 0, 0),
    (0, 128, 0),
    (128, 128, 0),
    (0, 0, 128),
    (128, 0, 128),
    (0, 128, 128),
    (192, 192, 192),
    (128, 128, 128),
    (255, 0, 0),
    (0, 255, 0),
    (255, 255, 0),
    (0, 0, 255),
    (255, 0, 255),
    (0, 255, 255),
    (255, 255, 255),
)


@lru_cache(maxsize=1)
def reference_palette() -> tuple[tuple[int, int, int], ...]:
    """Return the 256-colour reference palette.

    Indices 0–15 are the standard and bright colours. Indices 16–231 are
    the 6×6×6 RGB cube using components ``(0, 95, 135, 175, 215, 255)``.
    Indices 232–255 are the greyscale ramp from ``(8, 8, 8)`` to
    ``(238, 238, 238)`` in steps of 10.

    Returns
    -------
    tuple[tuple[int, int, int], ...]
        256 RGB triples. The tuple is built once and reused.
    """
    colours: list[tuple[int, int, int]] = list(_ANSI16)
    for red in _CUBE_LEVELS:
        for green in _CUBE_LEVELS:
            for blue in _CUBE_LEVELS:
                colours.append((red, green, blue))
    for step in range(24):
        level = 8 + 10 * step
        colours.append((level, level, level))
    return tuple(colours)


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    """Convert a hexadecimal colour to RGB.

    Accepted forms are ``#RRGGBB``, ``RRGGBB``, ``#RGB``, and ``RGB``.
    Letters are case-insensitive. A three-digit value expands each digit
    (``#F80`` becomes ``#FF8800``). Alpha-channel forms are rejected.

    Parameters
    ----------
    value:
        Hexadecimal colour string.

    Returns
    -------
    tuple[int, int, int]
        Red, green, and blue components in the range 0..255.

    Raises
    ------
    TypeError
        If ``value`` is not a string.
    ValueError
        If ``value`` is not one of the supported hexadecimal forms.

    Examples
    --------
    >>> hex_to_rgb("#F80")
    (255, 136, 0)
    """
    if type(value) is not str:
        raise TypeError(f"hexadecimal colour must be a string, not {type(value).__name__}")
    text = value[1:] if value.startswith("#") else value
    if len(text) == 3:
        text = "".join(character * 2 for character in text)
    if len(text) != 6 or any(character not in _HEX_DIGITS for character in text):
        raise ValueError(f"invalid hexadecimal colour: {value!r}")
    return (int(text[0:2], 16), int(text[2:4], 16), int(text[4:6], 16))


def rgb_to_hex(red: int, green: int, blue: int) -> str:
    """Convert RGB components to an uppercase ``#RRGGBB`` string.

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
        Uppercase hexadecimal colour with a leading ``#``.

    Raises
    ------
    TypeError
        If a component is not an integer. Boolean values are rejected.
    ValueError
        If a component is outside 0..255.

    Examples
    --------
    >>> rgb_to_hex(255, 136, 0)
    '#FF8800'
    """
    red_i, green_i, blue_i = require_rgb(red, green, blue)
    return f"#{red_i:02X}{green_i:02X}{blue_i:02X}"


def ansi16_to_rgb(index: int) -> tuple[int, int, int]:
    """Return the reference RGB triple for a standard colour index.

    Parameters
    ----------
    index:
        Palette index from 0 to 15 inclusive.

    Returns
    -------
    tuple[int, int, int]
        Reference red, green, and blue components.

    Raises
    ------
    TypeError
        If ``index`` is not an integer.
    ValueError
        If ``index`` is outside 0..15.
    """
    number = require_range(index, "ANSI16 colour index", 15)
    return _ANSI16[number]


def ansi256_to_rgb(index: int) -> tuple[int, int, int]:
    """Return the reference RGB triple for a 256-colour index.

    Parameters
    ----------
    index:
        Palette index from 0 to 255 inclusive.

    Returns
    -------
    tuple[int, int, int]
        Reference red, green, and blue components.

    Raises
    ------
    TypeError
        If ``index`` is not an integer.
    ValueError
        If ``index`` is outside 0..255.
    """
    number = require_range(index, "ANSI256 colour index", 255)
    return reference_palette()[number]


def _nearest(red: int, green: int, blue: int, palette: tuple[tuple[int, int, int], ...]) -> int:
    best_index = 0
    best_distance: int | None = None
    for index, (palette_red, palette_green, palette_blue) in enumerate(palette):
        distance = (red - palette_red) ** 2 + (green - palette_green) ** 2 + (blue - palette_blue) ** 2
        if best_distance is None or distance < best_distance:
            best_distance = distance
            best_index = index
    return best_index


def rgb_to_ansi16(red: int, green: int, blue: int) -> int:
    """Return the nearest standard-palette index for an RGB colour.

    Distance is squared Euclidean RGB distance against the 16-colour
    reference palette. Equal distances select the lowest index.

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
    int
        An index from 0 to 15.

    Raises
    ------
    TypeError
        If a component is not an integer.
    ValueError
        If a component is outside 0..255.
    """
    red_i, green_i, blue_i = require_rgb(red, green, blue)
    return _nearest(red_i, green_i, blue_i, _ANSI16)


def rgb_to_ansi256(red: int, green: int, blue: int) -> int:
    """Return the nearest 256-colour index for an RGB colour.

    Distance is squared Euclidean RGB distance against the full reference
    palette. Equal distances select the lowest index. The result is
    deterministic.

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
    int
        An index from 0 to 255.

    Raises
    ------
    TypeError
        If a component is not an integer.
    ValueError
        If a component is outside 0..255.
    """
    red_i, green_i, blue_i = require_rgb(red, green, blue)
    return _nearest(red_i, green_i, blue_i, reference_palette())
