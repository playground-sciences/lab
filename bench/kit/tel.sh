#!/bin/bash
# vendor-neutral 1 Hz telemetry sidecar. usage: tel.sh <nvidia|amd|intel> <gpu-index> <pci-or-> <out.csv>
if [ "$1" = nvidia ]; then exec "$(dirname "$0")/nvtel.sh" "$2" "$4"; else exec python3 -I "$(dirname "$0")/gputel.py" "$1" "$3" tel "$4"; fi
