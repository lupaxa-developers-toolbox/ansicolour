"""Foreground and background gradients and rainbow text.

Whitespace and newlines are left uncoloured. Existing ANSI input is rejected.
Combining marks stay with their base character. A full Unicode grapheme
segmentation is not performed.
"""

from __future__ import annotations

import colorsys

from lupaxa.ansicolour.adapt import adapt
from lupaxa.ansicolour.codes import require_rgb
from lupaxa.ansicolour.colours import BG, FG
from lupaxa.ansicolour.convert import hex_to_rgb
from lupaxa.ansicolour.detect import adaptation_depth, formatting_enabled
from lupaxa.ansicolour.style import Style
from lupaxa.ansicolour.textutil import clusters, has_ansi


def _endpoint(value: str | tuple[int, int, int]) -> tuple[int, int, int]:
    if type(value) is str:
        return hex_to_rgb(value)
    if type(value) is tuple and len(value) == 3:
        return require_rgb(value[0], value[1], value[2])
    raise TypeError("colour must be a hexadecimal string or an RGB tuple")


def _lerp(start: tuple[int, int, int], end: tuple[int, int, int], index: int, count: int) -> tuple[int, int, int]:
    if count <= 1:
        return start
    blend = index / (count - 1)
    red = round(start[0] + (end[0] - start[0]) * blend)
    green = round(start[1] + (end[1] - start[1]) * blend)
    blue = round(start[2] + (end[2] - start[2]) * blend)
    return (red, green, blue)


def _colourable(cluster: str) -> bool:
    return not cluster.isspace()


def _paint(
    text: str,
    colours: list[tuple[int, int, int]],
    *,
    background: bool,
    reset: bool,
    force: bool | None,
    fallback: bool,
) -> str:
    if not formatting_enabled(force):
        return text
    depth = adaptation_depth(force) if fallback else None
    namespace = BG if background else FG
    rendered: list[str] = []
    colour_index = 0
    painted = False
    for cluster in clusters(text):
        if not _colourable(cluster):
            rendered.append(cluster)
            continue
        sequence = namespace.rgb(*colours[colour_index])
        colour_index += 1
        if depth is not None:
            sequence = adapt(sequence, depth=depth)
        if sequence:
            rendered.append(sequence)
            painted = True
        rendered.append(cluster)
    result = "".join(rendered)
    if reset and painted:
        result += Style.RESET
    return result


def _reject_ansi(text: str) -> None:
    if has_ansi(text):
        raise ValueError("text already contains ANSI escape sequences")


def gradient(
    text: str,
    start: str | tuple[int, int, int],
    end: str | tuple[int, int, int],
    *,
    background: bool = False,
    reset: bool = True,
    force: bool | None = None,
    fallback: bool = False,
) -> str:
    """Colour successive characters with a linear RGB gradient.

    Parameters
    ----------
    text:
        Text to colour. Must not already contain ANSI sequences.
    start:
        Start colour as a hexadecimal string or an ``(red, green, blue)`` tuple.
    end:
        End colour in the same form.
    background:
        Colour the background instead of the foreground.
    reset:
        Append ``Style.RESET`` when any colour was applied.
    force:
        Overrides automatic and global colour settings for this call.
    fallback:
        Adapt each colour to the active colour depth.

    Returns
    -------
    str
        The coloured text. An empty string returns an empty string. A single
        colourable character uses ``start``. Identical endpoints produce a
        uniform colour. Whitespace and newlines are preserved without codes.

    Raises
    ------
    TypeError
        If ``text`` or a colour has the wrong type.
    ValueError
        If a colour is invalid or ``text`` already contains ANSI sequences.

    Examples
    --------
    >>> from lupaxa.ansicolour import gradient
    >>> gradient("ab", "#FF0000", "#0000FF", force=True).startswith("\\x1b[38;2;255;0;0m")
    True
    """
    if type(text) is not str:
        raise TypeError(f"text must be a string, not {type(text).__name__}")
    start_rgb = _endpoint(start)
    end_rgb = _endpoint(end)
    _reject_ansi(text)
    if text == "":
        return ""
    count = sum(1 for cluster in clusters(text) if _colourable(cluster))
    colours = [_lerp(start_rgb, end_rgb, index, count) for index in range(count)]
    return _paint(text, colours, background=background, reset=reset, force=force, fallback=fallback)


def _unit_interval(value: object, label: str) -> float:
    if type(value) is not int and type(value) is not float:
        raise TypeError(f"{label} must be a number, not {type(value).__name__}")
    number = float(value)
    if number < 0.0 or number > 1.0:
        raise ValueError(f"{label} {number} is outside 0.0..1.0")
    return number


def _real(value: object, label: str) -> float:
    if type(value) is not int and type(value) is not float:
        raise TypeError(f"{label} must be a number, not {type(value).__name__}")
    return float(value)


def rainbow(
    text: str,
    *,
    saturation: float = 1.0,
    brightness: float = 1.0,
    offset: float = 0.0,
    background: bool = False,
    reset: bool = True,
    force: bool | None = None,
    fallback: bool = False,
) -> str:
    """Colour successive characters across the HSV hue spectrum.

    Parameters
    ----------
    text:
        Text to colour. Must not already contain ANSI sequences.
    saturation:
        HSV saturation from 0.0 to 1.0.
    brightness:
        HSV value from 0.0 to 1.0.
    offset:
        Hue rotation as a fraction of a full turn. Values wrap.
    background:
        Colour the background instead of the foreground.
    reset:
        Append ``Style.RESET`` when any colour was applied.
    force:
        Overrides automatic and global colour settings for this call.
    fallback:
        Adapt each colour to the active colour depth.

    Returns
    -------
    str
        The coloured text. Whitespace and newlines are preserved.

    Raises
    ------
    TypeError
        If ``text`` or a numeric parameter has the wrong type.
    ValueError
        If saturation or brightness is outside 0.0..1.0, or ``text`` already
        contains ANSI sequences.

    Examples
    --------
    >>> from lupaxa.ansicolour import rainbow
    >>> rainbow("Hi", force=True) != "Hi"
    True
    """
    if type(text) is not str:
        raise TypeError(f"text must be a string, not {type(text).__name__}")
    saturation_value = _unit_interval(saturation, "saturation")
    brightness_value = _unit_interval(brightness, "brightness")
    hue_offset = _real(offset, "offset") % 1.0
    _reject_ansi(text)
    if text == "":
        return ""
    count = sum(1 for cluster in clusters(text) if _colourable(cluster))
    colours: list[tuple[int, int, int]] = []
    for index in range(count):
        hue = (hue_offset + (index / count if count else 0.0)) % 1.0
        red, green, blue = colorsys.hsv_to_rgb(hue, saturation_value, brightness_value)
        colours.append((round(red * 255), round(green * 255), round(blue * 255)))
    return _paint(text, colours, background=background, reset=reset, force=force, fallback=fallback)
