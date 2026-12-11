#!/usr/bin/env python3
"""Lane 5, Edit: document already held by the server; small change at start/middle/end; one-page answer.

Usage: edit_lane.py --url URL --model NAME --engine llama|vllm --out DIR --tag TAG [--smoke]
Standard library only. Writes DIR/TAG.json and DIR/TAG.requests.jsonl. Always exits 0.

Per (size, position): re-warm the server with the ORIGINAL document (question, 1 token out),
then send the edited document + same question (streamed, up to 600 tokens) and time it.
Cold baseline: original document behind a unique nonce line so nothing can be cached.
Edit text varies per trial (trial number inside the replacement sentence) so vLLM's prefix cache
cannot already hold the edited text from an earlier trial.
Page = 500 words (spec section 3). Document text = sentences from fixtures/pool-doc.jsonl
(the first 12 lines of the 10-page pool, made by make-pool.py), taken in file order, so it is deterministic.
"""
import argparse, http.client, json, os, re, statistics, sys, time, traceback
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
POOL = os.path.join(HERE, "fixtures", "pool-doc.jsonl")
WORDS_PER_PAGE = 500
QUESTION = ("Write a one-page summary (about 500 words) of the document above, "
            "mentioning every parcel, hearing and invoice it names, in plain prose.")
SYSTEM = "You are a careful assistant that edits and summarises office documents."
MAX_OUT = 600


def stream_chat(url, body, timeout=900):
    """Streamed chat completion. Returns dict of timings; never raises."""
    u = urlparse(url)
    r = {"ok": False, "error": None, "ttft_s": None, "total_s": None, "prompt_tokens": None,
         "cached_tokens": None, "completion_tokens": None, "text_chars": 0, "finish": None}
    t0 = time.perf_counter()
    try:
        conn = http.client.HTTPConnection(u.hostname, u.port or 80, timeout=timeout)
        conn.request("POST", (u.path.rstrip("/") or "") + "/v1/chat/completions", json.dumps(body),
                     {"Content-Type": "application/json"})
        resp = conn.getresponse()
        if resp.status != 200:
            r["error"] = "HTTP %d: %s" % (resp.status, resp.read(400).decode("utf8", "replace"))
            r["total_s"] = time.perf_counter() - t0
            return r
        ncontent = 0
        while True:
            line = resp.readline()
            if not line:
                break
            line = line.decode("utf8", "replace").strip()
            if not line.startswith("data:"):
                continue
            data = line[5:].strip()
            if data == "[DONE]":
                break
            try:
                ch = json.loads(data)
            except ValueError:
                continue
            if ch.get("usage"):
                us = ch["usage"]
                r["prompt_tokens"] = us.get("prompt_tokens", r["prompt_tokens"])
                r["completion_tokens"] = us.get("completion_tokens", r["completion_tokens"])
                d = us.get("prompt_tokens_details") or {}
                if d.get("cached_tokens") is not None:
                    r["cached_tokens"] = d["cached_tokens"]
            tm = ch.get("timings")  # llama.cpp
            if tm:
                if tm.get("cache_n") is not None:
                    r["cached_tokens"] = tm["cache_n"]
                if tm.get("prompt_n") is not None and r["prompt_tokens"] is None:
                    r["prompt_tokens"] = tm["prompt_n"] + (tm.get("cache_n") or 0)
                r["server_timings"] = {k: tm.get(k) for k in ("prompt_ms", "predicted_ms", "prompt_per_second", "predicted_per_second")}
            for c in ch.get("choices") or []:
                dl = c.get("delta") or {}
                txt = (dl.get("content") or "") + (dl.get("reasoning_content") or "") + (dl.get("reasoning") or "")
                if txt:
                    r["text_chars"] += len(txt)
                    if r["ttft_s"] is None:
                        r["ttft_s"] = time.perf_counter() - t0
                    ncontent += 1
                if c.get("finish_reason"):
                    r["finish"] = c["finish_reason"]
        r["total_s"] = time.perf_counter() - t0
        r["stream_chunks"] = ncontent
        r["ok"] = r["ttft_s"] is not None
        if not r["ok"]:
            r["error"] = "no content received"
        conn.close()
    except Exception as e:  # noqa
        r["error"] = "%s: %s" % (type(e).__name__, e)
        r["total_s"] = time.perf_counter() - t0
    return r


def sentences():
    out = []
    with open(POOL) as f:
        for line in f:
            t = json.loads(line)["prompt"]
            out += [s.strip() + "." for s in re.split(r"(?<=\.)\s+", t) if s.strip()]
    return out


