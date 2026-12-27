#!/bin/sh
# Geo-Academy installer. See LICENSE-CODE and NOTICE-MIT.
set -eu
root=$(CDPATH= cd -P "$(dirname "$0")" && pwd)
# Keep the caller's working directory and PYTHONPATH out of installer imports.
# Invoke main explicitly so a truncated __main__ guard cannot report success.
exec python3 -I -B -c '
import runpy
import sys
sys.argv.pop(0)
runpy.run_path(sys.argv[0])["main"]()
' "$root/scripts/install_skill.py" "$@"
