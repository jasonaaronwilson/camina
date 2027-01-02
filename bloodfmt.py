#!/usr/bin/env python3
"""Simple brace- and paren-based formatter with line wrapping for .blood files."""

import argparse
import re
import sys
from pathlib import Path

INDENT_UNIT = "    "  # 4 spaces
DEFAULT_MAX_WIDTH = 100

FN_SIG_RE = re.compile(r"^(?:pub\s+|priv\s+|async\s+|unsafe\s+|extern\s+)*fn\s+\w+\s*\(")
# Matches a line ending with a single assignment operator (e.g. `let x =` or `x +=`),
# excluding `==`, `!=`, `<=`, `>=`, and `=>`.
TRAILING_ASSIGN_RE = re.compile(r"(?<![=!<>])(?:<<|>>|[+\-*/%&|^])?=$")


def should_join_next(stripped: str) -> bool:
    """Return True if a line is a bare `return` or ends with an assignment operator."""
    if stripped == "return":
        return True
    if stripped.startswith(("//", "/*")):
        return False
    return bool(TRAILING_ASSIGN_RE.search(stripped))


def count_deltas(line: str, in_block_comment: bool) -> tuple[int, int, int, int, bool]:
    """Return (lead_braces, net_braces, lead_parens, net_parens, still_in_block_comment)."""
    i = 0
    n = len(line)
    in_string: str | None = None
    lead_braces = 0
    lead_parens = 0
    seen_code = False
    net_braces = 0
    net_parens = 0

    while i < n:
        ch = line[i]
        nxt = line[i + 1] if i + 1 < n else ""

        if in_block_comment:
            if ch == "*" and nxt == "/":
                in_block_comment = False
                i += 2
                continue
            i += 1
            continue

        if in_string:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == in_string:
                in_string = None
            i += 1
            continue

        if ch == "/" and nxt == "/":
            break
        if ch == "/" and nxt == "*":
            in_block_comment = True
            i += 2
            continue
        if ch in ('"', "'"):
            seen_code = True
            in_string = ch
            i += 1
            continue

        if not ch.isspace():
            if not seen_code:
                if ch == "}":
                    lead_braces += 1
                elif ch == ")":
                    lead_parens += 1
                else:
                    seen_code = True

            if ch == "{":
                net_braces += 1
            elif ch == "}":
                net_braces -= 1
            elif ch == "(":
                net_parens += 1
            elif ch == ")":
                net_parens -= 1

        i += 1

    return lead_braces, net_braces, lead_parens, net_parens, in_block_comment


def split_top_level_commas(text: str) -> list[str]:
    """Split text by commas that are not nested inside (), <>, [], {}, or strings."""
    parts: list[str] = []
    start = 0
    paren = bracket = brace = angle = 0
    in_string: str | None = None

    i = 0
    n = len(text)
    while i < n:
        ch = text[i]

        if in_string:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == in_string:
                in_string = None
            i += 1
            continue

        if ch in ('"', "'"):
            in_string = ch
        elif ch == "(":
            paren += 1
        elif ch == ")":
            paren = max(0, paren - 1)
        elif ch == "[":
            bracket += 1
        elif ch == "]":
            bracket = max(0, bracket - 1)
        elif ch == "{":
            brace += 1
        elif ch == "}":
            brace = max(0, brace - 1)
        elif ch == "<":
            angle += 1
        elif ch == ">" and not (i > 0 and text[i - 1] in ("-", "=")):
            # Ignore `->` and `=>` arrows when tracking generic angle brackets
            angle = max(0, angle - 1)
        elif ch == "," and paren == bracket == brace == angle == 0:
            part = text[start:i].strip()
            if part:
                parts.append(part)
            start = i + 1

        i += 1

    tail = text[start:].strip()
    if tail:
        parts.append(tail)
    return parts


def find_matching_paren(text: str, open_idx: int) -> int:
    """Return index of the matching ')' for '(' at open_idx, or -1 if not found."""
    depth = 0
    in_string: str | None = None
    i = open_idx
    n = len(text)

    while i < n:
        ch = text[i]
        if in_string:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == in_string:
                in_string = None
            i += 1
            continue

        if ch in ('"', "'"):
            in_string = ch
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return i

        i += 1

    return -1


def format_long_signature(content: str, base_indent: str, max_width: int) -> list[str] | None:
    """Format a single-line function signature over max_width onto one parameter per line."""
    if max_width <= 0 or len(base_indent) + len(content) <= max_width:
        return None
    if not FN_SIG_RE.match(content):
        return None

    open_idx = content.find("(")
    if open_idx == -1:
        return None

    close_idx = find_matching_paren(content, open_idx)
    if close_idx == -1:
        return None

    params_str = content[open_idx + 1 : close_idx].strip()
    if not params_str:
        return None

    params = split_top_level_commas(params_str)
    if len(params) < 2:
        return None

    prefix = content[: open_idx + 1]
    suffix = content[close_idx:]
    param_indent = base_indent + INDENT_UNIT

    result = [f"{base_indent}{prefix}"]
    for p in params:
        result.append(f"{param_indent}{p},")
    result.append(f"{base_indent}{suffix}")
    return result


