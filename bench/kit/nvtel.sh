#!/bin/bash
# 1 Hz NVIDIA board telemetry sidecar (exec so the PID you kill IS nvidia-smi). usage: nvtel.sh <gpu index> <out.csv>
exec nvidia-smi -i "$1" --query-gpu=timestamp,power.draw,power.limit,temperature.gpu,clocks.sm,clocks.mem,utilization.gpu,memory.used,pcie.link.gen.current,pcie.link.width.current,clocks_throttle_reasons.active --format=csv,nounits -l 1 > "$2"
