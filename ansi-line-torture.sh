#!/usr/bin/env bash
# ANSI SGR + line-edit torture test for camina *shell* vs real terminal.
set -euo pipefail

printf '=== TERM=%s COLORTERM=%s ===\n\n' "${TERM:-<unset>}" "${COLORTERM:-<unset>}"

printf '1. Text attributes:\n'
printf '   \033[0mnormal\033[0m  '
printf '\033[1mbold\033[22m  '
printf '\033[2mdim\033[22m  '
printf '\033[3mitalic\033[23m  '
printf '\033[4munderline\033[24m  '
printf '\033[7mreverse\033[27m  '
printf '\033[9mstrike\033[29m\n'

printf '2. Underline variants:\n'
printf '   \033[4:1msingle(4:1)\033[4:0m  '
printf '\033[4:2mdouble(4:2)\033[4:0m  '
printf '\033[21mdouble(21)\033[24m  '
printf '\033[4:3mcurly(4:3)\033[4:0m  '
printf '\033[4:4mdotted(4:4)\033[4:0m  '
printf '\033[4:5mdashed(4:5)\033[4:0m\n'

printf '3. Combined attributes:\n'
printf '   \033[1;3;4;9mbold+italic+underline+strike\033[0m  '
printf '\033[1;31;4:3mbold+red+curly\033[0m  '
printf '\033[3;38;5;208;48;5;236mitalic+256fg+256bg\033[0m\n'

printf '4. 16-color foreground:\n   '
for c in 30 31 32 33 34 35 36 37 90 91 92 93 94 95 96 97; do
  printf '\033[%sm%d\033[0m ' "$c" "$c"
done
printf '\n'

printf '5. 16-color background:\n   '
for c in 40 41 42 43 44 45 46 47 100 101 102 103 104 105 106 107; do
  printf '\033[%sm%3d\033[0m ' "$c" "$c"
done
printf '\n'

printf '6. 256-color ramp (16..51):\n   '
for c in $(seq 16 51); do
  printf '\033[48;5;%sm \033[0m' "$c"
done
printf '\n'

printf '7. Truecolor (24-bit) gradient:\n   '
for i in $(seq 0 35); do
  r=$((255 - i * 7))
  g=$((i * 7))
  b=$((128 + (i % 12) * 10))
  printf '\033[48;2;%d;%d;%dm \033[0m' "$r" "$g" "$b"
done
printf '\n'

printf '8. Line editing (\\r, \\b, ESC[K):\n'
printf '   OLD_TEXT_XXXXXX\r   OK_CR\033[K\n'
printf '   ABCX\bD\n'

printf '\n=== done ===\n'
