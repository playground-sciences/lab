*Draft.*

# Results: pass 1 rows

One file per card. Each line is one JSON row (one lane, one engine, one cell). How each number is worked out is in [METHOD.md](../METHOD.md). Prompt of about 10 pages, one person, Qwen3.5-9B in 4-bit. Two-value cells are llama.cpp / vLLM.

| Card | Memory | Pages read / min | Pages written / min | Pages held open | Idle watts | Idle kWh / year |
|---|---|---|---|---|---|---|
| RTX PRO 4500 | 32 GB | 474.7 / 775.4 | 11.09 / 10.85 | 1,158.5 / 740.6 | 10.95 | 96.0 |
| RTX 4070 Ti Super | 16 GB | 437.8 / 498.1 | 8.89 / 8.82 | 436.9 / 128.4 | 3.39 | 29.7 |
| Radeon AI PRO R9700 | 32 GB | 252.4 / 300.6 | 7.06 / 3.76 | 1,170.2 / 700.5 | no reading | no reading |
| Titan RTX | 24 GB | 218.2 / 156.4 | 7.48 / 6.46 | 806.2 / 431.9 | 2.53 | 22.2 |
| RTX A4000 | 16 GB | 217.4 / 279.5 | 5.81 / 5.61 | 439.3 / 129.6 | 17.15 | 150.4 |

These are the same figures as [scores](../scores.md). They were recomputed from the raw files with the exported `kit/fold_uniform.py` and matched. The raw files are not published, so that check cannot be repeated from this repo. Idle watts are with the engine stopped.

## Files

| File | Card |
|---|---|
| `rtx-pro-4500.jsonl` | RTX PRO 4500 Blackwell, 32 GB |
| `rtx-4070-ti-super.jsonl` | RTX 4070 Ti Super, 16 GB |
| `radeon-ai-pro-r9700.jsonl` | Radeon AI PRO R9700, 32 GB |
| `titan-rtx.jsonl` | Titan RTX, 24 GB |
| `rtx-a4000.jsonl` | RTX A4000, 16 GB |

24 rows each. The Arc Pro B60 is not here: its run had not finished. A short practice run of the Titan RTX is left out.

## Reading a row

| Field | Meaning |
|---|---|
| `lane` | `0` intake, `1` idle, `2` soak, `3,4,6` read + write + people at once (10 pages), `3,4,7` read + write + long document (50 pages), `5` edit, `8` assistant turn, `16` pages held open, `P` power summary |
| `engine` | `llama` or `vllm` |
| `people_at_once`, `pages_in_prompt` | the cell |
| `pages_read_min`, `pages_written_min_per_user`, `pages_written_min_aggregate` | the three speed numbers |
| `seconds_to_first_word_p50`, `_p95` | the wait, middle and 95th percentile |
| `spread` | lowest, middle and highest of the three repeats |
| `failed_per_repeat`, `completed_per_repeat` | requests that failed or finished, per repeat |
| `status`, `reason` | set when a cell did not run, with why |
| `env`, `intake`, `files` | machine, driver and file details; image digests and file hashes |

Rows for lanes 5 and 8 say only that the lane ran. Their numbers are in files not in this export yet.

## What was removed or changed before publishing

Removed: host name, the card's unique ID (GPU UUID, or the AMD unique ID), its PCI bus address, and the list of other cards in the same machine.
Changed: host names became `host-A` to `host-D` (A: R9700, B: 4070 Ti Super, C: A4000 and PRO 4500 together, D: Titan RTX); PCI addresses inside text fields were replaced with `<pci address>`, and kernel-log time stamps were cut.
Kept: card name, driver and library versions, kernel, OS, CPU model, RAM, power limits, firmware and BIOS versions, machine vendor and model, image digests, file hashes, every measurement.
The script is `kit/tools/scrub_rows.py`; run it on your own rows before sharing them.

## Known label defect

The folding script had the word "CUDA" typed into the llama.cpp engine label, so the R9700's llama.cpp rows said CUDA. That card ran a Vulkan build. The rows here carry the corrected label (`engine_detail`, six rows). The measurements are unchanged. The exported `fold_uniform.py` derives the label from the card.

## Deviations

The full list, with reasons, is in [METHOD.md](../METHOD.md#deviations-in-pass-1). The short version:

- Four machines, not one. Drivers, kernels and PCIe generations differ.
- llama.cpp and vLLM load different 4-bit files, and "pages held open" is worked out differently by each. Do not compare the two columns.
- 50-page cells: 20 requests, three times, not 200.
- One card used a different llama.cpp backend (Vulkan); one ran vLLM from a local install; one used NVIDIA's proprietary driver module.
- Six single requests failed (five A4000, one Titan RTX, llama.cpp, 10 pages); none were dropped.
- R9700: no idle reading with the engine stopped.
- Board power only, no wall meter.
- No second-reader check of the rows against the raw files.
