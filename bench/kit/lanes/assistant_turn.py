#!/usr/bin/env python3
"""Lane 8, Assistant turn: the shape a tool-using chat assistant sends (large fixed system block, 44 tool descriptions, short user message,
streamed reply up to 200 tokens, tool_choice auto). Fixture: fixtures/assistant_turn.json (SYNTHETIC unless its note says otherwise).

Usage: assistant_turn.py --url URL --model NAME --engine llama|vllm --out DIR --tag TAG [--smoke]
Standard library only. Writes DIR/TAG.json and DIR/TAG.requests.jsonl. Always exits 0.

Cells: cold (a unique nonce line at the top of the system block, so no prefix can be cached), warm (same fixed block,
new short user message, after one priming request), warm4 (4 requests at once, warm). 20 trials each (3 in smoke; warm4 = 5 rounds, 2 in smoke).
"""
import argparse, http.client, json, os, statistics, sys, threading, time, traceback
from urllib.parse import urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
MAX_OUT = 200


def stream_chat(url, body, timeout=900):
    u = urlparse(url)
    r = {"ok": False, "error": None, "ttft_s": None, "total_s": None, "prompt_tokens": None, "cached_tokens": None,
         "completion_tokens": None, "text_chars": 0, "finish": None, "kind": None, "tool_valid": None, "tool_name": None}
    calls = {}
    t0 = time.perf_counter()
    try:
        conn = http.client.HTTPConnection(u.hostname, u.port or 80, timeout=timeout)
        conn.request("POST", (u.path.rstrip("/") or "") + "/v1/chat/completions", json.dumps(body), {"Content-Type": "application/json"})
        resp = conn.getresponse()
        if resp.status != 200:
            r["error"] = "HTTP %d: %s" % (resp.status, resp.read(400).decode("utf8", "replace"))
            r["total_s"] = time.perf_counter() - t0
            return r
        text = ""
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
            tm = ch.get("timings")
            if tm:
                if tm.get("cache_n") is not None:
                    r["cached_tokens"] = tm["cache_n"]
                if tm.get("prompt_n") is not None and r["prompt_tokens"] is None:
                    r["prompt_tokens"] = tm["prompt_n"] + (tm.get("cache_n") or 0)
            for c in ch.get("choices") or []:
                dl = c.get("delta") or {}
                got = False
                if dl.get("content"):
                    text += dl["content"]; got = True
                if dl.get("reasoning_content") or dl.get("reasoning"):
                    got = True
                for tc in dl.get("tool_calls") or []:
                    got = True
                    e = calls.setdefault(tc.get("index", 0), {"name": "", "args": ""})
                    fn = tc.get("function") or {}
                    e["name"] += fn.get("name") or ""
                    e["args"] += fn.get("arguments") or ""
                if got and r["ttft_s"] is None:
                    r["ttft_s"] = time.perf_counter() - t0
                if c.get("finish_reason"):
                    r["finish"] = c["finish_reason"]
        r["total_s"] = time.perf_counter() - t0
        r["text_chars"] = len(text)
        r["ok"] = r["ttft_s"] is not None
        if not r["ok"]:
            r["error"] = "no content received"
        if calls:
            r["kind"] = "tool_call"
            r["n_tool_calls"] = len(calls)
        else:
            r["kind"] = "text"
        conn.close()
    except Exception as e:  # noqa
        r["error"] = "%s: %s" % (type(e).__name__, e)
        r["total_s"] = time.perf_counter() - t0
    r["_calls"] = calls
    return r


def check_calls(r, tools):
    byname = {t["function"]["name"]: t["function"] for t in tools}
    calls = r.pop("_calls", {})
    if not calls:
        return
    valid = True
    for e in calls.values():
        fn = byname.get(e["name"])
        try:
            args = json.loads(e["args"] or "{}")
            ok = fn is not None and isinstance(args, dict) and all(k in args for k in fn["parameters"].get("required", []))
        except ValueError:
            ok = False
        valid = valid and ok
    r["tool_name"] = ",".join(e["name"] for e in calls.values())
    r["tool_valid"] = valid


def pct(v, p):
    v = sorted(v)
    return v[min(len(v) - 1, int(round(p / 100 * (len(v) - 1))))]


