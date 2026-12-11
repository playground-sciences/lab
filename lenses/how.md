*Draft.*

# How lenses work

"What should I cook tonight?" Ask it three ways. What is in the fridge? How much time is there? Who is eating? Each answer alone is a bad dinner plan. Together they are a good one. (Made-up example.)

That is the method: pick the lenses, look through each one alone, then lay the views side by side. We have used it three ways.

## 1. Lenses on a person

A person works in modes. These three are real. They belong to the lab's founder, who chose to share them here. It is the one personal sample in this repo. One maps wide: find the biggest version of the idea before choosing anything. One trims to the base: cut back to the smallest thing that is still the idea, and ship that. One borrows: notice when two systems share the same bones, and carry what works from one to the other.

We write each mode down as a skill: a set of plain instructions a general AI model can follow. Four were drafted. Nothing was trained.

## 2. Lenses as small specialist models

The idea: keep one base model and clip on small add-ons called adapters, one per lens. An adapter is a small file of extra numbers that nudges the base model toward one job.

| Part | Its job |
|---|---|
| Adapter | The lean: the habit or style of that lens. |
| Retrieval | The receipts: it looks up real source text, so an answer can point at where it came from. |
| Test loop | The observer: it scores the output and says keep or fix. |

Two rules ride along, as the design for future work. Private or sensitive data never goes into an adapter; that kind of lens gets retrieval only. And nothing learned is switched on until a person approves it. The add-ons trained so far (two runs, one job) used a pattern list that included its owner's own map; they are not published.

One piece of this has scores: the trained add-ons, for one job. They are not flattering. See [`scores.md`](scores.md).

## 3. Lenses on a project or product

A product can be seen as hardware, as software, as the people using it. A plan that looks finished through one lens can look half-built through the next.

## The order that works

1. Name the big thing.
2. Pick a few lenses. Three is a fine start.
3. Look through one at a time and write down what you see.
4. Compare. Mark where they agree and where they clash.
