#!/bin/bash
# Price-checks for new Carousell lots and photo checks for sealed Deals and
# Checks, done by Claude on your own plan. Each has its own switch.
#
#   ./mac/lot_check.sh try          check 10 real lots now and print the results.
#                                   Sends nothing and changes no setting.
#   ./mac/lot_check.sh on           turn it on for new lots
#   ./mac/lot_check.sh off          back to plain lot alerts
#   ./mac/lot_check.sh sealed try   the same three for sealed alerts (tries 8)
#   ./mac/lot_check.sh sealed on    checks 3 first, and turns on only if all 3 work
#   ./mac/lot_check.sh sealed off
#   ./mac/lot_check.sh limit 25     most checks a day, for both together
#   ./mac/lot_check.sh status       what's on, and the last few checks
set -u
cd "$(dirname "$0")/.." || exit 1
HERE="$(pwd)"
PY="$HERE/.venv/bin/python"
[ -x "$PY" ] || PY="$HOME/pokemon-msrp-watcher/.venv/bin/python"
[ -x "$PY" ] || { echo "STOPPED: the watcher isn't set up on this Mac (no .venv)."; exit 1; }

find_claude() { "$PY" -c 'import lot_check; print(lot_check.find_claude() or "")' 2>/dev/null; }

# The same check the watcher makes: only a Claude plan sign-in counts, because
# an API key would be billed separately.
signed_in() {
  "$PY" -c 'import sys, lot_check
try: lot_check.check_sign_in(sys.argv[1])
except lot_check.CheckFailed as e: print(e); sys.exit(1)' "$1"
}

# Older versions don't know the options that keep Claude locked down.
new_enough() {
  "$PY" -c 'import sys, lot_check
try: lot_check.check_version(sys.argv[1])
except lot_check.CheckFailed as e: print(e); sys.exit(1)' "$1"
}

ask() { local a; read -r -p "$1 [y/N] " a; case "$a" in y|Y|yes|YES|Yes) return 0;; *) return 1;; esac; }

need_claude() {
  CLAUDE="$(find_claude)"
  if [ -z "$CLAUDE" ]; then
    echo "The checks need Claude Code, and it isn't on this Mac."
    ask "Install it now with Anthropic's own installer (claude.ai/install.sh)?" || { echo "STOPPED: not installed."; return 1; }
    curl -fsSL https://claude.ai/install.sh | bash
    CLAUDE="$(find_claude)"
    [ -n "$CLAUDE" ] || { echo "STOPPED: the install didn't finish."; return 1; }
  fi
  local why
  if ! why="$(new_enough "$CLAUDE")"; then
    echo "$why."
    ask "Update it now?" || { echo "STOPPED: not updated."; return 1; }
    "$CLAUDE" update
    CLAUDE="$(find_claude)"  # the newest, if there are several
    if ! new_enough "$CLAUDE" >/dev/null; then
      # Homebrew copies, for one, don't update themselves.
      echo "That copy didn't update."
      ask "Install the current version beside it with Anthropic's own installer (claude.ai/install.sh)?" \
        || { echo "STOPPED: not updated."; return 1; }
      curl -fsSL https://claude.ai/install.sh | bash
      CLAUDE="$(find_claude)"
      why="$(new_enough "$CLAUDE")" || { echo "STOPPED: $why."; return 1; }
    fi
  fi
  if ! why="$(signed_in "$CLAUDE")"; then
    echo "$why."
    ask "Open the sign-in page now? Choose your Claude account, not the Console" || { echo "STOPPED: not signed in."; return 1; }
    env -u ANTHROPIC_API_KEY -u ANTHROPIC_AUTH_TOKEN "$CLAUDE" auth login
    why="$(signed_in "$CLAUDE")" || { echo "STOPPED: $why."; return 1; }
  fi
}

switch() {
  [ -d "$HERE/.git" ] || { echo "STOPPED: run this from ~/pokemon-msrp-watcher."; exit 1; }
  "$PY" - "$1" "$2" "$3" <<'PY'
import json, os, sys
f = "lot_check.json"
try:
    d = json.load(open(f))
    assert isinstance(d, dict)
except FileNotFoundError:
    d = {}
except Exception:
    sys.exit(f"STOPPED: {f} isn't valid, so nothing was changed. Fix it first.")
key, value, said = sys.argv[1:]
d[key] = int(value) if value.isdigit() else value == "on"
with open(f + ".tmp", "w") as out:
    json.dump(d, out, indent=2)
os.replace(f + ".tmp", f)
print(said)
PY
}

try_out() { # script, how many, what, and "on" to turn sealed checks on if all goes well
    need_claude || exit 1
    OUT="$(mktemp "${TMPDIR:-/tmp}/lot-trial.XXXXXX")"
    echo "Checking $2 real $3. Keep the Mac open until it says DONE."
    KEEP=""; command -v caffeinate >/dev/null 2>&1 && KEEP="caffeinate -i"
    { date; "$CLAUDE" --version; WATCHER_MODE=local $KEEP "$PY" "$1" try "$2"; RC=$?; echo "DONE"
      if [ "${4:-}" = on ]; then
        if [ "$RC" = 0 ]; then switch sealed_enabled on "Photo checks for sealed alerts are now on."
        else echo "NOT SWITCHED ON: the live check above didn't fully work. Nothing was changed."; fi
      fi; } 2>&1 | tee "$OUT"
    if command -v pbcopy >/dev/null 2>&1; then
      pbcopy < "$OUT" && echo "The result is copied. Paste it in the chat."
    fi
}

case "${1:-} ${2:-}" in
  "sealed try") try_out sealed_check.py "${3:-8}" "sealed alerts" ;;
  "sealed on") try_out sealed_check.py 3 "sealed alerts" on ;;
  "sealed off") switch sealed_enabled off "Photo checks for sealed alerts are now off." ;;
  try\ *) try_out lot_check.py "${2:-10}" "lots" ;;
  "on ") need_claude && switch enabled on "Lot price-checks are now on." ;;
  "off ") switch enabled off "Lot price-checks are now off." ;;
  limit\ [1-9]|limit\ [1-9][0-9]) switch max_checks_per_day "$2" "Now at most $2 checks a day, lots and sealed together." ;;
  "status ")
    "$PY" -c 'import lot_check
s = lot_check.load_settings()
print("Lots:", "on" if s.pop("enabled") else "off")
print("Sealed alerts:", "on" if s.pop("sealed_enabled") else "off")
print(s)'
    tail -n 5 logs/lot_checks.jsonl 2>/dev/null
    ;;
  *) sed -n '2,13p' "$0" | sed 's/^# \{0,1\}//' ; exit 1 ;;
esac
