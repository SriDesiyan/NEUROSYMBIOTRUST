#!/bin/sh
set -eu
exec "${NST_PYTHON:-python3}" "$(dirname "$0")/launch.py" "$@"
