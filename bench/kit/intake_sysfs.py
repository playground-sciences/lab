#!/usr/bin/env python3
"""Lane 0 intake for AMD (amdgpu) and Intel (xe) cards, from sysfs. usage: intake_sysfs.py <amd|intel> <pci> <gpu-index> <out.json> <host-label>
Same field names as the NVIDIA branch of intake.sh; a field the vendor does not expose is null, never guessed.
AMD sensors are unreadable while the card is runtime-suspended, so the render node is held open while reading (this wakes it for the read only)."""
import json, subprocess, sys, os, re, time, datetime, glob
vendor, pci, gpu, out, hlabel = sys.argv[1:6]
if not re.fullmatch(r"[0-9a-fA-F]{4}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}\.[0-7]", pci) or not gpu.isdigit(): sys.exit("intake_sysfs: pci must look like 0000:03:00.0 and gpu-index must be a number")
D = f"/sys/bus/pci/devices/{pci}"
def sh(cmd):
    try: return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=20).stdout.strip() or None
    except Exception: return None
def rd(p):
    try: return open(p).read().strip()
    except Exception: return None
def num(p, div):
    try: return round(float(rd(p)) / div, 2)
    except Exception: return None
fd = None
try: fd = os.open(os.path.realpath(f"/dev/dri/by-path/pci-{pci}-render"), os.O_RDWR); time.sleep(3)
except Exception: pass
H = (glob.glob(D + "/hwmon/hwmon*") or [""])[0]
parts = [x for x in os.path.realpath(D).split("/") if x.count(":") == 2]; slot = parts[1] if len(parts) >= 3 else parts[-1]; S = f"/sys/bus/pci/devices/{slot}"
GEN = {"2.5": "1", "5.0": "2", "8.0": "3", "16.0": "4", "32.0": "5", "64.0": "6"}; gen = lambda f: GEN.get((rd(f"{S}/{f}") or "").split(" ")[0])
drv = os.path.basename(os.path.realpath(D + "/driver")); kernel = os.uname().release
name = os.environ.get("CARD_NAME") or sh(f"lspci -s {pci[5:]}")   # the host's pci.ids predates both cards; the name comes from the host profile, the device id is recorded beside it
cpu = re.search(r"Model name:\s*(.+)", sh("lscpu") or ""); mem = re.search(r"MemTotal:\s+(\d+)", rd("/proc/meminfo") or ""); dmi = lambda f: rd(f"/sys/class/dmi/id/{f}")
if vendor == "amd":
    vram = num(D + "/mem_info_vram_total", 1048576); uuid = rd(D + "/unique_id"); vbios = rd(D + "/vbios_version")
    cap, capd, capmin, capmax = (num(H + "/" + f, 1e6) for f in ("power1_cap", "power1_cap_default", "power1_cap_min", "power1_cap_max"))
    temp, draw = num(H + "/temp1_input", 1000), num(H + "/power1_average", 1e6)
    fw = sh("sudo -n dmesg | grep -iE 'amdgpu.*(smu fw|SMU driver|firmware)' | tail -3")
else:
    o = sh(f"sudo -n cat /sys/kernel/debug/dri/{pci}/tile0/vram_mm") or ""; m = re.search(r"size:\s*(\d+)", o); vram = round(int(m.group(1)) / 1048576) if m else None
    uuid = None; vbios = None; cap = num(H + "/power1_cap", 1e6); capd = capmin = None; capmax = num(H + "/power1_crit", 1e6); temp = num(H + "/temp2_input", 1000); draw = None
    fw = sh("sudo -n dmesg | grep -iE 'xe .*(GuC|HuC) firmware' | tail -3")
row = {
  "schema": "uniform-v2-intake", "ts_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "vendor": vendor,
  "host": hlabel, "hostname": os.uname().nodename, "gpu_index": int(gpu), "card": name, "uuid": uuid or f"pci-{pci}", "pci_bus_id": pci, "pci_device_id": rd(D + "/device"), "pci_subsystem": f"{rd(D + '/subsystem_vendor')}:{rd(D + '/subsystem_device')}",
  "vbios": vbios, "driver": f"{drv} (in-kernel {kernel})", "driver_module": "open (in-kernel)", "driver_module_license": sh(f"modinfo -F license {drv} 2>/dev/null"), "driver_version_line": None, "firmware_lines": fw,
  "vram_mib": int(vram) if vram else None, "compute_cap": None, "ecc_mode": None,
  "pcie_gen_current_idle": gen("current_link_speed"), "pcie_gen_max": gen("max_link_speed"), "pcie_width_current": rd(S + "/current_link_width"), "pcie_width_max": rd(S + "/max_link_width"),
  "pcie_sysfs_current_speed": rd(S + "/current_link_speed"), "pcie_sysfs_max_speed": rd(S + "/max_link_speed"), "pcie_sysfs_current_width": rd(S + "/current_link_width"),
  "pcie_note": f"the card has an on-board PCIe switch; these are the slot link, read at the card's upstream bridge {slot} (the endpoint {pci} itself reads {rd(D + '/current_link_speed')} x{rd(D + '/current_link_width')}). max = what the card supports; the host slot may cap it lower",
  "slot_lspci": sh(f"lspci -s {pci[5:]}"), "numa_node": rd(D + "/numa_node"),
  "power_cap_current_w": cap, "power_cap_default_w": capd, "power_cap_min_w": capmin, "power_cap_max_w": capmax,
  "power_cap_policy": "stock (not changed by this kit)", "temp_c_at_intake": temp, "pstate_at_intake": rd(D + "/power/runtime_status"), "power_draw_w_at_intake": draw,
  "intake_w_is_idle_reading": False, "intake_w_note": "single sample, not an idle figure; idle is lane 1",
  "runtime_pm_control": rd(D + "/power/control"), "aspm_policy": rd("/sys/module/pcie_aspm/parameters/policy"),
  "kernel": kernel, "os": (re.search(r'PRETTY_NAME="?([^"\n]+)', rd("/etc/os-release") or "") or [None, None])[1],
  "cpu": cpu.group(1).strip() if cpu else None, "cpu_threads": os.cpu_count(), "ram_gib": round(int(mem.group(1)) / 1048576, 1) if mem else None,
  "host_product": dmi("product_name"), "host_product_version": dmi("product_version"), "host_vendor": dmi("sys_vendor"), "bios_version": dmi("bios_version"),
  "utc_offset": time.strftime("%z"), "nvidia_smi_cuda": None, "host_mesa": sh("dpkg-query -W -f='${Version}' mesa-vulkan-drivers 2>/dev/null"),
  "other_gpus": (sh("lspci | grep -Ei 'vga|3d|display'") or "").splitlines(),
}
if fd is not None: os.close(fd)
json.dump(row, open(out, "w"), indent=1); print("intake ->", out, "|", row["card"], row["driver"], "slot gen", row["pcie_gen_current_idle"], "x", row["pcie_width_current"], "card max gen", row["pcie_gen_max"], "cap", row["power_cap_current_w"], "vram", row["vram_mib"])
