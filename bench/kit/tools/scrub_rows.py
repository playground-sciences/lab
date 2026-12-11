#!/usr/bin/env python3
"""scrub_rows.py - make fold_uniform.py result rows safe to publish. Standard library only.

usage: scrub_rows.py <out-dir> <rows.jsonl> [<rows.jsonl> ...]

For each input file writes <out-dir>/<same file name>, one JSON row per line, and prints a report of every
field it removed or changed (with counts). Nothing is guessed: it only deletes or rewrites the fields below.

Removed:   intake.hostname, intake.uuid, intake.pci_bus_id, intake.other_gpus, env.uuid
Rewritten: host and intake.host -> an anonymous label (host-A, host-B, ... in order of first appearance, so two
           cards that ran in the same machine keep the same label)
           intake.slot_lspci and env.slot -> the leading PCI address is cut off
           intake.pcie_note and intake.firmware_lines -> PCI addresses replaced with <pci address>, kernel log time stamps cut
           engine_detail on llama.cpp rows from AMD and Intel cards -> "CUDA" replaced with "Vulkan"
           (the pass 1 fold typed the word CUDA for every card; see ../../results/README.md)
Kept:      card name, driver and library versions, kernel, OS, CPU model, RAM, power caps, firmware and BIOS versions,
           machine vendor and product name, image digests, file hashes, every measurement.

After rewriting it refuses to write anything if the output still contains an absolute home path, an IPv4 address,
a GPU-<uuid>, a tailnet name, a PCI address, or any of the original host names it just removed.
"""
import json, os, re, sys

PCI_FULL = re.compile(r"\b[0-9a-fA-F]{4}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}\.[0-7]\b")
PCI_SHORT_LEAD = re.compile(r"^[0-9a-fA-F]{2}:[0-9a-fA-F]{2}\.[0-7]\s+")
KLOG_STAMP = re.compile(r"\[\s*\d+\.\d+\]\s*")
RESIDUE = [re.compile(p) for p in (
    "/" + "home/", "/" + "srv/", "/" + "Users/", r"\bGPU-[0-9a-fA-F]{8}", r"(?<![\d.])\d{1,3}(?:\.\d{1,3}){3}(?![\d.])",
    r"\.ts\.net", r"[0-9a-fA-F]{4}:[0-9a-fA-F]{2}:[0-9a-fA-F]{2}\.[0-7]")]

changes = {}
def note(field, what):
    changes[(field, what)] = changes.get((field, what), 0) + 1


def label_for(host, labels):
    if host not in labels:
        labels[host] = "host-" + chr(ord("A") + len(labels))
    return labels[host]


def scrub_file(path, labels, secrets):
    rows = [json.loads(l) for l in open(path) if l.strip()]
    vendor = next((r["intake"].get("vendor") for r in rows if r.get("lane") == "0" and r.get("intake")), None)
    out = []
    for r in rows:
        if r.get("host") is not None:
            secrets.add(r["host"]); r["host"] = label_for(r["host"], labels); note("host", "renamed to anonymous label")
        it = r.get("intake")
        if it:
            if it.get("host") is not None:
                secrets.add(it["host"]); it["host"] = label_for(it["host"], labels); note("intake.host", "renamed to anonymous label")
            if it.get("hostname") is not None:
                secrets.add(it["hostname"]); del it["hostname"]; note("intake.hostname", "removed")
            for k in ("uuid", "pci_bus_id", "other_gpus"):
                if k in it:
                    del it[k]; note("intake." + k, "removed")
            if isinstance(it.get("slot_lspci"), str):
                new = PCI_SHORT_LEAD.sub("", it["slot_lspci"])
                if new != it["slot_lspci"]:
                    it["slot_lspci"] = new; note("intake.slot_lspci", "leading PCI address cut")
            for k in ("pcie_note", "firmware_lines"):
                if isinstance(it.get(k), str):
                    new = KLOG_STAMP.sub("", PCI_FULL.sub("<pci address>", it[k]))
                    if new != it[k]:
                        it[k] = new; note("intake." + k, "PCI addresses and kernel log time stamps replaced")
        env = r.get("env")
        if env:
            if "uuid" in env:
                del env["uuid"]; note("env.uuid", "removed")
            if isinstance(env.get("slot"), str):
                new = PCI_SHORT_LEAD.sub("", env["slot"])
                if new != env["slot"]:
                    env["slot"] = new; note("env.slot", "leading PCI address cut")
        if r.get("engine") == "llama" and vendor in ("amd", "intel") and isinstance(r.get("engine_detail"), str) and " CUDA" in r["engine_detail"]:
            r["engine_detail"] = r["engine_detail"].replace(" CUDA", " Vulkan"); note("engine_detail", "CUDA label corrected to Vulkan (llama.cpp rows, %s card)" % vendor)
        out.append(r)
    return out


def main():
    if len(sys.argv) < 3:
        print(__doc__); sys.exit(2)
    outdir, files = sys.argv[1], sys.argv[2:]
    labels, secrets, done = {}, set(), []
    for f in files:
        done.append((os.path.basename(f), scrub_file(f, labels, secrets)))
    secrets = {s for s in secrets if s and len(s) > 2}
    bad = []
    for name, rows in done:
        text = "\n".join(json.dumps(r) for r in rows)
        for rx in RESIDUE:
            if rx.search(text): bad.append((name, rx.pattern))
        for s in secrets:
            if s in text: bad.append((name, "an original host name"))
    if bad:
        print("REFUSED: residue left after scrubbing:", sorted(set(bad)), file=sys.stderr); sys.exit(1)
    os.makedirs(outdir, exist_ok=True)
    for name, rows in done:
        with open(os.path.join(outdir, name), "w") as fh:
            for r in rows: fh.write(json.dumps(r) + "\n")
    print("wrote %d files to %s" % (len(done), outdir))
    for (field, what), n in sorted(changes.items()):
        print("  %-18s %-62s x%d" % (field, what, n))
    print("  host labels:", ", ".join(sorted(labels.values())))


if __name__ == "__main__":
    main()
