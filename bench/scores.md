*Draft.*

# Bench scores

First pass, five cards. Model: Qwen3.5-9B, 4-bit, run by llama.cpp and vLLM (two programs that run models). Two-value cells are llama.cpp / vLLM. One person, prompt of about 10 pages. kWh: the unit on a power bill.

| Card | Memory | Pages read / min | Pages written / min | Pages held open | Idle watts | Idle kWh / year |
|---|---|---|---|---|---|---|
| RTX PRO 4500 | 32 GB | 474.7 / 775.4 | 11.09 / 10.85 | 1,158.5 / 740.6 | 10.95 | 96.0 |
| RTX 4070 Ti Super | 16 GB | 437.8 / 498.1 | 8.89 / 8.82 | 436.9 / 128.4 | 3.39 | 29.7 |
| Radeon AI PRO R9700 | 32 GB | 252.4 / 300.6 | 7.06 / 3.76 | 1,170.2 / 700.5 | no reading | no reading |
| Titan RTX | 24 GB | 218.2 / 156.4 | 7.48 / 6.46 | 806.2 / 431.9 | 2.53 | 22.2 |
| RTX A4000 | 16 GB | 217.4 / 279.5 | 5.81 / 5.61 | 439.3 / 129.6 | 17.15 | 150.4 |

## What the table shows

- The engine changes the answer. vLLM reads faster on the PRO 4500; llama.cpp does on the Titan RTX.
- Idle power varies a lot: 17.15 watts down to 2.53. The two highest readings came from one machine holding two cards, so it may be the machine, not the card.
- Sixteen people at once on the PRO 4500 (vLLM) each get 1.78 pages a minute.

## Read this before quoting a number

- **Not one machine.** Five cards, four machines, different drivers. Each engine loads its own 4-bit file. One card used another llama.cpp backend. One ran vLLM from a local install.
- **"Held open" differs by engine.** llama.cpp: memory arithmetic, 1 GB reserve. vLLM: its own cache size at 85% memory use. Do not compare columns.
- **Board power only,** no wall meter. R9700: no idle reading (sensor unreadable asleep); 18.0 W loaded.
- **Fewer runs on long prompts.** About 50 pages: 20 requests, three times, not 200.
- **Six failed requests**, all on about-10-page prompts with llama.cpp (five A4000, one Titan RTX); none discarded.
- **Provisional.** Wait limits, synthetic prompt text, no pass or fail.
- **Not yet.** Arc Pro B60 unfinished. No second-reader check against raw files. Kit is a first draft.
- **Two known label errors.** The R9700's llama.cpp rows were first labelled CUDA; it ran a Vulkan build. One R9700 row also says its memory was "measured with nvidia-smi"; that card was read through the kernel driver. Numbers unaffected; see [results](results/README.md).

The rows behind this table are in [results/](results/), the scripts in [kit/](kit/), and the full method in [METHOD.md](METHOD.md).
