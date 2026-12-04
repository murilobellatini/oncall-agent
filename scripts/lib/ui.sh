# Shared output for the shell scripts: source it, then use step, ok, warn, fail, summary.
# Every line starts with the local time, HH:MM:SS. Colour only on a terminal and never with NO_COLOR (FORCE_COLOR=1 forces it, for tests).
UI_OK=0 UI_WARN=0 UI_FAIL=0
if [ -z "${NO_COLOR:-}" ] && { [ -t 1 ] || [ -n "${FORCE_COLOR:-}" ]; }; then
  C_B=$'\e[34m' C_G=$'\e[32m' C_Y=$'\e[33m' C_R=$'\e[31m' C_0=$'\e[0m'
else
  C_B="" C_G="" C_Y="" C_R="" C_0=""
fi

_ts() { printf '%(%H:%M:%S)T ' -1; }
_ui() { _ts; printf '  %s%-7s%s %s\n' "$1" "$2" "$C_0" "$3"; }

# step <title>: a heading for a group of lines.
step() { _ts; printf '%s== %s%s\n' "$C_B" "$*" "$C_0"; }
# ok, warn, fail <text>: one line each, counted for the summary.
ok() { UI_OK=$((UI_OK + 1)); _ui "$C_G" ok "$*"; }
warn() { UI_WARN=$((UI_WARN + 1)); _ui "$C_Y" warn "$*"; }
fail() { UI_FAIL=$((UI_FAIL + 1)); _ui "$C_R" failed "$*"; }

# summary: the last line with the counts; returns 1 when anything failed.
summary() {
  _ts; echo "$((UI_OK + UI_WARN + UI_FAIL)) steps: $UI_OK ok, $UI_WARN warn, $UI_FAIL failed"
  [ "$UI_FAIL" -eq 0 ]
}
