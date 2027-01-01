# Camina

This is an opinionated batteries included modern editor with tight git
integration.

(This is AI generated and the code is still somewhat sloppy, but the
ideas around diff edge navigation and redo/undo are nice GUI ideas
worth stealing.)

Even though camina currently has no scripting language, it is still
extensible by hooking up to external tools via a simple wizard.

In the future I will be experimenting with some more significant
departures from emacs and stealing tricks from other editors (and
renaming to camina an moving to renamed repo).

What follows is AI generated README.md which I will hopefully get
around to cleaning up.

# AI Written Content Below

A lightweight terminal text editor written in
[Blood](https://github.com/anomalyco/blood) with Emacs keybindings and
fuzzy pop-up palettes.

## Features

- Emacs keybindings (`C-x` / `M-g` prefixes, `ESC` as Meta, `C-g`
  cancel, kill ring, mark/region, undo/redo)
- Fuzzy pop-up command palette (`M-x`), buffer switcher (`C-x b`), and
  file picker (`C-x C-f`)
- Multiple buffers with a clickable tab bar, line numbers, modeline,
  and Dark/Light themes
- Major modes (Markdown, Text, Fundamental, and source modes) with
  `M-q` paragraph filling for Markdown/Text buffers
- Syntax highlighting for Blood, Rust, Python, JS/TS, C/C++, Shell,
  JSON, SQL, YAML/TOML, Swift, Kotlin, and Diff
- Incremental search (`C-s` / `C-r`), go-to-line (`M-g g`), CRLF
  preservation, bracketed paste, and mouse support
- Basic Git integration: cached `git diff` gutter markers (`+`, `~`,
  `-`), `M-x git-diff`, and `M-x git-status`
- System clipboard sync for Wayland/X11/macOS/WSL (with Python
  GTK3/Tkinter fallback on Linux when `wl-copy`/`xclip`/`xsel` are
  absent, plus OSC 52 write fallback): integrates with
  `M-w`/`C-w`/`C-k`/`C-y` (including prompt yanking), plus
  `M-x clipboard-copy` and `M-x clipboard-paste`

## Build & Run

Requires the [Blood](https://github.com/anomalyco/blood) toolchain:

```sh
blood build camina.main -o camina
./camina [option ...] [+LINE[:COL]] [file ...]
```

### CLI Options

- `-h`, `--help` — show usage and exit
- `-V`, `--version` — show version information and exit
- `-q`, `--no-init-file` — skip loading `~/.camina.json`
- `--config=FILE` / `--init-file=FILE` — load config from `FILE`
- `--theme=NAME` — override theme preset
- `--line-numbers` / `--no-line-numbers` — show or hide line numbers
- `--fill-column=N` — set `M-q` fill column (`20..400`)
- `--no-mouse` / `--no-kitty` — disable mouse reporting or Kitty keyboard protocol
- `+LINE[:COL]` — open the next file at 1-based `LINE` (and optional `COL`)
- `--` — treat remaining arguments as file names

## Check & Test

```sh
blood check
blood test
```

## Keybindings

| Key | Action |
| --- | --- |
| `C-x C-f` | Open or create a file (`~` expansion, offers to create missing parent directories) |
| `C-x C-s` / `C-x C-w` | Save buffer / Save as |
| `C-x s` | Save all modified file buffers |
| `C-x b` / `C-x C-b` / `C-x k` | Switch buffer (fuzzy + `Tab`) / Kill buffer |
| `C-x Left` / `C-x Right` | Previous / next buffer |
| `C-x 2` / `C-x 1` | Split top/bottom (max 2 panes) / Keep active pane |
| `C-x o` / `C-x 0` | Switch pane / Close active pane |
| `M-x` | Command palette (includes theme, line-number, and `hl-line-mode` toggles) |
| `C-s` / `C-r` | Incremental search forward / backward |
| `M-g g` | Go to line |
| `C-f` `C-b` `C-n` `C-p` | Move cursor (arrows, `M-f`/`M-b` word, `C-a`/`C-e` line, `C-v`/`M-v` page, `M-<`/`M->` buffer) |
| `C-M-f` / `C-M-b` / `C-M-a` | Forward/backward s-expression / Beginning of defun |
| `C-l` | Recenter view (center / top / bottom) |
| `C-SPC` / `C-x h` | Set mark / Mark whole buffer |
| `C-k` / `C-w` / `M-w` / `C-y` | Kill line / Kill region / Copy region / Yank |
| `C-x r M-w` / `C-x r k` / `C-x r y` | Copy / Kill / Yank rectangle (`c` clear, `o` open, `d` delete) |
| `M-q` | Reflow paragraph in Markdown/Text modes |
| `C-/` (`C-_`, `C-x u`) / `M-_` | Undo / Redo |
| `C-g` | Cancel prefix, prompt, or mark |
| `C-x C-c` | Quit |

`ESC` works as a prefix for Meta (`M-`) bindings, and `C-j` acts as a
synonym for `RET`.

## Configuration (`~/.camina.json`)

Camina loads `~/.camina.json` automatically on startup if it exists. All fields are optional:

```json
{
  "theme": "catppuccin-mocha",
  "line_numbers": true,
  "gutter_tilde": false,
  "hl_line": true,
  "fill_column": 70,
  "colors": {
    "base": "#1e1e2e",
    "line_highlight": "#2a2b3d",
    "accent": "ansi:214",
    "keyword": "#cba6f7"
  },
  "keybindings": {
    "C-z": "undo",
    "C-c 2": "split-window-below",
    "C-x 2": null
  },
  "modes": {
    "python": {
      "tab_width": 4,
      "highlight_trailing_ws": true
    },
    "markdown": {
      "fill_column": 80,
      "line_numbers": false,
      "theme": "solarized-light"
    }
  }
}
```

- Built-in themes: `dark`, `light`, `catppuccin-mocha`,
  `gruvbox-dark`, `nord`, `solarized-dark`, `solarized-light`,
  `tokyo-night`
- Colors accept `#RRGGBB`, `#RGB`, `ansi:0..255`, or `default`
  (automatically adapted for 256-color and C16/Mono terminals)
- Keybindings accept single chords (`C-z`, `M-p`, `F5`, `C-M-f`) or
  two-chord sequences (`C-x r`, `C-c 2`); `null` or `""` unbinds
- Per-mode overrides under `modes` inherit global defaults unless set;
  supported fields are `tab_width` (`1..16`), `indent_with_tabs`,
  `fill_column` (`20..400`), `highlight_trailing_ws`, `line_numbers`,
  `hl_line`, and `theme`
- Use `M-x show-mode-settings`, `set-tab-width`,
  `toggle-indent-with-tabs`, `set-fill-column`, `toggle-trailing-ws`,
  and `reset-mode-settings` to inspect or override settings per buffer
- Use `M-x reload-config` to reload without restarting, or `M-x
  open-config` to edit `~/.camina.json`

## License

MIT — see [LICENSE](LICENSE).
