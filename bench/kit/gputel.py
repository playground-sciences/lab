#!/usr/bin/env python3
"""AMD / Intel board telemetry from sysfs, in the same csv columns nvtel.sh writes (so fold_uniform.py reads every vendor the same way).
usage: gputel.py <amd|intel> <pci-addr> tel <out.csv>     1 Hz until killed
       gputel.py <amd|intel> <pci-addr> mem               prints used_mib,total_mib
       gputel.py <amd|intel> <pci-addr> link              prints gen,width,max_gen,max_width of the card's slot link
Passive: never wakes a runtime-suspended card. A sensor that cannot be read is an empty field, and fold drops that sample (never a guessed number).
AMD: power = hwmon power1_average (PPT). Intel xe: power = delta of hwmon energy1 (card) per second; memory = debugfs tile0/vram_mm (sudo -n)."""
import sys, os, time, glob, subprocess, signal
from datetime import datetime
vendor, pci, mode = sys.argv[1], sys.argv[2], sys.argv[3]
D = f"/sys/bus/pci/devices/{pci}"
def rd(p):
    try: return open(p).read().strip()
    except Exception: return None
def num(p, div=1.0):
    v = rd(p)
    try: return float(v) / div
    except Exception: return None
H = (glob.glob(D + "/hwmon/hwmon*") or [""])[0]
GEN = {"2.5": 1, "5.0": 2, "8.0": 3, "16.0": 4, "32.0": 5, "64.0": 6}
def slot_dev():
    # both cards carry an on-board PCIe switch; the slot link is the link of the card's first (upstream) bridge = first device under the root port with the card vendor or, for Intel, the 2nd path element
    parts = [x for x in os.path.realpath(D).split("/") if x.count(":") == 2]
    return parts[1] if len(parts) >= 3 else parts[-1]
def link():
    s = f"/sys/bus/pci/devices/{slot_dev()}"
    g = lambda f: GEN.get((rd(f"{s}/{f}") or "").split(" ")[0])
    return g("current_link_speed"), rd(s + "/current_link_width"), g("max_link_speed"), rd(s + "/max_link_width")
def mem():
    if vendor == "amd":
        u, t = num(D + "/mem_info_vram_used", 1048576), num(D + "/mem_info_vram_total", 1048576)
        return (round(u) if u is not None else None, round(t) if t is not None else None)
    try:
        o = subprocess.run(["sudo", "-n", "cat", f"/sys/kernel/debug/dri/{pci}/tile0/vram_mm"], capture_output=True, text=True, timeout=5).stdout
        size = usage = None
        for ln in o.splitlines():
            ln = ln.strip()
            if ln.startswith("size:"): size = int(ln.split()[1])
            if ln.startswith("usage:"): usage = int(ln.split()[1])
        return (round(usage / 1048576), round(size / 1048576))
    except Exception: return (None, None)
f = lambda v, n=2: "" if v is None else (f"{v:.{n}f}" if isinstance(v, float) else str(v))
if mode == "mem": u, t = mem(); print(f"{f(u)},{f(t)}"); sys.exit(0)
if mode == "link": print(",".join(f(x) for x in link())); sys.exit(0)
out = open(sys.argv[4], "w", buffering=1)
out.write("timestamp, power.draw [W], power.limit [W], temperature.gpu, clocks.sm [MHz], clocks.mem [MHz], utilization.gpu [%], memory.used [MiB], pcie.link.gen.current, pcie.link.width.current, clocks_throttle_reasons.active\n")
signal.signal(signal.SIGTERM, lambda *a: sys.exit(0))
G = D + "/tile0/gt0/freq0"
pe, pt = num(H + "/energy1_input"), time.time()
while True:
    time.sleep(max(0.0, 1.0 - (time.time() % 1.0)) or 1.0)
    now = time.time(); ts = datetime.now().strftime("%Y/%m/%d %H:%M:%S.%f")[:-3]
    if vendor == "amd":
        w, cap, temp = num(H + "/power1_average", 1e6), num(H + "/power1_cap", 1e6), num(H + "/temp1_input", 1000)
        sm, mm, util, thr = num(H + "/freq1_input", 1e6), num(H + "/freq2_input", 1e6), num(D + "/gpu_busy_percent"), rd(D + "/power/runtime_status")
    else:
        e = num(H + "/energy1_input"); w = (e - pe) / 1e6 / (now - pt) if (e is not None and pe is not None and now > pt) else None; pe, pt = e, now
        cap, temp, sm, mm, util = num(H + "/power1_cap", 1e6), num(H + "/temp2_input", 1000), num(G + "/act_freq"), None, None
        thr = "throttle=" + (rd(G + "/throttle/status") or "NA")
    u, _ = mem(); g, wd, _, _ = link()
    out.write(", ".join([ts, f(w), f(cap), f(temp, 0), f(sm, 0), f(mm, 0), f(util, 0), f(u), f(g), f(wd), thr or ""]) + "\n")