def find_wrap_index(text: str, limit: int) -> int | None:
    """Find a safe split index <= limit outside strings and comments.

    Returns the index where the right-hand side starts, or None if no
    safe break point exists.
    """
    if len(text) <= limit:
        return None

    in_string: str | None = None
    best_delim = -1
    best_op = -1
    best_space = -1

    i = 0
    n = len(text)
    while i < n and i <= limit:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""

        if in_string:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == in_string:
                in_string = None
            i += 1
            continue

        if ch == "/" and nxt == "/":
            break
        if ch == "/" and nxt == "*":
            end = text.find("*/", i + 2)
            if end == -1:
                break
            i = end + 2
            continue
        if ch in ('"', "'"):
            in_string = ch
            i += 1
            continue

        if ch in (",", ";") and i + 1 < n:
            best_delim = i + 1
        elif ch.isspace():
            prev = text[:i].rstrip()
            # Never break right after `return`
            if prev == "return" or prev.endswith((" return", "\treturn")):
                i += 1
                continue
            best_space = i
            if prev.endswith(("&&", "||", "==", "!=", "<=", ">=", "->", "=>")):
                best_op = i
            elif prev and prev[-1] in ("+", "-", "*", "/", "=", "|", "&"):
                best_op = i

        i += 1

    for candidate in (best_delim, best_op, best_space):
        if candidate > 0:
            left = text[:candidate].rstrip()
            right = text[candidate:].lstrip()
            if left and right:
                return candidate

    return None


def wrap_line(content: str, base_indent: str, max_width: int) -> list[str]:
    """Wrap a single stripped line to fit within max_width if possible."""
    if max_width <= 0 or len(base_indent) + len(content) <= max_width:
        return [f"{base_indent}{content}"]

    sig_lines = format_long_signature(content, base_indent, max_width)
    if sig_lines is not None:
        return sig_lines

    cont_indent = base_indent + INDENT_UNIT
    lines: list[str] = []
    remaining = content
    current_indent = base_indent

    while remaining:
        available = max_width - len(current_indent)
        if len(remaining) <= available:
            lines.append(f"{current_indent}{remaining}")
            break

        split_at = find_wrap_index(remaining, available)
        if split_at is None:
            lines.append(f"{current_indent}{remaining}")
            break

        head = remaining[:split_at].rstrip()
        remaining = remaining[split_at:].lstrip()
        lines.append(f"{current_indent}{head}")
        current_indent = cont_indent

    return lines


def format_blood(source: str, max_width: int = DEFAULT_MAX_WIDTH) -> str:
    lines = source.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    out: list[str] = []
    indent = 0
    paren_indent = 0
    in_block_comment = False
    prev_blank = False

    idx = 0
    while idx < len(lines):
        stripped = lines[idx].strip()

        if not stripped:
            if not prev_blank and out:
                out.append("")
            prev_blank = True
            idx += 1
            continue

        # Join bare `return` or trailing assignment (`let x =`, `x +=`, ...)
        # with the next non-empty line, skipping blank lines.
        if not in_block_comment and should_join_next(stripped):
            lookahead = idx + 1
            while lookahead < len(lines) and not lines[lookahead].strip():
                lookahead += 1
            if lookahead < len(lines):
                nxt = lines[lookahead].strip()
                if nxt and not nxt.startswith(("}", "//")):
                    stripped = f"{stripped} {nxt}"
                    idx = lookahead

        prev_blank = False
        was_in_block_comment = in_block_comment
        lead_b, net_b, lead_p, net_p, in_block_comment = count_deltas(
            stripped, in_block_comment
        )

        line_b = max(0, indent - lead_b)
        line_p = max(0, paren_indent - lead_p)
        base_indent = INDENT_UNIT * (line_b + line_p)

        # Leave multi-line block comment lines unwrapped to preserve alignment
        if was_in_block_comment:
            out.append(f"{base_indent}{stripped}")
        else:
            out.extend(wrap_line(stripped, base_indent, max_width))

        indent = max(0, indent + net_b)
        paren_indent = max(0, paren_indent + net_p)
        idx += 1

    while out and out[-1] == "":
        out.pop()
    return "\n".join(out) + ("\n" if out else "")


def main() -> int:
    parser = argparse.ArgumentParser(description="Simple formatter for .blood files")
    parser.add_argument("files", nargs="+", type=Path, help=".blood files to format")
    parser.add_argument(
        "-i", "--in-place", action="store_true", help="Overwrite files in place"
    )
    parser.add_argument(
        "--check", action="store_true", help="Exit non-zero if any file would change"
    )
    parser.add_argument(
        "--max-width",
        type=int,
        default=DEFAULT_MAX_WIDTH,
        help=f"Maximum line width before wrapping (default: {DEFAULT_MAX_WIDTH}; 0 disables)",
    )
    args = parser.parse_args()

    changed = False
    for path in args.files:
        original = path.read_text(encoding="utf-8")
        formatted = format_blood(original, max_width=args.max_width)

        if original != formatted:
            changed = True
            if args.check:
                print(f"Would reformat: {path}", file=sys.stderr)
            elif args.in_place:
                path.write_text(formatted, encoding="utf-8")
                print(f"Formatted: {path}")
            else:
                sys.stdout.write(formatted)
        elif not args.check and not args.in_place:
            sys.stdout.write(formatted)

    if args.check and changed:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
