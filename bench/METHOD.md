*Draft.*

# Method: what the bench measures, and how

This is the reference page. The friendly version is [how.md](how.md). The scripts are in [kit/](kit/), the result rows in [results/](results/).

The aim: put every graphics card through the same test, so a difference in the numbers can be pointed at the card and not at the setup. Where we could not hold something the same, it is listed under [Deviations](#deviations-in-pass-1).

## Status

**Pass 1 is a first look.** Five cards have a full set of rows: RTX PRO 4500, RTX 4070 Ti Super, Radeon AI PRO R9700, Titan RTX, RTX A4000. One more card (Arc Pro B60) had not finished when this was written. Nobody has yet checked the rows against the raw files a second time. Nothing here is ranked and there is no pass or fail line.

## What is held the same

| Held the same | Value |
|---|---|
| Model | Qwen3.5-9B, 4-bit. llama.cpp loads a GGUF file (Q4_K_M, sha256 `03b74727a860a56338e042c4420bb3f04b2fec5734175f4cb9fa853daf52b7e8`). vLLM loads an AWQ 4-bit checkpoint (cyankiwi build). They are different files, so each engine is scored on its own. |
| llama.cpp | commit `0893ec98`, `-ngl 999 -fa on -b 2048 -ub 2048`, context sized as people-at-once times 7,168 (10 pages) or 33,792 (50 pages), one slot per person, prompt cache off. NVIDIA cards use a CUDA build; the AMD card used a Vulkan build. |
| vLLM | 0.33.0, float16, `--gpu-memory-utilization 0.85`, `--max-num-batched-tokens 8192`, prefix cache off. Longest allowed prompt 8,192 tokens (10 pages) or 40,960 (50 pages). |
| Client | `vllm bench serve` 0.27.1, chat endpoint, seed 0, requests sent as fast as the server will take them while never more than N in flight, reply forced to 200 tokens. |
| Prompts | Two fixed pools of 200 generated prompts, each unique from its first token so no cache can help. The 10-page pool averages 6,142 tokens (9.65 pages). The 50-page pool averages 31,703 tokens (49.83 pages). `make-pool.py` rebuilds both; the kit refuses to run if the hashes differ. The text is synthetic filler, not a public document. |
| Pool text | Random sentences from a fixed, invented word list. It describes no real case, parcel, farm or person. |
| Counts | 10-page cells: 200 requests, three repeats. 50-page cells: 20 requests, three repeats (see deviations). |
| Power | The card's own board-power reading, once a second. Stock power limit, never changed. No meter at the wall. |
| Warm-up | A ten-minute load (the soak lane: 8 people at once, 10-page prompts) runs before the counted cells. |

## One page

A page is 500 words. We count how many tokens that is with the model's own tokenizer, on the first 40 prompts of each pool:

```
page_tokens = round(500 x tokens / words)        # 636 for this model
```

The word count splits on whitespace. Every "pages" figure below divides by that 636.

## The numbers and their formulas

Each cell is run three times. The headline is the **median of the three**. The rows also keep the lowest and highest (`spread`).

**Pages read per minute.** One person, one prompt of 10 (or 50) pages. The wait until the first word is the card reading the document.

```
pages_read_min = prompt_tokens / seconds_to_first_word_p50 x 60 / 636
```

`seconds_to_first_word_p50` is the middle wait over the 200 requests. Only the one-person cell is used.

**Pages written per minute, per person.** Once the answer is flowing:

```
tok_s_per_person = 1000 / mean milliseconds per output token
pages_written_min_per_user = tok_s_per_person x 60 / 636
pages_written_min_aggregate = total output tokens per second x 60 / 636     # all people together
```

**People at once.** The same cell with 1, 4, 8 and 16 people (10-page prompts), and 1 and 4 people (50-page prompts). Each person gets `pages_written_min_per_user`; the wait to first word is reported at the median (p50) and 95th percentile (p95). If a cell cannot run, its row says "will not fit" or "censored" with the reason.

**Pages held open.** How much text the card can keep in memory at once. The two engines get there differently, so **do not compare the columns across engines**.

```
llama.cpp:  kv_kib_per_token = (card memory used at context 40,960 - used at context 8,192) / (40,960 - 8,192)
            tokens = (card memory total - used at 8,192 + kv_at_8,192 - 1,024 MiB reserve) / kv_per_token
vLLM:       tokens = the "GPU KV cache size" vLLM itself prints at 85% memory use, 16 seats
both:       pages_held_open = tokens / 636
```

The llama.cpp number is arithmetic from two server starts and one slot. It does not model extra memory a big batch would need. The vLLM number is vLLM's own, at its settings.

**Idle power.** The card sits idle for ten minutes with the engine stopped. The first few seconds are dropped (up to 10 readings, fewer on a short run) so a load-up tail does not count. Then:

```
idle_kwh_per_year = mean watts x 8.766           # 8.766 = hours in a year / 1000
```

Idle is also read with each engine's model loaded and waiting. If the card's sensor cannot be read, the row is empty. It is never filled with a guess.

**Power under load.** Board watts averaged over the exact window of each cell (from its start time to its end time), middle of the three repeats. Energy per page written is that energy divided by the pages produced.

**Soak.** Ten minutes of 8 people at once on llama.cpp. Records the peak temperature, the average shader clock while busy, and how often the driver reported a throttle reason.

**Intake.** One record per card: name, driver and kernel module type, firmware version, memory, PCIe link (current and maximum), power limits, kernel, OS, CPU, RAM. A field the card does not expose is empty.

**Edit and assistant turn (lanes 5 and 8).** Two further tests ship in the kit. Edit: a long document already held in the server, a small change at the start, middle or end, how long until the reply starts. Assistant turn: a fixed 70 KB instruction block plus 44 tool descriptions, then a short question, cold and with the cache warm. Their results are written to their own files; **their numbers are not in this export yet.** The rows only record that they ran.

## What is not measured

- Power at the wall.
- Quality of the answers. Nothing here says one card's answers are better.
- How many people a box can serve. That needs how much each person actually asks, and we have no data on it. People-at-once only says how each person's speed falls as more arrive.
- Models bigger than 9B, other 4-bit files, other engines.
- Tool calling, search, speech in and out, scanned pages, photos, image generation. These are in the plan, not in this kit.
- Noise.

## Deviations in pass 1

1. **Not one machine.** Each card ran in the machine it was in, not in one reference machine. Four machines, five cards (the A4000 and PRO 4500 shared one). CPU, RAM, PCIe generation, driver, driver type and kernel differ; the rows record each. Host names are replaced with `host-A` to `host-D`.
2. **Two ways to hold pages open.** See above. llama.cpp is arithmetic; vLLM is its own cache size.
3. **Different 4-bit files per engine.** GGUF for llama.cpp, AWQ for vLLM.
4. **Label defect on the AMD card.** The folding script had the word CUDA typed into the llama.cpp engine label, so the R9700's llama.cpp rows said "CUDA". That card ran a Vulkan build of the same commit. The numbers are unaffected. The published rows here have the label corrected to Vulkan, and the exported `fold_uniform.py` works the backend out from the card instead of typing it. The scripts the numbers came from were not changed.
5. **50-page cells have 20 requests, not 200.** Three repeats each, so 60 requests per cell. At 200 requests one cell would take about ten hours on the slowest card.
6. **Titan RTX under vLLM** ran from a local Python environment rather than the container image. Same vLLM, torch and transformers versions as the image.
7. **Drivers.** The 4070 Ti Super ran on NVIDIA's proprietary kernel module; the other NVIDIA cards on the open one. Driver versions differ (580.126.09, 580.178.04, 580.196.07). Kernels differ (6.8 and 7.0).
8. **llama.cpp CUDA image** was built for three GPU generations only (Pascal, Turing, Ampere). Newer cards (the Ada 4070 Ti Super, the Blackwell PRO 4500) can only use older code through the driver's translation. Whether that cost any speed has not been tested.
9. **Other load.** The A4000 and PRO 4500 shared a machine that had some other background load during the runs. How much was not measured.
10. **vLLM image pin.** The kit's recorded vLLM image digest matches neither the image ID nor the repo digest the rows recorded, so the runner prints a warning. The rows record what actually ran. The cause was not looked into.
11. **R9700 idle power.** Its sensor cannot be read while the card sleeps, so idle watts with the engine stopped and with llama.cpp loaded are empty. 18.0 W is the reading with vLLM loaded.
12. **Failed requests.** Six single requests failed and were kept in the counts as failures (five on the A4000 and one on the Titan RTX, all llama.cpp, 10-page prompts). No cell was thrown away.
13. **Second label defect on the AMD card.** One R9700 row describes its memory formula as "measured with nvidia-smi". That text was typed into the folding script for every card. The R9700 reading came from the kernel driver, not from nvidia-smi. The published row keeps the text as recorded.
14. **Synthetic text, provisional waits.** The prompts are generated filler. No wait time has been called too long; wait lines say "provisional".
15. **Not checked by a second reader.** The rows were folded from the raw files by script and re-folded for this export (the output matched, apart from the label above). Nobody has gone through them against the raw files by hand.
