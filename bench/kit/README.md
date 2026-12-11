*Draft.*

# The bench kit

Scripts that put one graphics card through the same test as every other card, and turn the raw output into rows you can compare. The numbers come out in pages (500 words) as well as tokens. What is measured and why is in [../METHOD.md](../METHOD.md). Rows from five cards are in [../results/](../results/).

## What it does

For one card it runs these lanes, in order:

| Lane | What runs | You get |
|---|---|---|
| 0 intake | reads the card, driver, link, power limits, machine | one record |
| 1 idle | 10 minutes with the engine stopped, then with the model loaded and waiting | idle watts, kWh a year |
| 2 soak | 10 minutes of 8 people at once | peak temperature, clock held, throttle counts |
| 3, 4 read, write | one person, 10-page and 50-page prompts | pages read per minute, pages written per minute |
| 6 people at once | 1, 4, 8, 16 people, 10-page prompts | per-person speed and wait |
| 7 long document | 1 and 4 people, 50-page prompts | the same, or "will not fit" |
| 5 edit, 8 assistant turn | small edit to a held document; a tool-heavy assistant turn | their own result files |
| 16 pages held open | memory left after the model loads, as pages | pages held open |
| P power | board watts once a second beside every cell | watts per cell, joules per page |

Lanes 1, 3 to 8 and 16 run on two engines, llama.cpp and vLLM; the soak is llama.cpp only. Lanes for tool calling, search, speech, scans, photos and images are in the plan but are not in this kit.

## What you need

- A Linux machine with the card in it, and a **card with nothing else on it**. The kit refuses to start if the card has a running compute job or more than 512 MiB in use.
- `bash`, `python3` (standard library only), `curl`, `podman` or `docker` with GPU support for your card. NVIDIA: `nvidia-smi` and the container toolkit. AMD and Intel: the kernel driver and the render device; the Intel memory reading needs passwordless `sudo` for one debug file.
- Three container images, built or pulled by you:
  - llama.cpp at commit `0893ec98`, built for your card (CUDA for NVIDIA, Vulkan for AMD and Intel), tagged `localhost/llamacpp-bench:round0`. `build-llamacpp-image.sh` is the recipe for the CUDA image our NVIDIA rows used (three GPU generations: Pascal, Turing, Ampere). **The Vulkan build recipe for AMD and Intel is not in this draft.**
  - the bench client, `localhost/vllm-bench:v0.27.1`: `vllm/vllm-openai:v0.27.1` with `pandas` added.
  - vLLM 0.33.0 (`docker.io/vllm/vllm-openai:v0.33.0`; the ROCm and XPU builds for AMD and Intel).
- Model files: the GGUF with the sha256 in `uniform.env`, the 4-bit AWQ folder for Qwen3.5-9B, and a folder holding that model's `tokenizer.json`.
- Disk and time. The full counts take hours per card; the 50-page cells are most of it. A practice run (`--smoke`) takes about a quarter of an hour.

## Run one card

Everything is configured in `uniform.env`. Paths default to folders next to the kit; set `BENCH_ROOT` (or `GGUF_DIR`, `AWQ_DIR`, `TOK`, `RAW_BASE`, and so on) to put them elsewhere. `uniform.env` also holds one example machine profile, `example`, to copy.

```
cd kit
export BENCH_ROOT=$PWD            # or wherever your models folder is

# 1. put the model files in $BENCH_ROOT/models/ (see uniform.env for names)

# 2. make the 10-page prompt pool; its hash must match uniform.env
mkdir -p pools
python3 -I make-pool.py --tokens 6144 --n 200 --seed 0 --out pools/pool-6144.jsonl
# (the 50-page pool is made for you on the first run)

# 3. look before you touch anything: resolves paths and images, starts nothing
./run-card.sh example my-card 0 --dry-run

# 4. practice run: 5 requests, one repeat, 30-second idle and soak
./run-card.sh example my-card 0 --smoke

# 5. the real run
./run-card.sh example my-card 0
```

`example` is the machine profile, `my-card` is a name for the output folder, `0` is the GPU index. Other options: `--lanes "0 1 3"` to run some lanes only.

If a run stops, run the same command again. A cell whose result file exists is skipped. A cell that fails writes a `.censored` file with the reason and the run carries on. `RUNLOG.txt` has the time stamps.

## Read the output

Raw files land in `$RAW_BASE/my-card/` (default `raw/uniform-<date>/my-card/`). Fold them into rows:

```
python3 -I fold_uniform.py raw/uniform-<date>/my-card --out rows/my-card.jsonl
```

One JSON row per lane, engine and cell. Every number is read from a result file, a telemetry file or a log line; nothing is typed in. The headline is the median of three repeats, with lowest and highest alongside. There is no pass or fail. Wait times are marked `provisional`. The field guide is in [../results/README.md](../results/README.md).

**Before you share rows,** they carry your machine name, the card's unique ID and PCI address. Scrub them:

```
python3 -I tools/scrub_rows.py scrubbed/ rows/my-card.jsonl
```

It prints every field it removed or changed, and refuses to write if it still finds a home path, an IP address, a card serial, a PCI address or a host name it removed. Read the output yourself before sharing: free-text fields can carry other details.

## Things to know

- **Held fixed:** model files (by hash), prompt pools (by hash), engine versions, reply length, seed, stock power limit.
- **Not held fixed, only recorded:** driver, kernel, PCIe generation, machine.
- **Pages held open** is worked out differently by each engine. Do not compare across engines.
- **Power** is the card's own board reading. There is no wall meter.
- The runner starts only containers named `uni-<card>-llama` and `uni-<card>-vllm`, and removes only those.
- Lanes 5 and 8 write their own result files and are not folded into the rows (the row only says they ran).
- The 50-page cells default to 20 requests per repeat (`REQS_P50` in `uniform.env`), not 200, to keep a run to hours instead of days.
- The vLLM image digest pinned in `uniform.env` matches neither the image ID nor the repo digest recorded in our rows, so the runner prints a warning. Check yours against the image you pull.
- Intel cards: the path exists but was not finished in pass 1. AMD: used on one card.
- `lanes/fixtures/assistant_turn.json` is a **synthetic** request, shaped to the counts of a real tool-heavy assistant turn. Its own `note` field says so. `make_assistant_fixture.py` rebuilds it byte for byte.

## Files

| File | What |
|---|---|
| `run-card.sh` | the runner, one card |
| `uniform.env` | every pin and the example machine profile |
| `cell.sh` | one timed cell with the pinned client |
| `intake.sh`, `intake_sysfs.py` | lane 0: card and machine record (NVIDIA; AMD and Intel) |
| `nvtel.sh`, `gputel.py`, `tel.sh` | power and clock sampling, once a second |
| `make-pool.py`, `pagetok.py` | build the prompt pools; measure tokens per page |
| `fold_uniform.py` | raw files to rows |
| `lanes/` | edit and assistant-turn lanes, their synthetic fixtures |
| `tools/scrub_rows.py` | make rows safe to share |
| `tools/check_rows.sh` | check that shared rows carry no machine identifiers |
| `build-llamacpp-image.sh` | build the CUDA llama.cpp image at the pinned commit |
