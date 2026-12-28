#!/data/data/com.termux/files/usr/bin/bash
# WRK-04 G2 read-only runtime inventory.
# This script does not start/stop services, modify files, inspect DB rows,
# read .env files, print environment variables, or display command-line arguments.

set -u

STAMP="$(date '+%Y-%m-%dT%H:%M:%S%z' 2>/dev/null || date)"

printf '%s\n' "AADHINI WRK-04 G2 READ-ONLY AUDIT"
printf 'Timestamp: %s\n' "$STAMP"
printf 'Host: '; uname -srm 2>/dev/null || printf 'unavailable\n'
printf 'Home: %s\n' "$HOME"
printf 'Termux PREFIX: %s\n' "\${PREFIX:-not-set}"

printf '\n%s\n' "=== TOOL VERSIONS ==="
for tool in git python python3 ss netstat; do
  if command -v "$tool" >/dev/null 2>&1; then
    printf '%s: %s\n' "$tool" "$(command -v "$tool")"
  else
    printf '%s: unavailable\n' "$tool"
  fi
done
if command -v python >/dev/null 2>&1; then
  python --version 2>&1
elif command -v python3 >/dev/null 2>&1; then
  python3 --version 2>&1
fi

printf '\n%s\n' "=== AADHINI-AI CHECKOUT ==="
REPO="$HOME/Aadhini-AI"
if [ -d "$REPO/.git" ]; then
  printf 'Repository: %s\n' "$REPO"
  git -C "$REPO" branch --show-current 2>&1 | sed 's/^/Branch: /'
  git -C "$REPO" log -1 --format='HEAD: %h%nCommit date: %cs%nCommit: %s' 2>&1
  printf 'Working tree:\n'
  GIT_OPTIONAL_LOCKS=0 git -C "$REPO" status --short --branch 2>&1 | sed 's/^/  /'
else
  printf 'Repository not found at %s\n' "$REPO"
fi

printf '\n%s\n' "=== KNOWN RUNTIME DIRECTORIES (PATH/EXISTENCE ONLY) ==="
for dir in \
  "$HOME/Aadhini-AI" \
  "$HOME/aadhini_core" \
  "$HOME/nira_core" \
  "$HOME/nira_mobile_agent" \
  "$HOME/Bridge" \
  "$HOME/Bridge_v02" \
  "$HOME/bridge" \
  "$HOME/Aadhini/Bridge" \
  "$HOME/NiRa-Android/Bridge" \
  "$HOME/AadhiniProject/Bridge" \
  "$HOME/NiRa_Backups/Aadhini_Phase1_20261224_225854"
do
  if [ -d "$dir" ]; then
    printf 'DIR_PRESENT  %s\n' "$dir"
  elif [ -f "$dir" ]; then
    printf 'FILE_PRESENT %s\n' "$dir"
  else
    printf 'NOT_FOUND    %s\n' "$dir"
  fi
done

printf '\n%s\n' "=== STARTUP/ENTRYPOINT FILE LOCATIONS (NAMES ONLY) ==="
FOUND=0
for root in \
  "$HOME/Aadhini-AI" \
  "$HOME/aadhini_core" \
  "$HOME/nira_core" \
  "$HOME/nira_mobile_agent" \
  "$HOME/Bridge" \
  "$HOME/Bridge_v02" \
  "$HOME/bridge" \
  "$HOME/Aadhini/Bridge" \
  "$HOME/NiRa-Android/Bridge" \
  "$HOME/AadhiniProject/Bridge"
do
  if [ -d "$root" ]; then
    while IFS= read -r file; do
      printf '%s\n' "$file"
      FOUND=1
    done < <(find "$root" -maxdepth 3 -type f \( \
      -name 'start.sh' -o -name 'server.py' -o -name 'aadhini_engine_v3.py' -o \
      -name 'nira_engine.py' -o -name 'run.sh' \
    \) -print 2>/dev/null | head -n 40)
  fi
done
if [ "$FOUND" -eq 0 ]; then
  printf 'No matching entrypoint files found in known directories.\n'
fi

printf '\n%s\n' "=== LISTENING PORTS (PROCESS NAME/PID ONLY) ==="
if command -v ss >/dev/null 2>&1; then
  LISTENERS="$(ss -ltnp 2>/dev/null || true)"
  printf '%s\n' "$LISTENERS" | awk 'NR==1 || /:(8765|8766|8767|8768)([[:space:]]|$)/'
elif command -v netstat >/dev/null 2>&1; then
  LISTENERS="$(netstat -ltnp 2>/dev/null || true)"
  printf '%s\n' "$LISTENERS" | awk 'NR==1 || /:(8765|8766|8767|8768)([[:space:]]|$)/'
else
  printf 'Neither ss nor netstat is installed; port ownership not available.\n'
fi

printf '\n%s\n' "=== MATCHING PROCESSES (PID + PROCESS NAME ONLY) ==="
if command -v ps >/dev/null 2>&1; then
  ps -A -o PID,NAME 2>/dev/null | grep -Ei '(^[[:space:]]*PID|python|uvicorn|gunicorn|termux)' | grep -v grep || true
else
  printf 'ps unavailable.\n'
fi

printf '\n%s\n' "=== SAFETY ==="
printf '%s\n' \
  "READ_ONLY=YES" \
  "SERVICES_STARTED_STOPPED=NO" \
  "FILES_CHANGED=NO" \
  "DATABASES_OPENED=NO" \
  "SECRETS_OR_ENV_CONTENTS_READ=NO" \
  "COMMAND_LINE_ARGUMENTS_PRINTED=NO"
