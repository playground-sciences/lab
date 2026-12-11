#!/usr/bin/env python3
"""fold_uniform.py - raw dir of one card (written by run-card.sh) -> one JSONL row per card per lane per engine per cell.
usage: fold_uniform.py <raw/<card-slug>> [--out rows/<card>.jsonl]   (default out: $BENCH_ROWS or ./rows)
Nothing is typed: every number is read from a client json, a 1 Hz telemetry csv, a log line, or intake.json.
Power = mean of the 1 Hz board-power samples INSIDE the cell window [date-duration, date] only. Wall fields are null (no meter).
No pass/fail rule: wait numbers carry `wait_threshold: provisional` and nothing is ranked.
Repeats: each metric carries min/median/max over the repeats; the headline value is the median."""
import argparse, csv, glob, json, os, re, statistics as st, sys
from datetime import datetime, timedelta

ap = argparse.ArgumentParser(); ap.add_argument("raw"); ap.add_argument("--out")
a = ap.parse_args(); RAW = a.raw.rstrip("/")
def J(name):
    try: return json.load(open(os.path.join(RAW, name)))
    except Exception: return None
def T(name):
    try: return open(os.path.join(RAW, name)).read()
    except Exception: return None
meta = J("meta.json") or {}; intake = J("intake.json") or {}; hashes = J("hashes.json") or {}; images = J("images.json") or {}; pt = J("pagetok.json") or {}
PAGE_TOK = pt.get("page_tokens")
rows_dir = os.environ.get("BENCH_ROWS") or os.path.join(os.getcwd(), "rows")
slug = meta.get("card_slug") or os.path.basename(RAW)
out = a.out or os.path.join(rows_dir, slug + (".smoke" if meta.get("smoke") else "") + ".jsonl")

base = dict(schema="uniform-v2", cut=meta.get("cut"), card_slug=slug, card=intake.get("card"), host=intake.get("host") or meta.get("host_label"), model=meta.get("model"),
            smoke=bool(meta.get("smoke")), date=(meta.get("started_utc") or "")[:10], page_tokens=PAGE_TOK, wall_w=None, wall_w_note="no wall meter exists; board watts only")
env = dict(driver=intake.get("driver"), driver_module=intake.get("driver_module"), kernel=intake.get("kernel"), os=intake.get("os"), cpu=intake.get("cpu"), ram_gib=intake.get("ram_gib"),
           slot=intake.get("slot_lspci"), pcie_gen_max=intake.get("pcie_gen_max"), pcie_width_max=intake.get("pcie_width_max"), pcie_gen_idle=intake.get("pcie_gen_current_idle"),
           power_cap_w=intake.get("power_cap_current_w"), power_cap_default_w=intake.get("power_cap_default_w"), vram_mib=intake.get("vram_mib"), uuid=intake.get("uuid"), vbios=intake.get("vbios"))
files = dict(gguf_sha256=hashes.get("gguf_sha256"), awq_shards_sha256=hashes.get("awq_shards"), pool10_sha256=hashes.get("pool10_sha256"), pool50_sha256=hashes.get("pool50_sha256"),
             llama_image=images.get("llama_image_id_digest"), llama_commit=images.get("llama_commit_read"), client_image=images.get("client_image_id_digest"),
             vllm_image=images.get("vllm_image_id_digest") or None, vllm_version_pin=images.get("vllm_version_pin"))
# The llama.cpp backend is derived, not typed. (The pass 1 fold had the word CUDA typed here, so the AMD card's rows,
# which ran a Vulkan build, were labelled CUDA. That is a known label defect in the published pass 1 results; the numbers are unaffected.)
LLAMA_BACKEND = "Vulkan" if ("vulkan" in (images.get("llama_image") or "").lower() or intake.get("vendor") in ("amd", "intel")) else ("CUDA" if intake.get("vendor") == "nvidia" else "backend unknown")
ENGNAME = {"llama": f"llama.cpp {images.get('llama_commit_pin') or '0893ec98'} {LLAMA_BACKEND}, GGUF Q4_K_M, cache off", "vllm": f"vLLM {images.get('vllm_version_pin')} AWQ 4-bit, prefix cache off"}
rows = []
def emit(lane, **kw):
    r = dict(base); r.update(lane=lane); r.update(kw); r["env"] = env; r["files"] = files; rows.append(r)

