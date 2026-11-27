#!/usr/bin/env bash
# Jarvis phones you with the morning brief. Put it on a schedule, for example every weekday at 07:30:
#   crontab -e
#   30 7 * * 1-5 /full/path/to/jarvis-os/scripts/morning-call.sh >> /tmp/jarvis-morning.log 2>&1
set -euo pipefail
cd "$(dirname "$0")/.."
exec python3 -m jarvis.callme --brief
