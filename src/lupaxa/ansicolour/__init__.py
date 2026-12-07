"""Public exports for ``lupaxa.ansicolour``.

Importing this package does not print, does not read standard input, and
does not change terminal settings.
"""

from __future__ import annotations

from lupaxa.ansicolour.adapt import adapt
from lupaxa.ansicolour.colours import BG, FG
from lupaxa.ansicolour.convert import (
    ansi16_to_rgb,
    ansi256_to_rgb,
    hex_to_rgb,
    rgb_to_ansi16,
    rgb_to_ansi256,
    rgb_to_hex,
)
from lupaxa.ansicolour.detect import (
    auto,
    colour_depth,
    configuration,
    disable,
    enable,
    enable_virtual_terminal,
    enabled,
    supports_256,
    supports_colour,
    supports_truecolour,
)
from lupaxa.ansicolour.effects import gradient, rainbow
from lupaxa.ansicolour.font import Font
from lupaxa.ansicolour.format import colour, compose
from lupaxa.ansicolour.hyperlink import link
from lupaxa.ansicolour.style import Style
from lupaxa.ansicolour.textutil import center, centre, has_ansi, ljust, rjust, strip, truncate, visible_length, wrap
from lupaxa.ansicolour.underline import Underline
from lupaxa.ansicolour.version import __version__, get_version

__all__ = [
    "BG",
    "FG",
    "Font",
    "Style",
    "Underline",
    "__version__",
    "adapt",
    "ansi16_to_rgb",
    "ansi256_to_rgb",
    "auto",
    "center",
    "centre",
    "colour",
    "colour_depth",
    "compose",
    "configuration",
    "disable",
    "enable",
    "enable_virtual_terminal",
    "enabled",
    "get_version",
    "gradient",
    "has_ansi",
    "hex_to_rgb",
    "link",
    "ljust",
    "rainbow",
    "rgb_to_ansi16",
    "rgb_to_ansi256",
    "rgb_to_hex",
    "rjust",
    "strip",
    "supports_256",
    "supports_colour",
    "supports_truecolour",
    "truncate",
    "visible_length",
    "wrap",
]
