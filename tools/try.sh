#!/bin/sh
# Restarts Artery on the test display with the profile named $1; the rest are its arguments.
profile=${CLAUDE_JOB_DIR:-/tmp}/tmp/$1; shift
cd "$(dirname "$0")/.."
pkill -x artery; sleep 0.3
: > "$XDG_RUNTIME_DIR/artery-testbed.out"
python3 tools/testbed.py run PULSE_SINK=artery_silent GTK_A11Y=none "$PWD/build/artery" --profile "$profile" "$@"