# ---------- telemetry
def read_tel(path, t0=None, t1=None):
    try: rs = list(csv.reader(open(path)))
    except Exception: return None
    if len(rs) < 3: return None
    h = [x.strip() for x in rs[0]]; ix = lambda p: next((i for i, c in enumerate(h) if c.startswith(p)), None)
    ti, pi, tci, ci, gi, mi, thi = ix("timestamp"), ix("power.draw"), ix("temperature.gpu"), ix("clocks.current.sm") if ix("clocks.current.sm") is not None else ix("clocks.sm"), ix("pcie.link.gen"), ix("memory.used"), (ix("clocks_event_reasons") if ix("clocks_event_reasons") is not None else ix("clocks_throttle"))
    S = []
    for r in rs[1:]:
        if len(r) != len(h): continue
        try:
            t = datetime.strptime(r[ti].strip(), "%Y/%m/%d %H:%M:%S.%f")
            if t0 and not (t0 <= t <= t1): continue
            S.append(dict(t=t, w=float(r[pi]), temp=float(r[tci]) if tci is not None else None, sm=float(r[ci]) if ci is not None else None,
                          gen=r[gi].strip() if gi is not None else None, mem=float(r[mi]) if mi is not None else None, thr=r[thi].strip() if thi is not None else None))
        except Exception: continue
    if len(S) < 2: return None
    e = sum(S[i]["w"] * (S[i]["t"] - S[i-1]["t"]).total_seconds() for i in range(1, len(S)) if 0 < (S[i]["t"] - S[i-1]["t"]).total_seconds() < 10)
    w = [s["w"] for s in S]
    return dict(n=len(S), w_mean=round(st.mean(w), 1), w_min=round(min(w), 1), w_max=round(max(w), 1), energy_j=round(e, 1), t_first=S[0]["t"].isoformat(), t_last=S[-1]["t"].isoformat(), _S=S)
def pub(t):  # strip internals
    return None if not t else {k: v for k, v in t.items() if k != "_S"}
def spread(vals):
    v = [x for x in vals if x is not None]
    return None if not v else dict(min=round(min(v), 3), median=round(st.median(v), 3), max=round(max(v), 3), n=len(v))
def med(vals):
    v = [x for x in vals if x is not None]; return round(st.median(v), 3) if v else None

# ---------- lane 0
if intake: emit("0", engine=None, intake=intake)
else: emit("0", engine=None, status="no intake.json")

