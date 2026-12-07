"""ANSI-aware string measurement, alignment, truncation, and wrapping.

Display width uses the standard library. Combining marks add no width and
stay with the preceding character. East Asian wide and full-width
characters have width 2. Other printable characters have width 1, including
ordinary ASCII. Control characters, including newline and tab, have width
0. Emoji grapheme clusters and terminal-specific width tables are not
applied.

Wrapping and truncation track SGR attributes and OSC 8 hyperlinks. They
are not a terminal emulator: cursor movement and other non-presentation
controls are copied through and are not interpreted.
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass

_RESET = "\x1b[0m"


@dataclass(slots=True)
class Token:
    """One visible cluster or one complete ANSI sequence."""

    kind: str
    value: str
    width: int


def _char_width(char: str) -> int:
    if unicodedata.combining(char):
        return 0
    category = unicodedata.category(char)
    if category in {"Mn", "Me", "Cf"} or category.startswith("C"):
        return 0
    if unicodedata.east_asian_width(char) in {"W", "F"}:
        return 2
    return 1


def _cluster_width(cluster: str) -> int:
    return sum(_char_width(char) for char in cluster)


def clusters(text: str) -> list[str]:
    """Group combining marks with the preceding base character."""
    grouped: list[str] = []
    current = ""
    for char in text:
        if current and unicodedata.combining(char):
            current += char
        else:
            if current:
                grouped.append(current)
            current = char
    if current:
        grouped.append(current)
    return grouped


def _require_text(text: object) -> None:
    if type(text) is not str:
        raise TypeError(f"text must be a string, not {type(text).__name__}")


def tokenize(text: str) -> list[Token]:
    """Split ``text`` into text clusters and complete ANSI sequences.

    Incomplete CSI or OSC sequences stay in the text. They are not treated
    as recognised controls.
    """
    tokens: list[Token] = []
    plain: list[str] = []

    def flush_plain() -> None:
        if not plain:
            return
        chunk = "".join(plain)
        plain.clear()
        for cluster in clusters(chunk):
            tokens.append(Token("text", cluster, _cluster_width(cluster)))

    index = 0
    length = len(text)
    while index < length:
        if text[index] != "\x1b":
            plain.append(text[index])
            index += 1
            continue
        if index + 1 < length and text[index + 1] == "[":
            cursor = index + 2
            while cursor < length and not (0x40 <= ord(text[cursor]) <= 0x7E):
                cursor += 1
            if cursor < length:
                flush_plain()
                tokens.append(Token("csi", text[index : cursor + 1], 0))
                index = cursor + 1
                continue
        if index + 1 < length and text[index + 1] == "]":
            cursor = index + 2
            found = False
            while cursor < length:
                if text[cursor] == "\x07":
                    flush_plain()
                    tokens.append(Token("osc", text[index : cursor + 1], 0))
                    index = cursor + 1
                    found = True
                    break
                if text[cursor] == "\x1b" and cursor + 1 < length and text[cursor + 1] == "\\":
                    flush_plain()
                    tokens.append(Token("osc", text[index : cursor + 2], 0))
                    index = cursor + 2
                    found = True
                    break
                cursor += 1
            if found:
                continue
        plain.append(text[index])
        index += 1
    flush_plain()
    return tokens


def strip(text: str) -> str:
    """Remove recognised ANSI control sequences.

    Standard and extended SGR, colon-separated SGR parameters, other CSI
    sequences, and OSC sequences terminated by BEL or ST are removed.
    OSC 8 hyperlinks are included. Ordinary visible characters stay.

    Parameters
    ----------
    text:
        Text that may contain ANSI sequences.

    Returns
    -------
    str
        The visible text.

    Raises
    ------
    TypeError
        If ``text`` is not a string.

    Examples
    --------
    >>> from lupaxa.ansicolour import FG, Style, strip
    >>> strip(f"{FG.RED}Hello{Style.RESET}")
    'Hello'
    """
    _require_text(text)
    return "".join(token.value for token in tokenize(text) if token.kind == "text")


def has_ansi(text: str) -> bool:
    """Return whether ``text`` contains a recognised ANSI sequence.

    Parameters
    ----------
    text:
        Text to inspect.

    Returns
    -------
    bool
        ``True`` when a complete CSI or OSC sequence is present.

    Raises
    ------
    TypeError
        If ``text`` is not a string.
    """
    _require_text(text)
    return any(token.kind != "text" for token in tokenize(text))


def visible_length(text: str) -> int:
    """Return the estimated terminal display width of ``text``.

    ANSI sequences are excluded. See the module notes for Unicode width.

    Parameters
    ----------
    text:
        Text to measure.

    Returns
    -------
    int
        Display columns.

    Raises
    ------
    TypeError
        If ``text`` is not a string.

    Examples
    --------
    >>> from lupaxa.ansicolour import FG, visible_length
    >>> visible_length(f"{FG.RED}Hi")
    2
    """
    _require_text(text)
    return sum(token.width for token in tokenize(text))


def _require_width(width: object, *, minimum: int) -> int:
    if type(width) is not int:
        raise TypeError(f"width must be an integer, not {type(width).__name__}")
    if width < minimum:
        if minimum == 0:
            raise ValueError("width must not be negative")
        raise ValueError("width must be at least 1")
    return width


def _require_fill(fillchar: object) -> str:
    if type(fillchar) is not str or len(fillchar) != 1 or _char_width(fillchar) != 1:
        raise ValueError("fillchar must be a single character with display width 1")
    return fillchar


def _require_single_line(text: str) -> None:
    if any(char in text for char in "\n\r\t"):
        raise ValueError("alignment text must not contain newline, carriage return, or tab characters")


def ljust(text: str, width: int, fillchar: str = " ") -> str:
    """Pad ``text`` on the right to a visible width.

    Parameters
    ----------
    text:
        Single-line text. ANSI sequences are preserved and do not count
        toward ``width``.
    width:
        Target display width. Strings that are already wider are returned
        unchanged.
    fillchar:
        One printable character of display width 1.

    Returns
    -------
    str
        Left-aligned text.

    Raises
    ------
    TypeError
        If ``text`` or ``width`` has the wrong type.
    ValueError
        If ``width`` is negative, ``text`` contains a newline, carriage
        return, or tab, or ``fillchar`` is not a single width-1 character.
    """
    _require_text(text)
    _require_single_line(text)
    target = _require_width(width, minimum=0)
    fill = _require_fill(fillchar)
    padding = target - visible_length(text)
    if padding <= 0:
        return text
    return text + fill * padding


def rjust(text: str, width: int, fillchar: str = " ") -> str:
    """Pad ``text`` on the left to a visible width.

    Parameters
    ----------
    text:
        Single-line text. Existing ANSI sequences are preserved.
    width:
        Target display width.
    fillchar:
        One printable character of display width 1.

    Returns
    -------
    str
        Right-aligned text.

    Raises
    ------
    TypeError
        If ``text`` or ``width`` has the wrong type.
    ValueError
        If ``width`` is negative, ``text`` contains a newline, carriage
        return, or tab, or ``fillchar`` is not a single width-1 character.
    """
    _require_text(text)
    _require_single_line(text)
    target = _require_width(width, minimum=0)
    fill = _require_fill(fillchar)
    padding = target - visible_length(text)
    if padding <= 0:
        return text
    return fill * padding + text


def centre(text: str, width: int, fillchar: str = " ") -> str:
    """Pad ``text`` on both sides to a visible width.

    When the padding is odd, the extra character goes on the right, matching
    :meth:`str.center`.

    Parameters
    ----------
    text:
        Single-line text. Existing ANSI sequences are preserved.
    width:
        Target display width.
    fillchar:
        One printable character of display width 1.

    Returns
    -------
    str
        Centred text.

    Raises
    ------
    TypeError
        If ``text`` or ``width`` has the wrong type.
    ValueError
        If ``width`` is negative, ``text`` contains a newline, carriage
        return, or tab, or ``fillchar`` is not a single width-1 character.
    """
    _require_text(text)
    _require_single_line(text)
    target = _require_width(width, minimum=0)
    fill = _require_fill(fillchar)
    padding = target - visible_length(text)
    if padding <= 0:
        return text
    left = padding // 2
    right = padding - left
    return fill * left + text + fill * right


def center(text: str, width: int, fillchar: str = " ") -> str:
    """American English alias of :func:`centre`."""
    return centre(text, width, fillchar)


def _group_params(params: str) -> list[str]:
    if params == "":
        return ["0"]
    parts = params.split(";")
    groups: list[str] = []
    index = 0
    while index < len(parts):
        part = parts[index]
        head = part.split(":", 1)[0]
        if head in {"38", "48", "58"} and index + 1 < len(parts) and ":" not in part:
            mode = parts[index + 1].split(":", 1)[0]
            if mode == "5" and index + 2 < len(parts):
                groups.append(";".join(parts[index : index + 3]))
                index += 3
                continue
            if mode == "2" and index + 4 < len(parts):
                groups.append(";".join(parts[index : index + 5]))
                index += 5
                continue
        groups.append(part)
        index += 1
    return groups


def _resets_all(params: str) -> bool:
    return any(group in {"0", "00"} for group in _group_params(params))


def _only_reset(params: str) -> bool:
    groups = _group_params(params)
    return bool(groups) and all(group in {"0", "00"} for group in groups)


def _osc8_target(raw: str) -> str | None:
    body = raw[2:]
    if body.endswith("\x1b\\"):
        body = body[:-2]
    elif body.endswith("\x07"):
        body = body[:-1]
    if not body.startswith("8;"):
        return None
    rest = body[2:]
    if ";" not in rest:
        return ""
    _identifier, url = rest.split(";", 1)
    return url


class _State:
    def __init__(self) -> None:
        self.sgr: list[str] = []
        self.link: str | None = None

    def feed(self, token: Token) -> None:
        if token.kind == "csi" and token.value.endswith("m"):
            params = token.value[2:-1]
            if _resets_all(params):
                self.sgr.clear()
            if not _only_reset(params):
                self.sgr.append(token.value)
            return
        if token.kind == "osc":
            target = _osc8_target(token.value)
            if target is None:
                return
            self.link = target or None

    def prefix(self) -> str:
        parts = list(self.sgr)
        if self.link:
            parts.append(f"\x1b]8;;{self.link}\x1b\\")
        return "".join(parts)

    def suffix(self) -> str:
        parts: list[str] = []
        if self.link:
            parts.append("\x1b]8;;\x1b\\")
        if self.sgr:
            parts.append(_RESET)
        return "".join(parts)


def truncate(text: str, width: int, suffix: str = "") -> str:
    """Shorten ``text`` to a visible width.

    The suffix is included in ``width``. ANSI sequences are never split.
    Combining sequences stay intact. Active SGR formatting on the retained
    text is reset, and an open OSC 8 hyperlink is closed. The original
    string is returned when it already fits.

    Parameters
    ----------
    text:
        Text to truncate.
    width:
        Maximum display width, including ``suffix``. Negative widths are
        rejected.
    suffix:
        Text appended when truncation happens. Its visible width must not
        exceed ``width``.

    Returns
    -------
    str
        The original string, or the truncated string plus ``suffix``.

    Raises
    ------
    TypeError
        If ``text``, ``width``, or ``suffix`` has the wrong type.
    ValueError
        If ``width`` is negative or ``suffix`` is wider than ``width``.
    """
    _require_text(text)
    if type(suffix) is not str:
        raise TypeError(f"suffix must be a string, not {type(suffix).__name__}")
    target = _require_width(width, minimum=0)
    suffix_width = visible_length(suffix)
    if suffix_width > target:
        raise ValueError("suffix is wider than the requested width")
    if visible_length(text) <= target:
        return text
    budget = target - suffix_width
    state = _State()
    kept: list[str] = []
    used = 0
    for token in tokenize(text):
        if token.kind == "text":
            if used + token.width > budget:
                break
            kept.append(token.value)
            used += token.width
            continue
        if used >= budget and budget == 0:
            break
        if used > budget:
            break
        kept.append(token.value)
        state.feed(token)
    return "".join(kept) + state.suffix() + suffix


def _strip_trailing_spaces(line: list[Token]) -> list[Token]:
    end = len(line)
    while end > 0 and line[end - 1].kind == "text" and line[end - 1].value == " ":
        end -= 1
    return line[:end]


def _commit_word(lines: list[list[Token]], current: list[Token], current_width: int, word: list[Token], word_width: int, width: int) -> tuple[list[Token], int]:
    if not word:
        return current, current_width
    if word_width <= width and (current_width + word_width <= width or current_width == 0):
        current.extend(word)
        return current, current_width + word_width
    if word_width <= width:
        lines.append(_strip_trailing_spaces(current))
        return list(word), word_width
    if current_width > 0:
        lines.append(_strip_trailing_spaces(current))
        current = []
        current_width = 0
    for token in word:
        if token.kind != "text":
            current.append(token)
            continue
        if token.width > width:
            if current_width > 0:
                lines.append(_strip_trailing_spaces(current))
                current = []
                current_width = 0
            current.append(token)
            current_width += token.width
            continue
        if current_width + token.width > width and current_width > 0:
            lines.append(_strip_trailing_spaces(current))
            current = [token]
            current_width = token.width
            continue
        current.append(token)
        current_width += token.width
    return current, current_width


def _wrap_source(source: str, width: int, state: _State) -> list[str]:
    lines: list[list[Token]] = []
    current: list[Token] = []
    current_width = 0
    word: list[Token] = []
    word_width = 0
    for token in tokenize(source):
        if token.kind == "text" and token.value == " ":
            current, current_width = _commit_word(lines, current, current_width, word, word_width, width)
            word = []
            word_width = 0
            if current_width + token.width <= width:
                current.append(token)
                current_width += token.width
            else:
                lines.append(_strip_trailing_spaces(current))
                current = []
                current_width = 0
            continue
        word.append(token)
        word_width += token.width
    current, current_width = _commit_word(lines, current, current_width, word, word_width, width)
    if current or not lines:
        lines.append(_strip_trailing_spaces(current) if current else current)
    rendered: list[str] = []
    for line in lines:
        prefix = state.prefix()
        for token in line:
            state.feed(token)
        body = "".join(token.value for token in line)
        rendered.append(prefix + body + state.suffix())
    return rendered


def wrap(text: str, width: int = 80) -> list[str]:
    """Wrap ``text`` on visible display width.

    Breaks prefer spaces. A word longer than ``width`` is split between
    characters. Explicit newlines are preserved. ANSI sequences are never
    split. Each returned line closes an open hyperlink and resets active
    SGR formatting; the next line restores that formatting.

    Parameters
    ----------
    text:
        Text to wrap.
    width:
        Maximum display width of each line. Must be at least 1.

    Returns
    -------
    list[str]
        Wrapped lines, without newline characters. An empty input returns
        a list containing one empty string.

    Raises
    ------
    TypeError
        If ``text`` or ``width`` has the wrong type.
    ValueError
        If ``width`` is below 1.

    Examples
    --------
    >>> from lupaxa.ansicolour import wrap
    >>> wrap("hello world", 5)
    ['hello', 'world']
    """
    _require_text(text)
    target = _require_width(width, minimum=1)
    state = _State()
    lines: list[str] = []
    for source in text.split("\n"):
        lines.extend(_wrap_source(source, target, state))
    return lines
