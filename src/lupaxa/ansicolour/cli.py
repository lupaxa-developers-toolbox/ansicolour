"""Command-line interface for ``ansicolour``."""

from __future__ import annotations

import argparse
import sys

from lupaxa.ansicolour.colours import BG, FG
from lupaxa.ansicolour.detect import (
    colour_depth,
    configuration,
    enable_virtual_terminal,
    enabled,
    formatting_enabled,
    supports_256,
    supports_colour,
    supports_truecolour,
)
from lupaxa.ansicolour.effects import gradient, rainbow
from lupaxa.ansicolour.font import Font
from lupaxa.ansicolour.format import colour
from lupaxa.ansicolour.hyperlink import link
from lupaxa.ansicolour.style import Style
from lupaxa.ansicolour.textutil import ljust, strip, visible_length
from lupaxa.ansicolour.underline import Underline
from lupaxa.ansicolour.version import __version__

_STYLE_FLAGS: tuple[tuple[str, str, str], ...] = (
    ("bold", "bold", Style.BOLD),
    ("dim", "dim", Style.DIM),
    ("italic", "italic", Style.ITALIC),
    ("underline", "underline", Style.UNDERLINE),
    ("double-underline", "double_underline", Style.DOUBLE_UNDERLINE),
    ("blink", "blink", Style.BLINK),
    ("flash", "flash", Style.FLASH),
    ("rapid-blink", "rapid_blink", Style.RAPID_BLINK),
    ("rapid-flash", "rapid_flash", Style.RAPID_FLASH),
    ("reverse", "reverse", Style.REVERSE),
    ("hidden", "hidden", Style.HIDDEN),
    ("strikethrough", "strikethrough", Style.STRIKETHROUGH),
    ("framed", "framed", Style.FRAMED),
    ("encircled", "encircled", Style.ENCIRCLED),
    ("overline", "overline", Style.OVERLINE),
    ("superscript", "superscript", Style.SUPERSCRIPT),
    ("subscript", "subscript", Style.SUBSCRIPT),
)

_UNDERLINE_STYLES = {
    "none": Underline.NONE,
    "single": Underline.SINGLE,
    "double": Underline.DOUBLE,
    "curly": Underline.CURLY,
    "dotted": Underline.DOTTED,
    "dashed": Underline.DASHED,
}

_FONTS = {
    "default": Font.DEFAULT,
    "alt_1": Font.ALT_1,
    "alt_2": Font.ALT_2,
    "alt_3": Font.ALT_3,
    "alt_4": Font.ALT_4,
    "alt_5": Font.ALT_5,
    "alt_6": Font.ALT_6,
    "alt_7": Font.ALT_7,
    "alt_8": Font.ALT_8,
    "alt_9": Font.ALT_9,
    "fraktur": Font.FRAKTUR,
}

_NAMED_INDEX = {
    "black": 0,
    "red": 1,
    "green": 2,
    "yellow": 3,
    "blue": 4,
    "magenta": 5,
    "purple": 5,
    "cyan": 6,
    "white": 7,
    "bright_black": 8,
    "grey": 8,
    "gray": 8,
    "bright_red": 9,
    "bright_green": 10,
    "bright_yellow": 11,
    "bright_blue": 12,
    "bright_magenta": 13,
    "bright_cyan": 14,
    "bright_white": 15,
}

_PALETTE = (
    (0, "black", FG.BLACK, BG.BLACK),
    (1, "red", FG.RED, BG.RED),
    (2, "green", FG.GREEN, BG.GREEN),
    (3, "yellow", FG.YELLOW, BG.YELLOW),
    (4, "blue", FG.BLUE, BG.BLUE),
    (5, "magenta", FG.MAGENTA, BG.MAGENTA),
    (6, "cyan", FG.CYAN, BG.CYAN),
    (7, "white", FG.WHITE, BG.WHITE),
    (8, "bright black", FG.BRIGHT_BLACK, BG.BRIGHT_BLACK),
    (9, "bright red", FG.BRIGHT_RED, BG.BRIGHT_RED),
    (10, "bright green", FG.BRIGHT_GREEN, BG.BRIGHT_GREEN),
    (11, "bright yellow", FG.BRIGHT_YELLOW, BG.BRIGHT_YELLOW),
    (12, "bright blue", FG.BRIGHT_BLUE, BG.BRIGHT_BLUE),
    (13, "bright magenta", FG.BRIGHT_MAGENTA, BG.BRIGHT_MAGENTA),
    (14, "bright cyan", FG.BRIGHT_CYAN, BG.BRIGHT_CYAN),
    (15, "bright white", FG.BRIGHT_WHITE, BG.BRIGHT_WHITE),
)

