"""OSC 8 terminal hyperlinks.

The sequence is ``ESC]8;;URL ESC\\ TEXT ESC]8;; ESC\\``. Terminals that do
not implement OSC 8 show the display text and ignore the controls. Colour
support does not imply hyperlink support.
"""

from __future__ import annotations

from lupaxa.ansicolour.detect import formatting_enabled

_ST = "\x1b\\"


def _controls(value: str) -> bool:
    for char in value:
        code = ord(char)
        if code < 32 or code == 127 or 128 <= code <= 159:
            return True
    return False


def link(text: str, url: str, *, force: bool | None = None) -> str:
    """Wrap ``text`` in an OSC 8 terminal hyperlink.

    Parameters
    ----------
    text:
        Display text. It is not fetched or opened. OSC sequences in the
        text are rejected so they cannot close the hyperlink early.
    url:
        Link target. It is not contacted. Terminal control characters are
        rejected.
    force:
        Overrides automatic and global colour settings for this call.
        When formatting is disabled, the plain display text is returned.

    Returns
    -------
    str
        The hyperlink sequence, or ``text`` when formatting is disabled.

    Raises
    ------
    TypeError
        If ``text`` or ``url`` is not a string.
    ValueError
        If ``url`` is empty or contains a control character, or if ``text``
        contains an OSC sequence.

    Examples
    --------
    >>> from lupaxa.ansicolour import link
    >>> link("GitHub", "https://github.com", force=True).startswith("\\x1b]8;;https://github.com")
    True
    """
    if type(text) is not str:
        raise TypeError(f"text must be a string, not {type(text).__name__}")
    if type(url) is not str:
        raise TypeError(f"url must be a string, not {type(url).__name__}")
    if url == "":
        raise ValueError("url must not be empty")
    if _controls(url):
        raise ValueError("url contains a terminal control character")
    if "\x1b]" in text or "\x07" in text or _ST in text:
        raise ValueError("text contains an OSC sequence")
    if not formatting_enabled(force):
        return text
    return f"\x1b]8;;{url}{_ST}{text}\x1b]8;;{_ST}"
