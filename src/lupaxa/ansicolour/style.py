"""ANSI text-attribute sequences.

Some attributes are not supported by every terminal. The library still
emits the defined sequence and does not emulate the missing glyph:

- ``RAPID_BLINK`` (SGR 6) is rarely implemented.
- ``DOUBLE_UNDERLINE`` (SGR 21) is widely treated as a second bold off
  switch. Prefer ``Underline.DOUBLE`` (``ESC[4:2m``) for a double underline.
- ``FRAMED`` and ``ENCIRCLED`` (SGR 51 and 52) are rarely implemented.
- ``SUPERSCRIPT`` and ``SUBSCRIPT`` (SGR 73 and 74) need a terminal that
  implements those private style codes.

Where ANSI shares one reset, the library keeps that behaviour.
``NORMAL_INTENSITY`` clears both bold and dim. ``NO_FRAME`` clears both
framed and encircled text. ``NORMAL_SCRIPT`` clears superscript and subscript.
"""

from __future__ import annotations

from typing import final

from lupaxa.ansicolour.codes import sgr


@final
class Style:
    """Select Graphic Rendition attributes and their resets.

    Aliases point at the same string as the canonical constant:

    - ``FLASH`` is ``BLINK``, ``RAPID_FLASH`` is ``RAPID_BLINK``,
      ``NO_FLASH`` is ``NO_BLINK``.
    - ``FAINT`` is ``DIM``, ``INVERSE`` is ``REVERSE``, ``CONCEAL`` is
      ``HIDDEN``, ``STRIKE`` is ``STRIKETHROUGH``.
    - ``NO_BOLD`` and ``NO_DIM`` are ``NORMAL_INTENSITY``.
    - ``NO_ENCIRCLE`` is ``NO_FRAME``.
    - ``NO_SUPERSCRIPT`` and ``NO_SUBSCRIPT`` are ``NORMAL_SCRIPT``.
    """

    RESET = sgr(0)
    BOLD = sgr(1)
    DIM = sgr(2)
    ITALIC = sgr(3)
    UNDERLINE = sgr(4)
    BLINK = sgr(5)
    RAPID_BLINK = sgr(6)
    REVERSE = sgr(7)
    HIDDEN = sgr(8)
    STRIKETHROUGH = sgr(9)
    DOUBLE_UNDERLINE = sgr(21)
    FRAMED = sgr(51)
    ENCIRCLED = sgr(52)
    OVERLINE = sgr(53)
    SUPERSCRIPT = sgr(73)
    SUBSCRIPT = sgr(74)
    NORMAL_INTENSITY = sgr(22)
    NO_ITALIC = sgr(23)
    NO_UNDERLINE = sgr(24)
    NO_BLINK = sgr(25)
    NO_REVERSE = sgr(27)
    NO_HIDDEN = sgr(28)
    NO_STRIKETHROUGH = sgr(29)
    NO_FRAME = sgr(54)
    NO_OVERLINE = sgr(55)
    NORMAL_SCRIPT = sgr(75)
    FLASH = BLINK
    RAPID_FLASH = RAPID_BLINK
    NO_FLASH = NO_BLINK
    FAINT = DIM
    INVERSE = REVERSE
    CONCEAL = HIDDEN
    STRIKE = STRIKETHROUGH
    NO_BOLD = NORMAL_INTENSITY
    NO_DIM = NORMAL_INTENSITY
    NO_ENCIRCLE = NO_FRAME
    NO_SUPERSCRIPT = NORMAL_SCRIPT
    NO_SUBSCRIPT = NORMAL_SCRIPT