_STYLE_DEMO = (
    ("bold", Style.BOLD),
    ("dim", Style.DIM),
    ("italic", Style.ITALIC),
    ("underline", Style.UNDERLINE),
    ("double underline", Style.DOUBLE_UNDERLINE),
    ("reverse", Style.REVERSE),
    ("hidden", Style.HIDDEN),
    ("strikethrough", Style.STRIKETHROUGH),
    ("framed", Style.FRAMED),
    ("encircled", Style.ENCIRCLED),
    ("overline", Style.OVERLINE),
    ("superscript", Style.SUPERSCRIPT),
    ("subscript", Style.SUBSCRIPT),
)

_BLINK_DEMO = (
    ("blink", Style.BLINK),
    ("rapid blink", Style.RAPID_BLINK),
)


class Options(argparse.Namespace):
    """Typed view of the command-line arguments."""

    fg: str | None = None
    bg: str | None = None
    underline_colour: str | None = None
    underline_style: str | None = None
    font: str | None = None
    bold: bool = False
    dim: bool = False
    italic: bool = False
    underline: bool = False
    double_underline: bool = False
    blink: bool = False
    flash: bool = False
    rapid_blink: bool = False
    rapid_flash: bool = False
    reverse: bool = False
    hidden: bool = False
    strikethrough: bool = False
    framed: bool = False
    encircled: bool = False
    overline: bool = False
    superscript: bool = False
    subscript: bool = False
    gradient: list[str] | None = None
    rainbow: bool = False
    background_effect: bool = False
    saturation: float | None = None
    brightness: float | None = None
    offset: float | None = None
    link: str | None = None
    strip: bool = False
    length: bool = False
    no_reset: bool = False
    fallback: bool = False
    no_newline: bool = False
    no_colour: bool = False
    force_colour: bool = False
    palette: bool = False
    palette256: bool = False
    styles: bool = False
    underlines: bool = False
    fonts: bool = False
    demo: bool = False
    detect: bool = False
    include_blink: bool = False
    text: list[str] = []


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ansicolour",
        description="Apply ANSI colours, text styles, and formatting to terminal output.",
    )
    _ = parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    _ = parser.add_argument("--fg", help="Foreground colour (name, index, hex, or R,G,B).")
    _ = parser.add_argument("--bg", help="Background colour (name, index, hex, or R,G,B).")
    _ = parser.add_argument("--underline-colour", help="Underline colour. Does not enable underlining by itself.")
    _ = parser.add_argument("--underline-style", help="Underline style: none, single, double, curly, dotted, dashed.")
    _ = parser.add_argument("--font", help="Alternative font: default, alt-1..alt-9, or fraktur.")
    for flag, _dest, _sequence in _STYLE_FLAGS:
        _ = parser.add_argument(f"--{flag}", action="store_true", help=f"Apply the {flag} attribute.")
    _ = parser.add_argument("--gradient", nargs=2, metavar=("START", "END"), help="Colour text with a gradient.")
    _ = parser.add_argument("--rainbow", action="store_true", help="Colour text across the hue spectrum.")
    _ = parser.add_argument("--background-effect", action="store_true", help="Apply the gradient or rainbow to the background.")
    _ = parser.add_argument("--saturation", type=float, help="Rainbow saturation from 0.0 to 1.0.")
    _ = parser.add_argument("--brightness", type=float, help="Rainbow brightness from 0.0 to 1.0.")
    _ = parser.add_argument("--offset", type=float, help="Rainbow hue offset as a fraction of a turn.")
    _ = parser.add_argument("--link", metavar="URL", help="Wrap the text in an OSC 8 hyperlink.")
    _ = parser.add_argument("--strip", action="store_true", help="Strip ANSI sequences from the input.")
    _ = parser.add_argument("--length", action="store_true", help="Print the visible display width of the input.")
    _ = parser.add_argument("--no-reset", action="store_true", help="Do not append a reset sequence.")
    _ = parser.add_argument("--fallback", action="store_true", help="Adapt colours to the detected colour depth.")
    _ = parser.add_argument("--no-newline", action="store_true", help="Do not add a trailing newline.")
    colour_mode = parser.add_mutually_exclusive_group()
    _ = colour_mode.add_argument("--no-colour", action="store_true", help="Disable colour and hyperlink formatting.")
    _ = colour_mode.add_argument("--force-colour", action="store_true", help="Emit formatting even when detection is off.")
    demos = parser.add_mutually_exclusive_group()
    _ = demos.add_argument("--palette", action="store_true", help="Show the 16 standard and bright colours.")
    _ = demos.add_argument("--palette256", action="store_true", help="Show all 256 indexed colours.")
    _ = demos.add_argument("--styles", action="store_true", help="Show text attributes. Blink is omitted unless --include-blink is set.")
    _ = demos.add_argument("--underlines", action="store_true", help="Show underline styles and colours.")
    _ = demos.add_argument("--fonts", action="store_true", help="Show alternative font sequences.")
    _ = demos.add_argument("--demo", action="store_true", help="Show samples with the CLI flags and library call for each.")
    _ = demos.add_argument("--detect", action="store_true", help="Report terminal colour detection.")
    _ = parser.add_argument("--include-blink", action="store_true", help="Include blinking attributes in demonstrations.")
    _ = parser.add_argument("text", nargs="*", help="Text to format. Read stdin when omitted and stdin is not a terminal.")
    return parser


