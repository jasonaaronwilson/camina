# emax

A lightweight terminal text editor written in [Blood](https://github.com/anomalyco/blood) with Emacs keybindings and fuzzy pop-up palettes.

## Features

- Emacs keybindings (`C-x` / `M-g` prefixes, `ESC` as Meta, `C-g` cancel, kill ring, mark/region, undo/redo)
- Fuzzy pop-up command palette (`M-x`), buffer switcher (`C-x b`), and file picker (`C-x C-f`)
- Multiple buffers with a clickable tab bar, line numbers, modeline, and Dark/Light themes
- Major modes (Markdown, Text, Fundamental, and source modes) with `M-q` paragraph filling for Markdown/Text buffers
- Syntax highlighting for Blood, Rust, Python, JS/TS, C/C++, Shell, JSON, SQL, YAML/TOML, Swift, Kotlin, and Diff
- Incremental search (`C-s` / `C-r`), go-to-line (`M-g g`), CRLF preservation, bracketed paste, and mouse support

## Build & Run

Requires the [Blood](https://github.com/anomalyco/blood) toolchain:

```sh
blood build emax.main -o emax
./emax [file ...]
```

## Check & Test

```sh
blood check
blood test
```

## Keybindings

| Key | Action |
| --- | --- |
| `C-x C-f` | Open or create a file |
| `C-x C-s` / `C-x C-w` | Save buffer / Save as |
| `C-x s` | Save all modified file buffers |
| `C-x b` / `C-x C-b` / `C-x k` | Switch buffer (fuzzy + `Tab`) / Kill buffer |
| `C-x Left` / `C-x Right` | Previous / next buffer |
| `C-x 2` / `C-x 1` | Split top/bottom (max 2 panes) / Keep active pane |
| `C-x o` / `C-x 0` | Switch pane / Close active pane |
| `M-x` | Command palette (includes theme & line-number toggles) |
| `C-s` / `C-r` | Incremental search forward / backward |
| `M-g g` | Go to line |
| `C-f` `C-b` `C-n` `C-p` | Move cursor (arrows, `M-f`/`M-b` word, `C-a`/`C-e` line, `C-v`/`M-v` page, `M-<`/`M->` buffer) |
| `C-l` | Recenter view (center / top / bottom) |
| `C-SPC` / `C-x h` | Set mark / Mark whole buffer |
| `C-k` / `C-w` / `M-w` / `C-y` | Kill line / Kill region / Copy region / Yank |
| `M-q` | Reflow paragraph in Markdown/Text modes |
| `C-/` (`C-_`) / `M-_` | Undo / Redo |
| `C-g` | Cancel prefix, prompt, or mark |
| `C-x C-c` | Quit |

`ESC` works as a prefix for Meta (`M-`) bindings.

## Files

- `main.blood` — Entry point and TUI runtime setup
- `state.blood` — Editor state, key/mouse/paste dispatch, file and buffer management
- `buffer.blood` — Document-backed text buffer, cursor motion, editing, undo/redo, and search
- `modes.blood` — Major mode detection and `M-q` paragraph filling for Markdown/Text buffers
- `view.blood` — TUI rendering (tab bar, gutter, syntax highlighting, modeline, palettes, minibuffer)
- `commands.blood` — Command palette registry (`M-x`)
- `editor_tests.blood` — Unit and headless TUI tests

## License

MIT — see [LICENSE](LICENSE).
