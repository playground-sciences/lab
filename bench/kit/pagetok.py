#!/usr/bin/env python3
"""pagetok.py - measured tokens per standard page for this model's tokenizer.
Standard page = 500 words (spec 3). Measured on the prompts of a pool jsonl (first 40): tokens/words * 500.
usage: pagetok.py <tokenizer.json> <pool.jsonl> [<pool2.jsonl> ...]   (run inside localhost/vllm-bench; prints JSON)"""
import json, sys, statistics as st
from tokenizers import Tokenizer
tok = Tokenizer.from_file(sys.argv[1]); out = {}
ratios = []
for p in sys.argv[2:]:
    toks, words = [], []
    for i, line in enumerate(open(p)):
        if i >= 40: break
        t = json.loads(line)["prompt"]; toks.append(len(tok.encode(t).ids)); words.append(len(t.split()))
    out[p.split("/")[-1]] = dict(tokens_mean=round(st.mean(toks)), words_mean=round(st.mean(words)))
    ratios.append(sum(toks) / sum(words))
r = st.mean(ratios)
out["page_tokens"] = round(r * 500)
out["rule"] = "tokens per 500 whitespace-split words, measured on pool prompts with the model tokenizer (synthetic pool text, NOT a fixed public text: see README)"
for k, v in list(out.items()):
    if isinstance(v, dict): v["pages"] = round(v["words_mean"] / 500, 2)
print(json.dumps(out))