def _fold(value: str) -> str:
    return value.strip().lower().replace("-", "_")


def _is_hex(text: str) -> bool:
    if len(text) not in {3, 6}:
        return False
    if len(text) <= 3 and text.isdigit() and int(text) <= 255:
        return False
    return all(character in "0123456789abcdefABCDEF" for character in text)


def _namespace_colour(channel: str, red: int, green: int, blue: int) -> str:
    if channel == "fg":
        return FG.rgb(red, green, blue)
    if channel == "bg":
        return BG.rgb(red, green, blue)
    return Underline.rgb(red, green, blue)


def _namespace_index(channel: str, number: int) -> str:
    if channel == "fg":
        return FG.index(number)
    if channel == "bg":
        return BG.index(number)
    return Underline.index(number)


def _named_constant(channel: str, name: str) -> str | None:
    if channel == "ul":
        index = _NAMED_INDEX.get(name)
        if index is None:
            return None
        return Underline.index(index)
    namespace = FG if channel == "fg" else BG
    value = getattr(namespace, name.upper(), None)
    if type(value) is str:
        return value
    return None


def parse_colour(value: str, channel: str) -> str:
    """Parse a CLI colour into an ANSI sequence.

    Parameters
    ----------
    value:
        A colour name, ``default``, an index, a hexadecimal colour, or
        comma-separated RGB components.
    channel:
        ``fg``, ``bg``, or ``ul``.

    Returns
    -------
    str
        The ANSI sequence for that colour.

    Raises
    ------
    ValueError
        If the colour cannot be parsed.
    """
    text = value.strip()
    if text == "":
        raise ValueError("colour value must not be empty")
    folded = _fold(text)
    if folded == "default":
        if channel == "ul":
            return Underline.DEFAULT
        return FG.DEFAULT if channel == "fg" else BG.DEFAULT
    if "," in text:
        parts = [part.strip() for part in text.split(",")]
        if len(parts) != 3:
            raise ValueError(f"invalid RGB colour: {value!r}")
        try:
            red, green, blue = (int(part) for part in parts)
        except ValueError as exc:
            raise ValueError(f"invalid RGB colour: {value!r}") from exc
        return _namespace_colour(channel, red, green, blue)
    if text.startswith("#") or _is_hex(text):
        if channel == "fg":
            return FG.hex(text)
        if channel == "bg":
            return BG.hex(text)
        return Underline.hex(text)
    if text.isdigit():
        number = int(text)
        if len(text) <= 3 and number <= 255:
            return _namespace_index(channel, number)
        raise ValueError(f"invalid colour index: {value!r}")
    named = _named_constant(channel, folded)
    if named is not None:
        return named
    raise ValueError(f"unknown colour: {value!r}")