def build_doc(pages, sents):
    """Return list of sentences totalling >= pages*500 words (cycling the pool if short)."""
    need = pages * WORDS_PER_PAGE
    out, n, i = [], 0, 0
    while n < need:
        s = sents[i % len(sents)]
        if i >= len(sents):  # cycled: keep unique
            s = "(%d) %s" % (i // len(sents), s)
        out.append(s)
        n += len(s.split())
        i += 1
    return out


def body_for(doc_text, args, max_tokens):
    b = {"model": args.model, "stream": True, "stream_options": {"include_usage": True},
         "temperature": 0, "seed": 0, "max_tokens": max_tokens,
         "chat_template_kwargs": {"enable_thinking": False},
         "messages": [{"role": "system", "content": SYSTEM},
                      {"role": "user", "content": "DOCUMENT\n\n" + doc_text + "\n\n" + QUESTION}]}
    if args.engine == "llama":
        b["cache_prompt"] = True
    return b


def pct(v, p):
    v = sorted(v)
    return v[min(len(v) - 1, int(round(p / 100 * (len(v) - 1))))]


def stat(v):
    v = [x for x in v if x is not None]
    if not v:
        return None
    return {"n": len(v), "median": statistics.median(v), "p90": pct(v, 90), "min": min(v), "max": max(v)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--engine", required=True, choices=["llama", "vllm"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--pages", default="10,50")
    args = ap.parse_args()
    trials = 3 if args.smoke else 10
    cold_trials = 2 if args.smoke else 3
    os.makedirs(args.out, exist_ok=True)
    reqf = open(os.path.join(args.out, args.tag + ".requests.jsonl"), "w")
    summary = {"lane": "edit", "lane_no": 5, "engine": args.engine, "model": args.model, "url": args.url,
               "smoke": args.smoke, "trials_per_position": trials, "max_out_tokens": MAX_OUT,
               "page_words": WORDS_PER_PAGE, "started": time.strftime("%FT%TZ", time.gmtime()), "cells": {}, "errors": []}
    t_start = time.time()
    try:
        sents = sentences()
        for pages in [int(x) for x in args.pages.split(",")]:
            doc = build_doc(pages, sents)
            n = len(doc)
            orig = " ".join(doc)
            words = len(orig.split())
            cells = summary["cells"]
            rows_by = {}

            def rec(kind, pos, trial, r, extra=None):
                row = {"pages": pages, "kind": kind, "position": pos, "trial": trial, "doc_words": words}
                row.update(r)
                if extra:
                    row.update(extra)
                reqf.write(json.dumps(row) + "\n")
                reqf.flush()
                rows_by.setdefault((kind, pos), []).append(row)
                return row

            # cold baseline
            for t in range(cold_trials):
                nonce = "[run %s-%d-%d-%d]\n" % (args.tag, pages, t, int(time.time()))
                r = stream_chat(args.url, body_for(nonce + orig, args, MAX_OUT))
                rec("cold", "none", t, r)
            # edits
            idx = {"start": 1, "middle": n // 2, "end": n - 2}
            for pos, k in idx.items():
                for t in range(trials):
                    w = stream_chat(args.url, body_for(orig, args, 1))
                    rec("rewarm", pos, t, w)
                    edited = list(doc)
                    old = edited[k]
                    edited[k] = "Amendment %d-%s: the clerk replaced this entry on trial %d with a revised note of %d words." % (t, pos, t, len(old.split()))
                    r = stream_chat(args.url, body_for(" ".join(edited), args, MAX_OUT))
                    rec("edit", pos, t, r, {"edited_sentence_index": k, "sentences": n,
                                            "rewarm_cached": w.get("cached_tokens"), "rewarm_prompt": w.get("prompt_tokens")})
            for (kind, pos), rows in rows_by.items():
                if kind == "rewarm":
                    continue
                oks = [x for x in rows if x["ok"]]
                pt = [x["prompt_tokens"] for x in oks if x["prompt_tokens"]]
                ct = [x["cached_tokens"] for x in oks if x["cached_tokens"] is not None]
                gen = [x["completion_tokens"] for x in oks if x["completion_tokens"]]
                dec = [x["completion_tokens"] / max(x["total_s"] - x["ttft_s"], 1e-9) for x in oks if x["completion_tokens"] and x["total_s"] > x["ttft_s"]]
                cells["%dp_%s" % (pages, pos if kind == "edit" else "cold")] = {
                    "pages": pages, "kind": kind, "position": pos, "requests": len(rows), "ok": len(oks),
                    "failures": [x["error"] for x in rows if not x["ok"]][:3],
                    "doc_words": words, "prompt_tokens_median": statistics.median(pt) if pt else None,
                    "cached_tokens_median": statistics.median(ct) if ct else None,
                    "cached_fraction_median": statistics.median([c / p for c, p in zip(ct, pt)]) if ct and len(ct) == len(pt) else None,
                    "ttft_s": stat([x["ttft_s"] for x in oks]), "total_s": stat([x["total_s"] for x in oks]),
                    "reply_tokens_median": statistics.median(gen) if gen else None,
                    "decode_tok_per_s_median": statistics.median(dec) if dec else None}
    except Exception:
        summary["errors"].append(traceback.format_exc())
    summary["wall_minutes"] = round((time.time() - t_start) / 60, 2)
    summary["finished"] = time.strftime("%FT%TZ", time.gmtime())
    reqf.close()
    with open(os.path.join(args.out, args.tag + ".json"), "w") as f:
        json.dump(summary, f, indent=1)
    print("edit lane done in %.1f min; cells: %s; errors: %d" % (summary["wall_minutes"], ",".join(summary["cells"]), len(summary["errors"])))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception:
        traceback.print_exc()
        sys.exit(0)
