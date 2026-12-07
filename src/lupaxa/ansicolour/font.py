"""Alternative terminal font sequences.

SGR 10 selects the primary font. SGR 11–19 select alternative fonts.
SGR 20 selects Fraktur where the terminal implements it. This library
does not install, load, or manage font files. Terminals that do not
implement alternative fonts ignore the sequences.
"""

from __future__ import annotations

from typing import final

from lupaxa.ansicolour.codes import sgr


@final
class Font:
    """Alternative font select sequences (SGR 10–20)."""

    DEFAULT = sgr(10)
    ALT_1 = sgr(11)
    ALT_2 = sgr(12)
    ALT_3 = sgr(13)
    ALT_4 = sgr(14)
    ALT_5 = sgr(15)
    ALT_6 = sgr(16)
    ALT_7 = sgr(17)
    ALT_8 = sgr(18)
    ALT_9 = sgr(19)
    FRAKTUR = sgr(20)
