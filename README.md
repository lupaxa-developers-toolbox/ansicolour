<p align="center">
  <a href="https://github.com/lupaxa-developers-toolbox">
    <img src="https://raw.githubusercontent.com/the-lupaxa-project/brand-assets/master/logos/organisations/developers-toolbox/readme-logo.png" alt="Developers Toolbox" />
  </a>
</p>

<h1 align="center">Ansicolour</h1>

Apply ANSI colours, text styles, and formatting to terminal output. The library covers standard colours, 256-colour indexes, true colour, text attributes, underline styles, gradients, rainbows, and OSC 8 hyperlinks.

It is not a terminal user interface.

The PyPI name is `lupaxa-ansicolour`. The import path is `lupaxa.ansicolour`. The console script is `ansicolour`. `lupaxa` is a namespace package.

> **Note:** Colour support is separate from text attributes. A terminal can report true colour and still leave a style undrawn.
> Strikethrough, italic, dim, blink, overline, framed text, encircled text, superscript, and subscript are common gaps.
> So are alternative fonts, and curly, dotted, or dashed underlines.
>
> Ansicolour still emits the sequence. The terminal decides whether to draw it. `--detect` reports colour depth, not which attributes are drawn.

## Installation

```bash
pip install lupaxa-ansicolour
```

Requires Python 3.11 or newer. There are no runtime dependencies.

From a checkout of this repository:

```bash
pip install -e .
ansicolour --fg green "Hello"
```

`python -m lupaxa.ansicolour` runs the same command.

## Quick Start

```python
from lupaxa.ansicolour import FG, Style, colour

print(colour("Hello", FG.RED, Style.BOLD))
```

Raw constants always contain their escape sequence. `colour()` follows the terminal and `NO_COLOR` / `FORCE_COLOR` unless you pass `force=True`.

## Command-Line Examples

These commands write to standard output. Run them in a colour terminal. Add `--force-colour` when the output is piped and you still want the sequences.

### Named Colours

```bash
ansicolour --fg red "Error"
ansicolour --fg green "Success"
ansicolour --fg yellow "Warning"
ansicolour --fg bright-white --bg blue "Hello"
ansicolour --fg grey "Grey alias"
ansicolour --fg purple "Purple alias"
ansicolour --fg default "Default foreground"
```

Names are case-insensitive. Hyphens and underscores are the same, so `--fg bright_white` matches `--fg bright-white`.

### Indexed, Hexadecimal, and RGB Colours

```bash
ansicolour --fg 196 "Indexed colour"
ansicolour --bg 240 --fg white "Indexed background"
ansicolour --fg "#FF8800" "Hex colour"
ansicolour --fg FF8800 "Hex without a hash"
ansicolour --fg F80 "Short hex"
ansicolour --fg 255,128,0 "RGB colour"
```

A bare number from 0 to 255 is a palette index. `#RGB`, `RGB`, `#RRGGBB`, and `RRGGBB` are hexadecimal.

### Text Styles

```bash
ansicolour --bold "Bold"
ansicolour --dim "Dim"
ansicolour --italic "Italic"
ansicolour --underline "Underlined"
ansicolour --reverse "Reversed"
ansicolour --strikethrough "Struck through"
ansicolour --overline "Overlined"
ansicolour --fg yellow --bold --underline "Warning"
ansicolour --fg white --bg red --bold "Critical"
```

Flags combine. `--superscript` and `--subscript` cannot be used together.

```bash
ansicolour --superscript "Raised"
ansicolour --subscript "Lowered"
```

Blink is available, and it is left out of the style demonstration unless you ask for it:

```bash
ansicolour --blink "Blink"
ansicolour --styles
ansicolour --styles --include-blink
```

### Underlines and Fonts

```bash
ansicolour --underline-style single "Single"
ansicolour --underline-style double "Double"
ansicolour --underline-style curly "Curly"
ansicolour --underline-style dotted "Dotted"
ansicolour --underline-style dashed "Dashed"
ansicolour --fg white --underline-style curly --underline-colour "#FF0000" "Invalid syntax"
ansicolour --font fraktur "Fraktur"
ansicolour --font alt-1 "Alternative font"
ansicolour --underlines
ansicolour --fonts
```

An underline colour does not turn underlining on by itself. Pass `--underline` or `--underline-style` as well.

### Gradients and Rainbows

```bash
ansicolour --gradient "#FF0000" "#0000FF" "Hello, colourful world"
ansicolour --gradient 255,0,0 0,0,255 "RGB endpoints"
ansicolour --rainbow "Hello, World"
ansicolour --rainbow --background-effect "Rainbow background"
ansicolour --rainbow --saturation 0.7 --brightness 1 --offset 0.25 "Shifted rainbow"
ansicolour --gradient "#FF0000" "#0000FF" --bg black --bold "Gradient with a background"
```

`--gradient` and `--rainbow` cannot be combined. A foreground effect conflicts with `--fg`. A background effect conflicts with `--bg`.

### Hyperlinks

```bash
ansicolour --link https://github.com/lupaxa-developers-toolbox/ansicolour "Ansicolour"
ansicolour --fg green --link https://github.com "GitHub"
```

The link is an OSC 8 sequence. Terminals that do not implement it show the display text.

### Standard Input

```bash
echo "Hello" | ansicolour --fg green
printf 'one\ntwo\n' | ansicolour --fg yellow
```

Positional words are joined with a single space. With no words, a pipe is read in full and existing line breaks stay. A trailing newline that is already present is not duplicated.

```bash
ansicolour --fg green "Hello from arguments"
ansicolour --fg green --no-newline "No extra newline"
```

### Utilities

```bash
ansicolour --length "Hello"
printf '\033[31mHello\033[0m' | ansicolour --strip
printf '\033[31mHello\033[0m' | ansicolour --length
ansicolour --fg "#FF00AA" --fallback "Nearest available colour"
ansicolour --fg red --no-colour "Plain text"
ansicolour --fg red --force-colour "Forced colour"
ansicolour --no-reset --fg red "Red left on"
```

`--strip` and `--length` read the original input and cannot be combined with formatting. `--no-colour` and `--force-colour` cannot be combined.

### Demonstrations

```bash
ansicolour --demo
ansicolour --demo --include-blink
ansicolour --palette
ansicolour --palette256
ansicolour --detect
ansicolour --version
ansicolour --help
```

`--demo` prints a table. Each row is the live sample, the command that produces it, and the matching library call. `--include-blink` adds the blink rows.

Strikethrough, overline, fraktur, and curly underlines can look plain on a terminal that does not draw those attributes.

`--palette` prints the 16 standard and bright colours. `--palette256` prints every indexed colour.

`--detect` reports whether stdout is a terminal, whether colour is enabled, the colour depth, and the relevant environment variables.

## Development

```bash
make init
make python-install-dev
make python-check
```

`make python-check` runs Ruff, mypy, and pytest. `make python-test-cov` adds a coverage report.

<a href="https://github.com/the-lupaxa-project">
  <img src="https://raw.githubusercontent.com/the-lupaxa-project/brand-assets/master/logos/components/footer-for-child-orgs.svg" alt="The Lupaxa Project Footer" width="100%" />
</a>