def _force(args: Options) -> bool | None:
    if args.no_colour:
        return False
    if args.force_colour:
        return True
    return None


def _read_text(args: Options) -> str | None:
    if args.text:
        return " ".join(args.text)
    if not sys.stdin.isatty():
        return sys.stdin.read()
    return None


def _emit(text: str, *, newline: bool) -> None:
    if newline and not text.endswith("\n"):
        _ = sys.stdout.write(text + "\n")
        return
    _ = sys.stdout.write(text)


def _demo_selected(args: Options) -> bool:
    return any((args.palette, args.palette256, args.styles, args.underlines, args.fonts, args.demo, args.detect))


def _style_choices(args: Options) -> tuple[tuple[bool, str], ...]:
    return (
        (args.bold, Style.BOLD),
        (args.dim, Style.DIM),
        (args.italic, Style.ITALIC),
        (args.underline, Style.UNDERLINE),
        (args.double_underline, Style.DOUBLE_UNDERLINE),
        (args.blink, Style.BLINK),
        (args.flash, Style.FLASH),
        (args.rapid_blink, Style.RAPID_BLINK),
        (args.rapid_flash, Style.RAPID_FLASH),
        (args.reverse, Style.REVERSE),
        (args.hidden, Style.HIDDEN),
        (args.strikethrough, Style.STRIKETHROUGH),
        (args.framed, Style.FRAMED),
        (args.encircled, Style.ENCIRCLED),
        (args.overline, Style.OVERLINE),
        (args.superscript, Style.SUPERSCRIPT),
        (args.subscript, Style.SUBSCRIPT),
    )


def _style_selected(args: Options) -> bool:
    return any(selected for selected, _sequence in _style_choices(args))


def _formatting_selected(args: Options) -> bool:
    return any(
        (
            args.fg,
            args.bg,
            args.underline_colour,
            args.underline_style,
            args.font,
            args.gradient,
            args.rainbow,
            args.background_effect,
            args.link,
            args.saturation is not None,
            args.brightness is not None,
            args.offset is not None,
            args.no_reset,
            args.fallback,
            args.no_colour,
            args.force_colour,
            _style_selected(args),
        )
    )


def _validate(parser: argparse.ArgumentParser, args: Options) -> None:
    if args.superscript and args.subscript:
        parser.error("--superscript and --subscript cannot be combined")
    if args.gradient and args.rainbow:
        parser.error("--gradient and --rainbow cannot be combined")
    if args.strip and args.length:
        parser.error("--strip and --length cannot be combined")
    if (args.strip or args.length) and _formatting_selected(args):
        parser.error("--strip and --length cannot be combined with formatting options")
    if args.background_effect and not (args.gradient or args.rainbow):
        parser.error("--background-effect requires --gradient or --rainbow")
    if (args.saturation is not None or args.brightness is not None or args.offset is not None) and not args.rainbow:
        parser.error("--saturation, --brightness, and --offset require --rainbow")
    if args.include_blink and not _demo_selected(args):
        parser.error("--include-blink requires a demonstration mode")
    if _demo_selected(args) and (args.text or _formatting_selected(args) or args.strip or args.length):
        parser.error("demonstration modes cannot be combined with input text or formatting options")
    if (args.gradient or args.rainbow) and args.background_effect and args.bg:
        parser.error("--bg conflicts with a background effect")
    if (args.gradient or args.rainbow) and not args.background_effect and args.fg:
        parser.error("--fg conflicts with a foreground effect")


