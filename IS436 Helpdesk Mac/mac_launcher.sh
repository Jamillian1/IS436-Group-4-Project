#!/bin/bash
# Run from the project folder even when launched from Finder.
cd "$(dirname "$0")" || exit 1
export PATH="/usr/local/bin:/opt/homebrew/bin:$PATH"
if ! command -v python3 >/dev/null 2>&1 || ! python3 -c 'import sys; sys.exit(sys.version_info < (3, 10))'; then
    echo 'Python 3.10 or newer is required.'
    echo 'Install it from https://www.python.org/downloads/macos/ and try again.'
    read -r -p 'Press Return to close this window... ' unused
    exit 1
fi
python3 -u "$@"
result=$?
if [ "$result" -ne 0 ]; then
    echo "The program stopped with exit code $result. See the message above."
    read -r -p 'Press Return to close this window... ' unused
fi
exit "$result"