def stat(v):
    v = [x for x in v if x is not None]
    return {"n": len(v), "median": statistics.median(v), "p90": pct(v, 90), "min": min(v), "max": max(v)} if v else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True); ap.add_argument("--model", required=True)
    ap.add_argument("--engine", required=True, choices=["llama", "vllm"])
    ap.add_argument("--out", required=True); ap.add_argument("--tag", required=True)
    ap.add_argument("--smoke", action="store_true")
    args = ap.parse_args()
    trials = 3 if args.smoke else 20
    rounds4 = 2 if args.smoke else 5
    os.makedirs(args.out, exist_ok=True)
    reqf = open(os.path.join(args.out, args.tag + ".requests.jsonl"), "w")
    lock = threading.Lock()
    fx = json.load(open(os.path.join(HERE, "fixtures", "assistant_turn.json")))
    tools, users = fx["tools"], fx["user_messages"]
    summary = {"lane": "assistant_turn", "lane_no": 8, "engine": args.engine, "model": args.model, "url": args.url, "smoke": args.smoke,
               "fixture_note": fx["note"], "max_out_tokens": MAX_OUT, "trials": trials, "warm4_rounds": rounds4,
               "started": time.strftime("%FT%TZ", time.gmtime()), "cells": {}, "errors": []}
    t_start = time.time()

    def body(system, user):
        b = {"model": args.model, "stream": True, "stream_options": {"include_usage": True}, "temperature": 0, "seed": 0,
             "max_tokens": MAX_OUT, "tools": tools, "tool_choice": "auto", "chat_template_kwargs": {"enable_thinking": False},
             "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
        if args.engine == "llama":
            b["cache_prompt"] = True
        return b

    def run(cell, trial, system, user, extra=None):
        r = stream_chat(args.url, body(system, user))
        check_calls(r, tools)
        row = {"cell": cell, "trial": trial, "user_msg_chars": len(user)}
        row.update(r)
        if extra:
            row.update(extra)
        with lock:
            reqf.write(json.dumps(row) + "\n"); reqf.flush()
        return row

    def summarize(name, rows, wall=None):
        oks = [x for x in rows if x["ok"]]
        pt = [x["prompt_tokens"] for x in oks if x["prompt_tokens"]]
        ct = [x["cached_tokens"] for x in oks if x["cached_tokens"] is not None]
        tc = [x for x in oks if x["kind"] == "tool_call"]
        s = {"requests": len(rows), "ok": len(oks), "failures": [x["error"] for x in rows if not x["ok"]][:3],
             "ttft_s": stat([x["ttft_s"] for x in oks]), "total_s": stat([x["total_s"] for x in oks]),
             "prompt_tokens_median": statistics.median(pt) if pt else None,
             "cached_tokens_median": statistics.median(ct) if ct else None,
             "reply_tokens_median": statistics.median([x["completion_tokens"] for x in oks if x["completion_tokens"]] or [0]),
             "tool_call_replies": len(tc), "text_replies": len(oks) - len(tc),
             "tool_calls_valid": sum(1 for x in tc if x["tool_valid"]), "tool_calls_invalid": sum(1 for x in tc if not x["tool_valid"])}
        if wall is not None:
            s["round_wall_s"] = stat(wall)
        summary["cells"][name] = s

    try:
        base = fx["system"]
        # cold: nonce at top of the system block
        rows = [run("cold", t, "[run %s cold %d %d]\n%s" % (args.tag, t, int(time.time() * 1000), base), users[t % len(users)]) for t in range(trials)]
        summarize("cold", rows)
        # warm: prime with the fixed block once, then new short user messages
        run("prime", 0, base, "Hello.")
        rows = [run("warm", t, base, users[t % len(users)]) for t in range(trials)]
        summarize("warm", rows)
        # warm, 4 at once
        rows, walls = [], []
        for rd in range(rounds4):
            out = [None] * 4
            def w(i):
                out[i] = run("warm4", rd * 4 + i, base, users[(rd * 4 + i + 7) % len(users)], {"round": rd})
            th = [threading.Thread(target=w, args=(i,)) for i in range(4)]
            t0 = time.perf_counter()
            [x.start() for x in th]; [x.join() for x in th]
            walls.append(time.perf_counter() - t0)
            rows += out
        summarize("warm4", rows, walls)
    except Exception:
        summary["errors"].append(traceback.format_exc())
    summary["wall_minutes"] = round((time.time() - t_start) / 60, 2)
    summary["finished"] = time.strftime("%FT%TZ", time.gmtime())
    reqf.close()
    with open(os.path.join(args.out, args.tag + ".json"), "w") as f:
        json.dump(summary, f, indent=1)
    print("assistant_turn done in %.1f min; cells: %s; errors: %d" % (summary["wall_minutes"], ",".join(summary["cells"]), len(summary["errors"])))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception:
        traceback.print_exc()
        sys.exit(0)