def _style_codes(args: Options) -> list[str]:
    codes: list[str] = []
    if args.font:
        key = _fold(args.font)
        sequence = _FONTS.get(key)
        if sequence is None:
            raise ValueError(f"unknown font: {args.font!r}")
        codes.append(sequence)
    if args.underline_style:
        key = _fold(args.underline_style)
        sequence = _UNDERLINE_STYLES.get(key)
        if sequence is None:
            raise ValueError(f"unknown underline style: {args.underline_style!r}")
        codes.append(sequence)
    for selected, sequence in _style_choices(args):
        if selected:
            codes.append(sequence)
    return codes


def _paint(args: Options, text: str) -> str:
    force = _force(args)
    reset = not args.no_reset
    codes = _style_codes(args)
    if args.bg and not ((args.gradient or args.rainbow) and args.background_effect):
        codes.append(parse_colour(args.bg, "bg"))
    if args.fg and not ((args.gradient or args.rainbow) and not args.background_effect):
        codes.append(parse_colour(args.fg, "fg"))
    if args.underline_colour:
        codes.append(parse_colour(args.underline_colour, "ul"))
    if args.gradient:
        body = gradient(
            text,
            args.gradient[0],
            args.gradient[1],
            background=args.background_effect,
            reset=False,
            force=force,
            fallback=args.fallback,
        )
    elif args.rainbow:
        body = rainbow(
            text,
            saturation=1.0 if args.saturation is None else args.saturation,
            brightness=1.0 if args.brightness is None else args.brightness,
            offset=0.0 if args.offset is None else args.offset,
            background=args.background_effect,
            reset=False,
            force=force,
            fallback=args.fallback,
        )
    else:
        body = text
    if codes:
        body = colour(body, *codes, reset=False, force=force, fallback=args.fallback)
    if args.link:
        body = link(body, args.link, force=force)
    if reset and formatting_enabled(force) and body != text:
        body += Style.RESET
    return body


def _swatch(text: str, *codes: str, force: bool | None) -> str:
    return colour(text, *codes, force=force)


def _show_palette(force: bool | None) -> None:
    for index, name, foreground, background in _PALETTE:
        sample = _swatch("    ", foreground, background, force=force)
        print(f"{index:3}  {name:<16} {sample}")


def _show_palette256(force: bool | None) -> None:
    for row in range(16):
        pieces: list[str] = []
        for column in range(16):
            index = row * 16 + column
            pieces.append(_swatch(f"{index:3}", FG.index(index), force=force))
        print(" ".join(pieces))


def _show_styles(force: bool | None, include_blink: bool) -> None:
    entries = list(_STYLE_DEMO)
    if include_blink:
        entries.extend(_BLINK_DEMO)
    for name, sequence in entries:
        print(f"{name:<18} {_swatch(name, sequence, force=force)}")


def _show_underlines(force: bool | None) -> None:
    for name, sequence in _UNDERLINE_STYLES.items():
        print(f"{name:<8} {_swatch('underline', sequence, Underline.hex('#FF0000'), force=force)}")


def _show_fonts(force: bool | None) -> None:
    for name, sequence in _FONTS.items():
        print(f"{name:<8} {_swatch('alternative font', sequence, force=force)}")


