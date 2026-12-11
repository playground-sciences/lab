#!/usr/bin/env bash
# One served cell with the pinned client (vllm bench serve from vllm/vllm-openai:v0.27.1) against any OpenAI-chat endpoint.
# usage: cell.sh <url> <served-model-name> <pool.jsonl> <N> <num-prompts> <out-len> <tag> [extra-body-json]
# env: RUNTIME=docker|podman  RAW=<raw dir>  TOK=<dir with tokenizer.json>  VIMG=...  TELCMD="<cmd writing telemetry to \$1>"
set -uo pipefail
URL=$1; MODEL=$2; POOL=$3; N=$4; NP=$5; OL=$6; TAG=$7; EB=${8:-'{"cache_prompt": false}'}
RUNTIME=${RUNTIME:-docker}; RAW=${RAW:-$PWD/raw}
TOK=${TOK:?set TOK to the folder holding tokenizer.json}; VIMG=${VIMG:-localhost/vllm-bench:v0.27.1}
mkdir -p "$RAW"
[ -n "${TELCMD:-}" ] && { $TELCMD "$RAW/$TAG.telemetry.csv" & TP=$!; }
$RUNTIME run --rm --network host -v "$RAW:/out" -v "$POOL:/pool.jsonl:ro" -v "$TOK:/tok:ro" --entrypoint vllm "$VIMG" bench serve \
  --backend openai-chat --base-url "$URL" --endpoint /v1/chat/completions --model "$MODEL" --tokenizer /tok \
  --dataset-name custom --dataset-path /pool.jsonl --custom-output-len "$OL" --skip-chat-template --extra-body "$EB" \
  --max-concurrency "$N" --request-rate inf --num-prompts "$NP" --ignore-eos --seed 0 \
  --percentile-metrics ttft,tpot,itl,e2el --metric-percentiles 50,95,99 --save-result --result-dir /out --result-filename "$TAG.json" > "$RAW/$TAG.client.log" 2>&1
RC=$?; [ -n "${TP:-}" ] && { sleep 2; kill $TP 2>/dev/null; wait $TP 2>/dev/null; }
python3 - "$RAW/$TAG.json" "$N" <<'PY' 2>/dev/null || echo "cell $TAG: no result json (rc=$RC) -> censored"
import json,sys
d=json.load(open(sys.argv[1])); n=sys.argv[2]
print(f"N={n} completed {d['completed']}/{d['num_prompts']} in_tok_mean {d['total_input_tokens']/max(d['completed'],1):.0f} ttft p50 {d['median_ttft_ms']/1000:.2f}s p95 {d['p95_ttft_ms']/1000:.2f}s p99 {d['p99_ttft_ms']/1000:.2f}s | tpot mean {d['mean_tpot_ms']:.1f}ms ({1000/d['mean_tpot_ms']:.1f} tok/s/user) | out_tput {d['output_throughput']:.1f} tok/s")
PY
