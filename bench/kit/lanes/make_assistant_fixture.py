#!/usr/bin/env python3
"""Builds fixtures/assistant_turn.json: a SYNTHETIC request shaped like a chat-assistant turn that carries many tools.
No real request body was used (only counts were available), so every byte here is generated.
Shape: 44 tools totalling 59,477 bytes (compact JSON of the tools array), a ~70 KB system block, 2 messages.
Deterministic: no randomness, the same output every run."""
import json, os

TARGET_TOOLS_BYTES = 59477
SYSTEM_BYTES = 70000
HERE = os.path.dirname(os.path.abspath(__file__))

NOUNS = ["document", "project", "folder", "comment", "task", "channel", "message", "contact", "company", "calendar_event",
         "file", "tag", "view", "template", "notification", "member", "link", "draft", "note", "attachment", "report"]
VERBS = ["list", "read", "create", "update", "delete", "search", "move", "share"]
FILL = ("Use this tool when the person asks to work with this kind of item. Arguments are validated before the call runs, "
        "identifiers must come from an earlier result, and nothing is changed unless the call succeeds. Results are returned "
        "as structured text and may be truncated when large. Ask the person before any call that removes or shares content. ")


def tool(i, desc_pad):
    verb = VERBS[i % len(VERBS)]
    noun = NOUNS[(i * 5 + i // 8) % len(NOUNS)]
    name = "%s_%s_%02d" % (verb, noun, i)
    props = {"id": {"type": "string", "description": "Identifier of the %s, copied from an earlier result." % noun},
             "query": {"type": "string", "description": "Free text to match against titles and bodies."},
             "limit": {"type": "integer", "description": "Maximum number of results, 1 to 50."}}
    req = ["id"] if verb in ("read", "update", "delete", "move", "share") else (["query"] if verb in ("search", "list") else ["title"])
    if verb in ("create", "update"):
        props["title"] = {"type": "string", "description": "Title for the %s." % noun}
        props["content"] = {"type": "string", "description": "Body text for the %s." % noun}
    desc = "%s a %s. %s" % (verb.capitalize(), noun.replace("_", " "), FILL * desc_pad)
    return {"type": "function", "function": {"name": name, "description": desc,
            "parameters": {"type": "object", "properties": props, "required": req}}}


def build_tools():
    lo, hi = 0, 40
    while lo < hi:  # smallest padding count that reaches the target
        mid = (lo + hi) // 2
        size = len(json.dumps([tool(i, mid) for i in range(44)], separators=(",", ":")))
        if size >= TARGET_TOOLS_BYTES:
            hi = mid
        else:
            lo = mid + 1
    tools = [tool(i, max(lo - 1, 0)) for i in range(44)]
    # spread the remaining bytes over the descriptions, then fix the last few bytes on tool 0
    short = TARGET_TOOLS_BYTES - len(json.dumps(tools, separators=(",", ":")))
    per, rem = divmod(short, 44)
    for i, t in enumerate(tools):
        n = per + (1 if i < rem else 0)
        t["function"]["description"] += (FILL * 4)[:n]
    assert len(json.dumps(tools, separators=(",", ":"))) == TARGET_TOOLS_BYTES
    return tools


def build_system():
    para = ("Rule %d. When the person asks for something that needs their documents, projects or messages, look first with a search or "
            "list tool, read the item you need, and only then answer. Keep answers short and plain. Never invent identifiers. "
            "If a tool call fails, say so once and offer one next step. Do not repeat the person's request back to them. ")
    out, i = "You are the in-app assistant. Follow these rules exactly.\n", 1
    while len(out) < SYSTEM_BYTES:
        out += para % i + "\n"
        i += 1
    return out[:SYSTEM_BYTES]


def main():
    tools = build_tools()
    fx = {"note": ("SYNTHETIC fixture. No real captured request body was used; only counts were available (a translator log said 'kept 44 of 173 tools (59477 bytes)'). "
                   "Shape matched to those counts: 44 tools, tools array = %d bytes compact JSON, system block = %d bytes (about 70 KB), 2 messages. "
                   "All names and text are generated filler; no user content. Built by make_assistant_fixture.py." % (
                       len(json.dumps(tools, separators=(",", ":"))), SYSTEM_BYTES)),
          "system": build_system(), "tools": tools,
          "user_messages": ["Find my notes about the quarterly planning meeting and tell me what is in them.",
                            "Create a new task called follow up with the vendor and put it in the current project.",
                            "What did I comment on yesterday?", "Open the newest draft and summarise it in two lines.",
                            "Share the budget document with the finance channel.", "Search for anything mentioning the move to the new office.",
                            "List my open tasks.", "Read the template called weekly report.", "Who is on the project team?",
                            "Add a note to the vendor contact saying I called today.", "Delete the draft I made by mistake.",
                            "Move the planning folder under archive.", "Show me the latest message in the general channel.",
                            "Update the title of the report to Final Report.", "Find the attachment from last week's email.",
                            "Search comments for the word deadline.", "What is on my calendar tomorrow?",
                            "Link the budget document to the planning project.", "Tag the contract file as signed.", "Hello, what can you do?"]}
    os.makedirs(os.path.join(HERE, "fixtures"), exist_ok=True)
    with open(os.path.join(HERE, "fixtures", "assistant_turn.json"), "w") as f:
        json.dump(fx, f, indent=1)
    print("tools bytes", len(json.dumps(tools, separators=(",", ":"))), "system bytes", len(fx["system"]))


if __name__ == "__main__":
    main()