def _demo_entries(force: bool | None, include_blink: bool) -> list[tuple[str, str, str]]:
    rows = [
        (
            colour("Error", FG.RED, force=force),
            'ansicolour --fg red "Error"',
            'colour("Error", FG.RED)',
        ),
        (
            colour("Success", FG.GREEN, force=force),
            'ansicolour --fg green "Success"',
            'colour("Success", FG.GREEN)',
        ),
        (
            colour("Warning", FG.YELLOW, Style.BOLD, force=force),
            'ansicolour --fg yellow --bold "Warning"',
            'colour("Warning", FG.YELLOW, Style.BOLD)',
        ),
        (
            colour("Hello", FG.BRIGHT_WHITE, BG.BLUE, Style.BOLD, force=force),
            'ansicolour --fg bright-white --bg blue --bold "Hello"',
            'colour("Hello", FG.BRIGHT_WHITE, BG.BLUE, Style.BOLD)',
        ),
        (
            colour("Critical", FG.WHITE, BG.RED, Style.BOLD, force=force),
            'ansicolour --fg white --bg red --bold "Critical"',
            'colour("Critical", FG.WHITE, BG.RED, Style.BOLD)',
        ),
        (
            colour("Index", FG.index(196), force=force),
            'ansicolour --fg 196 "Index"',
            'colour("Index", FG.index(196))',
        ),
        (
            colour("Hex", FG.hex("#FF8800"), force=force),
            'ansicolour --fg "#FF8800" "Hex"',
            'colour("Hex", FG.hex("#FF8800"))',
        ),
        (
            colour("RGB", FG.rgb(255, 128, 0), force=force),
            'ansicolour --fg 255,128,0 "RGB"',
            'colour("RGB", FG.rgb(255, 128, 0))',
        ),
        (
            colour("Bold", Style.BOLD, force=force),
            'ansicolour --bold "Bold"',
            'colour("Bold", Style.BOLD)',
        ),
        (
            colour("Dim", Style.DIM, force=force),
            'ansicolour --dim "Dim"',
            'colour("Dim", Style.DIM)',
        ),
        (
            colour("Italic", Style.ITALIC, force=force),
            'ansicolour --italic "Italic"',
            'colour("Italic", Style.ITALIC)',
        ),
        (
            colour("Underline", Style.UNDERLINE, force=force),
            'ansicolour --underline "Underline"',
            'colour("Underline", Style.UNDERLINE)',
        ),
        (
            colour("Strike", Style.STRIKETHROUGH, force=force),
            'ansicolour --strikethrough "Strike"',
            'colour("Strike", Style.STRIKETHROUGH)',
        ),
        (
            colour("Reverse", Style.REVERSE, force=force),
            'ansicolour --reverse "Reverse"',
            'colour("Reverse", Style.REVERSE)',
        ),
        (
            colour("Overline", Style.OVERLINE, force=force),
            'ansicolour --overline "Overline"',
            'colour("Overline", Style.OVERLINE)',
        ),
        (
            colour("Invalid", Underline.CURLY, Underline.hex("#FF0000"), force=force),
            'ansicolour --underline-style curly --underline-colour "#FF0000" "Invalid"',
            'colour("Invalid", Underline.CURLY, Underline.hex("#FF0000"))',
        ),
        (
            colour("Double", Underline.DOUBLE, force=force),
            'ansicolour --underline-style double "Double"',
            'colour("Double", Underline.DOUBLE)',
        ),
        (
            colour("Fraktur", Font.FRAKTUR, force=force),
            'ansicolour --font fraktur "Fraktur"',
            'colour("Fraktur", Font.FRAKTUR)',
        ),
        (
            gradient("Gradient", "#FF0000", "#0000FF", force=force),
            'ansicolour --gradient "#FF0000" "#0000FF" "Gradient"',
            'gradient("Gradient", "#FF0000", "#0000FF")',
        ),
        (
            rainbow("Rainbow", force=force),
            'ansicolour --rainbow "Rainbow"',
            'rainbow("Rainbow")',
        ),
        (
            rainbow("Backdrop", background=True, force=force),
            'ansicolour --rainbow --background-effect "Backdrop"',
            'rainbow("Backdrop", background=True)',
        ),
        (
            link("GitHub", "https://github.com", force=force),
            'ansicolour --link https://github.com "GitHub"',
            'link("GitHub", "https://github.com")',
        ),
        (
            link(colour("Docs", FG.GREEN, force=force), "https://github.com", force=force),
            'ansicolour --fg green --link https://github.com "Docs"',
            'link(colour("Docs", FG.GREEN), "https://github.com")',
        ),
    ]
    if include_blink:
        rows.extend(
            [
                (
                    colour("Blink", Style.BLINK, force=force),
                    'ansicolour --blink "Blink"',
                    'colour("Blink", Style.BLINK)',
                ),
                (
                    colour("Rapid", Style.RAPID_BLINK, force=force),
                    'ansicolour --rapid-blink "Rapid"',
                    'colour("Rapid", Style.RAPID_BLINK)',
                ),
            ]
        )
    return rows


