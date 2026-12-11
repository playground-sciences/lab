#!/usr/bin/env python3
"""make-pool.py — fixed prompt pool for `vllm bench serve --dataset-name custom`.
Each line: {"prompt": <text>, "output_len": N}. Prompts are unique from token 1 (random lead) so no prefix cache can help.
Length is targeted in TOKENS using ~5.2 chars/token (calibrated on one card: 3.6 gave 4,271 tok for a 6,144 target with Qwen3.5's tokenizer); the server's own usage.prompt_tokens is what gets recorded.
usage: make-pool.py --tokens 6144 --n 200 --seed 0 --out pools/pool-6144.jsonl"""
import argparse, json, random, hashlib
ap = argparse.ArgumentParser(); ap.add_argument("--tokens", type=int, default=6144); ap.add_argument("--n", type=int, default=200)
ap.add_argument("--seed", type=int, default=0); ap.add_argument("--out", required=True); ap.add_argument("--output-len", type=int, default=200)
a = ap.parse_args(); rng = random.Random(a.seed)
SUBJ = "the ledger the county clerk a sprayer retrofit the hearing the pole barn the farm office the zoning board a lease the invoice the tenant the parcel the appraisal the auditor the co-op".split(" the ")
VERB = ["recorded","disputed","amended","filed","measured","delayed","approved","rejected","forwarded","indexed","audited","scheduled","withheld","returned","re-issued"]
OBJ = ["the easement","three invoices","a prior ruling","the 2019 survey","the drainage map","two affidavits","the quarterly totals","the seed order","a late fee","the boundary pins","the warranty claim","the signed minutes"]
TAIL = ["before the deadline.","without notice.","after the inspection.","per the standing order.","under protest.","pending counsel's review.","in the second quarter.","at the clerk's request."]
def sentence(r): return f"{r.choice(SUBJ).strip().capitalize()} {r.choice(VERB)} {r.choice(OBJ)} {r.choice(TAIL)}"
chars = int(a.tokens * 5.2)
with open(a.out, "w") as f:
    for i in range(a.n):
        r = random.Random(f"{a.seed}:{i}")
        lead = f"Case {hashlib.sha1(f'{a.seed}:{i}'.encode()).hexdigest()[:10]} summary {i}. "
        body = []
        while sum(len(s) + 1 for s in body) + len(lead) < chars: body.append(sentence(r))
        text = lead + " ".join(body) + "\n\nIn one paragraph, state what should happen next and which items are still open."
        f.write(json.dumps({"prompt": text, "output_len": a.output_len}) + "\n")
print(f"wrote {a.n} prompts ~{a.tokens} tok each → {a.out}  sha256 {hashlib.sha256(open(a.out,'rb').read()).hexdigest()[:16]}")
