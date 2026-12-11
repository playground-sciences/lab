#!/usr/bin/env bash
# Lane 0 - intake. usage: intake.sh <gpu-index> <out.json> [--vendor nvidia|amd|intel] [--host-label NAME]
# Read-only. Needs no sudo (fields that need root are null, never guessed).
# NVIDIA branch reads nvidia-smi. AMD and Intel read sysfs through intake_sysfs.py (needs --pci). Same field names; a field the vendor does not expose is null.
set -uo pipefail
GPU=${1:?gpu index}; OUT=${2:?out json}; shift 2
VENDOR=nvidia; HLABEL=$(hostname); PCI=-
while [ $# -gt 0 ]; do case $1 in --vendor) VENDOR=$2; shift;; --host-label) HLABEL=$2; shift;; --pci) PCI=$2; shift;; esac; shift; done
case $VENDOR in
  nvidia) ;;
  amd|intel) exec python3 -I "$(dirname "$0")/intake_sysfs.py" "$VENDOR" "$PCI" "$GPU" "$OUT" "$HLABEL";;
  *) echo "intake.sh: unknown vendor $VENDOR" >&2; exit 2;;
esac
command -v nvidia-smi >/dev/null || { echo "intake.sh: nvidia-smi not found" >&2; exit 4; }
python3 - "$GPU" "$OUT" "$HLABEL" <<'PY'
import json, subprocess, sys, os, re, time, datetime
gpu, out, hlabel = sys.argv[1], sys.argv[2], sys.argv[3]
def sh(cmd):
    try: return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=20).stdout.strip() or None
    except Exception: return None
Q = ["name","uuid","pci.bus_id","vbios_version","driver_version","memory.total","pcie.link.gen.current","pcie.link.gen.max","pcie.link.width.current","pcie.link.width.max",
     "power.limit","power.default_limit","power.min_limit","power.max_limit","ecc.mode.current","temperature.gpu","clocks.max.sm","clocks.max.mem","power.draw","pstate","compute_cap"]
raw = sh(f"nvidia-smi -i {gpu} --query-gpu={','.join(Q)} --format=csv,noheader,nounits")
if not raw: print("intake.sh: nvidia-smi returned nothing for gpu", gpu, file=sys.stderr); sys.exit(5)
v = dict(zip(Q, [x.strip() for x in raw.split(",")]))
bus = v["pci.bus_id"].lower(); short = bus.split(":", 1)[1] if bus.count(":") == 2 else bus
sysd = f"/sys/bus/pci/devices/{bus[-12:] if len(bus) > 12 else bus}"
def rd(p):
    try: return open(p).read().strip()
    except Exception: return None
ver = rd("/proc/driver/nvidia/version") or ""
modlic = sh("modinfo -F license nvidia 2>/dev/null") or sh("cat /sys/module/nvidia/version")
modtype = "open" if ("Open Kernel Module" in ver or (modlic and "MIT" in modlic)) else ("proprietary" if ver else None)
cpu = re.search(r"Model name:\s*(.+)", sh("lscpu") or ""); mem = re.search(r"MemTotal:\s+(\d+)", rd("/proc/meminfo") or "")
dmi = lambda f: rd(f"/sys/class/dmi/id/{f}")
rowv = {
  "schema": "uniform-v2-intake", "ts_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "vendor": "nvidia",
  "host": hlabel, "hostname": os.uname().nodename, "gpu_index": int(gpu), "card": v["name"], "uuid": v["uuid"], "pci_bus_id": v["pci.bus_id"],
  "vbios": v["vbios_version"], "driver": v["driver_version"], "driver_module": modtype, "driver_module_license": modlic, "driver_version_line": ver.splitlines()[0] if ver else None,
  "vram_mib": int(float(v["memory.total"])), "compute_cap": v["compute_cap"], "ecc_mode": v["ecc.mode.current"],
  "pcie_gen_current_idle": v["pcie.link.gen.current"], "pcie_gen_max": v["pcie.link.gen.max"], "pcie_width_current": v["pcie.link.width.current"], "pcie_width_max": v["pcie.link.width.max"],
  "pcie_sysfs_current_speed": rd(sysd + "/current_link_speed"), "pcie_sysfs_max_speed": rd(sysd + "/max_link_speed"), "pcie_sysfs_current_width": rd(sysd + "/current_link_width"),
  "pcie_note": "link gen can read low at idle (ASPM); the busy-link value is taken from the telemetry csv of the first loaded cell",
  "slot_lspci": sh(f"lspci -s {short}"), "numa_node": rd(sysd + "/numa_node"),
  "power_cap_current_w": float(v["power.limit"]), "power_cap_default_w": float(v["power.default_limit"]), "power_cap_min_w": float(v["power.min_limit"]), "power_cap_max_w": float(v["power.max_limit"]),
  "power_cap_policy": "stock (not changed by this kit)", "temp_c_at_intake": v["temperature.gpu"], "pstate_at_intake": v["pstate"], "power_draw_w_at_intake": v["power.draw"],
  "intake_w_is_idle_reading": False, "intake_w_note": "single sample, not an idle figure; idle is lane 1",
  "kernel": os.uname().release, "os": (re.search(r'PRETTY_NAME="?([^"\n]+)', rd("/etc/os-release") or "") or [None, None])[1],
  "cpu": cpu.group(1).strip() if cpu else None, "cpu_threads": os.cpu_count(), "ram_gib": round(int(mem.group(1)) / 1048576, 1) if mem else None,
  "host_product": dmi("product_name"), "host_vendor": dmi("sys_vendor"), "bios_version": dmi("bios_version"),
  "utc_offset": time.strftime("%z"), "nvidia_smi_cuda": (re.search(r"CUDA Version:\s*([\d.]+)", sh("nvidia-smi") or "") or [None, None])[1],
  "other_gpus": sh("nvidia-smi --query-gpu=index,name --format=csv,noheader").splitlines() if sh("nvidia-smi --query-gpu=index,name --format=csv,noheader") else [],
}
json.dump(rowv, open(out, "w"), indent=1); print("intake ->", out, "|", rowv["card"], rowv["driver"], rowv["driver_module"], "pcie idle gen", rowv["pcie_gen_current_idle"], "max", rowv["pcie_gen_max"], "x", rowv["pcie_width_max"], "cap", rowv["power_cap_current_w"])
PY