def _show_demo(force: bool | None, include_blink: bool) -> None:
    rows = _demo_entries(force, include_blink)
    demo_width = max([len("Demo"), *(visible_length(rendered) for rendered, _flags, _call in rows)])
    flags_width = max([len("CLI flags"), *(len(flags) for _rendered, flags, _call in rows)])
    call_width = max([len("Library call"), *(len(call) for _rendered, _flags, call in rows)])
    rule = f"+{'-' * (demo_width + 2)}+{'-' * (flags_width + 2)}+{'-' * (call_width + 2)}+"
    print("from lupaxa.ansicolour import BG, FG, Font, Style, Underline, colour, gradient, link, rainbow")
    print()
    print(rule)
    print(f"| {'Demo':<{demo_width}} | {'CLI flags':<{flags_width}} | {'Library call':<{call_width}} |")
    print(rule)
    for rendered, flags, call in rows:
        print(f"| {ljust(rendered, demo_width)} | {flags:<{flags_width}} | {call:<{call_width}} |")
    print(rule)


def _show_detect() -> None:
    import os

    print(f"stdout tty: {sys.stdout.isatty()}")
    print(f"colour enabled: {enabled()}")
    print(f"colour depth: {colour_depth()}")
    print(f"supports colour: {supports_colour()}")
    print(f"supports 256: {supports_256()}")
    print(f"supports truecolour: {supports_truecolour()}")
    print(f"configuration: {configuration()}")
    for name in ("NO_COLOR", "FORCE_COLOR", "CLICOLOR", "CLICOLOR_FORCE", "TERM", "COLORTERM"):
        value = os.environ.get(name)
        print(f"{name}: {'' if value is None else value}")


def _run(args: Options, parser: argparse.ArgumentParser) -> int:
    _validate(parser, args)
    force = _force(args)
    if sys.platform == "win32" and force is not False:
        _ = enable_virtual_terminal()
    if args.palette:
        _show_palette(force)
        return 0
    if args.palette256:
        _show_palette256(force)
        return 0
    if args.styles:
        _show_styles(force, args.include_blink)
        return 0
    if args.underlines:
        _show_underlines(force)
        return 0
    if args.fonts:
        _show_fonts(force)
        return 0
    if args.demo:
        _show_demo(force, args.include_blink)
        return 0
    if args.detect:
        _show_detect()
        return 0
    text = _read_text(args)
    if text is None:
        parser.print_usage(sys.stderr)
        return 2
    if args.strip:
        _emit(strip(text), newline=not args.no_newline)
        return 0
    if args.length:
        _emit(str(visible_length(text)), newline=not args.no_newline)
        return 0
    _emit(_paint(args, text), newline=not args.no_newline)
    return 0


def main(argv: list[str] | None = None) -> int:
    """Run the ``ansicolour`` command.

    Parameters
    ----------
    argv:
        Arguments excluding the program name. ``None`` reads ``sys.argv``.

    Returns
    -------
    int
        ``0`` on success, ``2`` for invalid arguments or input, and ``1``
        for an unexpected runtime failure.

    Library functions do not call :func:`sys.exit`. This command returns a
    status code. ``python -m lupaxa.ansicolour`` exits with that code.
    """
    parser = _parser()
    try:
        options = Options()
        _ = parser.parse_args(argv, namespace=options)
        return _run(options, parser)
    except SystemExit as exc:
        code = exc.code
        if code is None:
            return 0
        if type(code) is int:
            return code
        return 2
    except ValueError as exc:
        print(f"ansicolour: error: {exc}", file=sys.stderr)
        return 2
    except BrokenPipeError:
        return 0
    except OSError as exc:
        print(f"ansicolour: error: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"ansicolour: error: {exc}", file=sys.stderr)
        return 1