# ---------- lane 1 idle
for nm, eng in (("idle-stopped", None), ("idle-loaded-llama", "llama"), ("idle-loaded-vllm", "vllm")):
    tel = read_tel(os.path.join(RAW, nm + ".telemetry.csv"))
    cen = T(nm + ".censored")
    if nm == "idle-loaded-vllm" and not tel and not cen and T("vllm-skipped.txt"): emit("1", engine="vllm", state="loaded", status="skipped", reason=T("vllm-skipped.txt").strip()); continue
    if not tel: emit("1", engine=eng, state=nm.replace("idle-", ""), status="censored" if cen else "not run", reason=(cen or "").strip() or None); continue
    S = tel["_S"][min(10, len(tel["_S"]) // 6):]; w = [s["w"] for s in S]  # drop the first seconds (load/warm-up tail)
    mem = (T(nm + ".mem.txt") or "").strip()
    emit("1", engine=eng, state=nm.replace("idle-", ""), idle_w_mean=round(st.mean(w), 2), idle_w_min=min(w), idle_w_max=max(w), samples=len(w), window_s=round((S[-1]["t"] - S[0]["t"]).total_seconds()),
         idle_kwh_per_year=round(st.mean(w) * 8.766, 1), pcie_gen_seen=sorted({s["gen"] for s in S}), vram_used_mib=(mem.split(",")[0] if mem else None), vram_total_mib=(mem.split(",")[1] if "," in mem else None),
         note="engine stopped" if eng is None else "model loaded, no requests", idle_window_requested_s=meta.get("idle_sec"))

# ---------- lane 2 soak
tel = read_tel(os.path.join(RAW, "soak.telemetry.csv"))
if tel:
    S = tel["_S"]; thr = {}
    for s in S: thr[s["thr"]] = thr.get(s["thr"], 0) + 1
    busy = [s for s in S if s["w"] > 0.5 * (intake.get("power_cap_current_w") or 100)]
    emit("2", engine="llama", soak_requested_s=meta.get("soak_sec"), soak_done=(T("soak.done") or "").strip(), temp_peak_c=max(s["temp"] for s in S if s["temp"] is not None),
         sm_clock_mhz_mean_busy=round(st.mean(s["sm"] for s in busy)) if busy else None, sm_clock_mhz_min_busy=min(s["sm"] for s in busy) if busy else None,
         board_w_mean=tel["w_mean"], board_w_peak=tel["w_max"], throttle_reason_counts=thr, samples=tel["n"])
else: emit("2", engine="llama", status="censored" if T("soak.censored") else "not run", reason=(T("soak.censored") or "").strip() or None)

# ---------- lanes 3/4/6/7 cells
groups = {}
for f in sorted(glob.glob(os.path.join(RAW, "*-n*-r*.json"))):
    m = re.match(r"(llama|vllm)-(p10|p50)-n(\d+)-r(\d+)\.json$", os.path.basename(f))
    if m: groups.setdefault((m[1], m[2], int(m[3])), {})[int(m[4])] = f
for f in sorted(glob.glob(os.path.join(RAW, "*-n*-r*.censored"))):
    m = re.match(r"(llama|vllm)-(p10|p50)-n(\d+)-r(\d+)\.censored$", os.path.basename(f))
    if m: groups.setdefault((m[1], m[2], int(m[3])), {})
def lanes_of(ptag, N): return (["3", "4", "6"] if (ptag, N) == ("p10", 1) else ["6"]) if ptag == "p10" else (["3", "4", "7"] if N == 1 else ["7"])
for (eng, ptag, N), reps in sorted(groups.items()):
    pages = "10" if ptag == "p10" else "50"; R = []
    for r in sorted(reps):
        d = J(os.path.basename(reps[r])); comp = max(d.get("completed", 0), 1)
        win = None
        try: te = datetime.strptime(d["date"], "%Y%m%d-%H%M%S"); win = (te - timedelta(seconds=float(d["duration"])), te)
        except Exception: pass
        tel = read_tel(os.path.join(RAW, os.path.basename(reps[r])[:-5] + ".telemetry.csv"), *(win or (None, None)))
        x = dict(repeat=r, completed=d.get("completed"), num_prompts=d.get("num_prompts"), failed=d.get("failed"), in_tok_mean=round(d["total_input_tokens"] / comp), out_tok_total=d.get("total_output_tokens"),
                 duration_s=round(d["duration"], 1), ttft_p50_s=d["median_ttft_ms"] / 1000, ttft_p95_s=d["p95_ttft_ms"] / 1000, ttft_p99_s=d["p99_ttft_ms"] / 1000, tpot_ms=d["mean_tpot_ms"],
                 tok_s_user=1000 / d["mean_tpot_ms"], out_tput=d["output_throughput"], e2el_p95_s=d.get("p95_e2el_ms", 0) / 1000, raw_file=os.path.basename(reps[r]))
        if tel:
            x.update(board_w_mean=tel["w_mean"], board_w_peak=tel["w_max"], energy_j=tel["energy_j"], tel_n=tel["n"], gen_seen=sorted({s["gen"] for s in tel["_S"]}),
                     temp_max_c=max((s["temp"] for s in tel["_S"] if s["temp"] is not None), default=None), j_per_out_tok=round(tel["energy_j"] / d["total_output_tokens"], 3) if d.get("total_output_tokens") else None)
        R.append(x)
    pt_ = PAGE_TOK
    cen = [T(os.path.basename(f)).strip() for f in glob.glob(os.path.join(RAW, f"{eng}-{ptag}-n{N}-r*.censored"))]
    if not R:
        why = " | ".join(cen) or "no result"
        emit(",".join(lanes_of(ptag, N)), engine=eng, engine_detail=ENGNAME[eng], pages_in_prompt=pages, people_at_once=N, status="will not fit / censored" if "fit" in why.lower() else "censored", reason=why); continue
    g = lambda k: [x.get(k) for x in R]
    kw = dict(engine=eng, engine_detail=ENGNAME[eng], pages_in_prompt=pages, prompt_tokens_mean=med(g("in_tok_mean")), people_at_once=N, reply_tokens=meta.get("out_len"),
              requests_per_repeat=R[0].get("num_prompts"), repeats_done=len(R), completed_per_repeat=g("completed"), failed_per_repeat=g("failed"),
              seconds_to_first_word_p50=med(g("ttft_p50_s")), seconds_to_first_word_p95=med(g("ttft_p95_s")), wait_threshold="provisional (no line set; nothing ranked)",
              tok_s_per_user=med(g("tok_s_user")), agg_out_tok_s=med(g("out_tput")), board_w_mean_cell_window=med(g("board_w_mean")), board_w_peak=max([x for x in g("board_w_peak") if x is not None], default=None),
              j_per_out_tok=med(g("j_per_out_tok")), spread=dict(ttft_p50_s=spread(g("ttft_p50_s")), ttft_p95_s=spread(g("ttft_p95_s")), tok_s_user=spread(g("tok_s_user")), out_tput=spread(g("out_tput")), board_w_mean=spread(g("board_w_mean"))),
              repeats=R, censored=cen or None)
    if pt_:
        kw["pages_written_min_per_user"] = round(med(g("tok_s_user")) * 60 / pt_, 2); kw["pages_written_min_aggregate"] = round(med(g("out_tput")) * 60 / pt_, 2)
        if N == 1 and med(g("ttft_p50_s")): kw["pages_read_min"] = round(med(g("in_tok_mean")) / med(g("ttft_p50_s")) * 60 / pt_, 1); kw["pages_read_min_rule"] = "prompt tokens / p50 time-to-first-token at 1 person, x60 / page_tokens"
        if kw.get("j_per_out_tok"): kw["j_per_page_written"] = round(kw["j_per_out_tok"] * pt_, 1)
    emit(",".join(lanes_of(ptag, N)), **kw)
for eng in ("vllm",):
    if T("vllm-skipped.txt") and not any(k[0] == "vllm" for k in groups):
        for lane in ("3,4,6", "7"): emit(lane, engine="vllm", status="skipped", reason=T("vllm-skipped.txt").strip())

# ---------- lane 16 pages held open
for eng in ("llama", "vllm"):
    d = J(f"lane16-{eng}.json")
    if not d:
        emit("16", engine=eng, status="skipped" if (eng == "vllm" and T("vllm-skipped.txt")) else ("censored" if T(f"lane16-{eng}.censored") else "not run"), reason=(T("vllm-skipped.txt") if eng == "vllm" else T(f"lane16-{eng}.censored") or "") or None); continue
    logt = T(f"lane16-{eng}.loglines.txt") or ""
    if eng == "llama":
        ua, ub, ca, cb = d["mem_used_a_mib"], d["mem_used_b_mib"], d["ctx_a"], d["ctx_b"]
        per_tok_kib = (ub - ua) * 1024 / (cb - ca)
        kv_a = per_tok_kib * ca / 1024
        free = d["mem_total_mib"] - ua + kv_a - d["headroom_mib"]
        tokens = int(free * 1024 / per_tok_kib) if per_tok_kib > 0 else None
        formula = ("kv_kib_per_token = (vram_used@ctx_b - vram_used@ctx_a) / (ctx_b - ctx_a), measured with nvidia-smi after two server starts (llama.cpp 0893ec98 prints no KV size line at default verbosity); "
                   "tokens = (vram_total - vram_used@ctx_a + kv_per_token*ctx_a - headroom) / kv_per_token; pages = tokens / page_tokens. headroom 1024 MiB. "
                   "Compute-buffer growth with big batches and one slot only are NOT modelled; model weights + recurrent state sit inside vram_used.")
        emit("16", engine=eng, ctx_a=ca, ctx_b=cb, vram_used_after_load_mib=ua, vram_used_ctx_b_mib=ub, vram_total_mib=d["mem_total_mib"], kv_kib_per_token=round(per_tok_kib, 2), kv_at_ctx_a_mib=round(kv_a, 1),
             free_for_kv_mib=round(free), tokens_held_open=tokens, pages_held_open=round(tokens / PAGE_TOK, 1) if tokens and PAGE_TOK else None, formula=formula)
    else:
        m = re.search(r"GPU KV cache size:\s*([\d,]+)\s*tokens", logt); tokens = int(m[1].replace(",", "")) if m else None
        emit("16", engine=eng, vram_used_after_load_mib=d["mem_used_mib"], vram_total_mib=d["mem_total_mib"], util_pin=d["util"], tokens_held_open=tokens, pages_held_open=round(tokens / PAGE_TOK, 1) if tokens and PAGE_TOK else None,
             formula="vLLM's own 'GPU KV cache size' (tokens) at gpu-memory-utilization pinned in uniform.env; pages = tokens / page_tokens", loglines=logt.splitlines()[:6])

# ---------- lanes 5 / 8 status (scripts are another lane's)
for L, name in (("5", "edit"), ("8", "assistant turn")):
    for eng in ("llama", "vllm"):
        if os.path.exists(os.path.join(RAW, f"lane{L}-{eng}.notbuilt.txt")): emit(L, engine=eng, status="lane not built", reason=T(f"lane{L}-{eng}.notbuilt.txt").strip())
        elif os.path.exists(os.path.join(RAW, f"lane{L}-{eng}.done")): emit(L, engine=eng, status="ran", out_dir=f"lane{L}-{eng}/", note="result files are the lane script's own; folded by its own reader")
        elif os.path.exists(os.path.join(RAW, f"lane{L}-{eng}.censored")): emit(L, engine=eng, status="censored", reason=T(f"lane{L}-{eng}.censored").strip())

# ---------- lane P summary
wm = {}
for r in rows:
    if r.get("board_w_mean_cell_window") is not None: wm[f"{r['engine']}:{r['lane']}:p{r['pages_in_prompt']}:n{r['people_at_once']}"] = r["board_w_mean_cell_window"]
idle = [r.get("idle_w_mean") for r in rows if r["lane"] == "1" and r.get("idle_w_mean") is not None]
emit("P", engine=None, power_cap_w=intake.get("power_cap_current_w"), power_cap_policy="stock", method="board power, 1 Hz, mean over each cell window only", board_w_by_cell=wm, idle_w_lowest=min(idle) if idle else None, wall_w=None)

os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
with open(out, "w") as f:
    for r in rows: f.write(json.dumps(r) + "\n")
print(f"{len(rows)} rows -> {out}")
