*Draft.*

# Contributing

Welcome. This lab is small and early, and a good question is worth as much as a good patch.

## Three things you can send

**A recipe.** A way of turning a pile of someone's own stuff into something useful. Say what goes in, what comes out, and how a person would run it on a small computer.

**A test.** A way to check that a recipe worked. Write the bar first: the score it must reach, set down before you run it. Say what a pass and a fail look like.

**A result.** What you measured. A result needs two things or we cannot take it:

1. The raw rows: every run, not only the average.
2. The method: the exact steps, versions and settings, so someone else can repeat it.

Bench rows carry machine details. Run `bench/kit/tools/scrub_rows.py` on them first and send only its output; it removes host names, card serials and bus addresses and lists what it changed.

If your idea lost, send that too. A loss with a date on it is data.

## How to send it

Open an issue to talk first, or a pull request if you already have the change. Keep one idea per request. Plain words, short pages, a tiny example before the theory. `VOICE.md` has the rules.

## Never send personal data

Not yours, not anyone else's. No names, health or family details, private quotes, client or case material, addresses or account details. If your test needs a pile of text, use made-up text, or text that is already public and that you may share. Label which one it is.

If something personal lands here by mistake, tell us through `SECURITY.md` and do not paste it into a public issue.

## Licence

By sending a change you agree that it can go out under the terms in `README.md` (Apache-2.0 or MIT, your choice).
