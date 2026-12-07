"""Optional degradation of colour sequences to a shallower palette.

Raw constants are not adapted. Call :func:`adapt`, or pass ``fallback=True``
to :func:`lupaxa.ansicolour.colour`, when a sequence should be rewritten.
Non-colour attributes are kept unless the depth is zero. Underline colours
are omitted at standard ANSI depth because SGR 58 is not part of that set.
"""

from __future__ import annotations

import re

from lupaxa.ansicolour.convert import ansi256_to_rgb, rgb_to_ansi16, rgb_to_ansi256
from lupaxa.ansicolour.detect import colour_depth

_CSI_RE = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]")
_DEPTHS = frozenset({0, 4, 8, 24})


def _group_params(params: str) -> list[str]:
    if params == "":
        return ["0"]
    parts = params.split(";")
    groups: list[str] = []
    index = 0
    while index < len(parts):
        part = parts[index]
        head = part.split(":", 1)[0]
        if head in {"38", "48", "58"} and ":" in part:
            groups.append(part)
            index += 1
            continue
        if head in {"38", "48", "58"} and index + 1 < len(parts):
            mode = parts[index + 1].split(":", 1)[0]
            if mode == "5" and index + 2 < len(parts) and ":" not in parts[index + 1]:
                groups.append(";".join(parts[index : index + 3]))
                index += 3
                continue
            if mode == "2" and ":" in parts[index + 1]:
                groups.append(";".join(parts[index : index + 2]))
                index += 2
                continue
            if mode == "2" and index + 4 < len(parts):
                groups.append(";".join(parts[index : index + 5]))
                index += 5
                continue
        groups.append(part)
        index += 1
    return groups


def _channel_prefix(channel: str) -> str:
    return {"fg": "38", "bg": "48", "ul": "58"}[channel]


def _standard_param(channel: str, index: int) -> str:
    if channel == "fg":
        return str(30 + index if index < 8 else 90 + index - 8)
    if channel == "bg":
        return str(40 + index if index < 8 else 100 + index - 8)
    raise ValueError(channel)


def _parse_colour(group: str) -> tuple[str, str, int | None, tuple[int, int, int] | None] | None:
    if group.isdigit():
        number = int(group)
        if 30 <= number <= 37:
            return ("fg", "index16", number - 30, None)
        if 90 <= number <= 97:
            return ("fg", "index16", 8 + number - 90, None)
        if 40 <= number <= 47:
            return ("bg", "index16", number - 40, None)
        if 100 <= number <= 107:
            return ("bg", "index16", 8 + number - 100, None)
        if number == 39:
            return ("fg", "default", None, None)
        if number == 49:
            return ("bg", "default", None, None)
        if number == 59:
            return ("ul", "default", None, None)
        return None
    normalised = group.replace(":", ";")
    pieces = normalised.split(";")
    if len(pieces) < 3 or pieces[0] not in {"38", "48", "58"}:
        return None
    channel = {"38": "fg", "48": "bg", "58": "ul"}[pieces[0]]
    try:
        if pieces[1] == "5":
            return (channel, "index", int(pieces[2]), None)
        if pieces[1] == "2" and len(pieces) == 5:
            return (channel, "rgb", None, (int(pieces[2]), int(pieces[3]), int(pieces[4])))
        if pieces[1] == "2" and len(pieces) >= 6:
            return (channel, "rgb", None, (int(pieces[3]), int(pieces[4]), int(pieces[5])))
    except ValueError:
        return None
    return None


def _keep_colour(channel: str, kind: str, index: int | None, rgb: tuple[int, int, int] | None, depth: int, original: str) -> list[str] | None:
    if channel == "ul" and depth < 8:
        return None
    if kind == "default":
        return [original]
    if kind == "index16":
        return [original]
    if kind == "index":
        if index is None:
            return [original]
        if depth >= 8:
            return [original]
        red, green, blue = ansi256_to_rgb(max(0, min(255, index)))
        return [_standard_param(channel, rgb_to_ansi16(red, green, blue))]
    if kind == "rgb":
        if rgb is None:
            return [original]
        red, green, blue = rgb
        if depth >= 24:
            return [original]
        if depth >= 8:
            return [f"{_channel_prefix(channel)};5;{rgb_to_ansi256(red, green, blue)}"]
        if channel == "ul":
            return None
        return [_standard_param(channel, rgb_to_ansi16(red, green, blue))]
    return [original]


def _adapt_sgr(raw: str, depth: int) -> str:
    params = raw[2:-1]
    if depth == 0:
        return ""
    kept: list[str] = []
    for group in _group_params(params):
        try:
            parsed = _parse_colour(group)
        except ValueError:
            parsed = None
        if parsed is None:
            kept.append(group)
            continue
        channel, kind, index, rgb = parsed
        replacement = _keep_colour(channel, kind, index, rgb, depth, group)
        if replacement:
            kept.extend(replacement)
    if not kept:
        return ""
    return f"\x1b[{';'.join(kept)}m"


def adapt(codes: str, depth: int | None = None, stream: object | None = None) -> str:
    """Rewrite colour sequences for a terminal colour depth.

    Parameters
    ----------
    codes:
        A string of ANSI sequences, usually from :func:`compose` or a
        colour constant. Ordinary text in the string is preserved.
    depth:
        ``0``, ``4``, ``8``, or ``24``. Detected with :func:`colour_depth`
        when omitted.
    stream:
        Stream used when ``depth`` is omitted.

    Returns
    -------
    str
        Sequences suitable for ``depth``. Colour sequences are omitted at
        depth 0, together with non-colour attributes. True colour falls
        back to the nearest 256-colour or standard colour. Indexed colour
        falls back to the nearest standard colour. Underline colours are
        omitted below 256-colour depth.

    Raises
    ------
    TypeError
        If ``codes`` is not a string or ``depth`` is not an integer.
    ValueError
        If ``depth`` is not 0, 4, 8, or 24.

    Examples
    --------
    >>> from lupaxa.ansicolour import FG, adapt
    >>> adapt(FG.rgb(255, 0, 0), depth=4)
    '\\x1b[91m'
    """
    if type(codes) is not str:
        raise TypeError(f"codes must be a string, not {type(codes).__name__}")
    if depth is None:
        depth = colour_depth(stream)
    if type(depth) is not int:
        raise TypeError(f"depth must be an integer, not {type(depth).__name__}")
    if depth not in _DEPTHS:
        raise ValueError(f"colour depth {depth} is not 0, 4, 8, or 24")
    if depth == 24 or not codes:
        return codes
    pieces: list[str] = []
    cursor = 0
    for match in _CSI_RE.finditer(codes):
        pieces.append(codes[cursor : match.start()])
        sequence = match.group(0)
        if sequence.endswith("m"):
            pieces.append(_adapt_sgr(sequence, depth))
        elif depth != 0:
            pieces.append(sequence)
        cursor = match.end()
    pieces.append(codes[cursor:])
    return "".join(pieces)
