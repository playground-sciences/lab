# Playground Sciences

*Draft. Early days.*

An open lab for one question: **what can a small computer at home learn from your own stuff, and how do you check that it got it right?**

Your notes, photos, old projects and chats are a pile of data about you. We build recipes for turning that pile into something useful, tests that say whether it worked, and benchmarks that measure how fast a graphics card reads and writes. Then we plan to give the recipes away.

## Seven branches

| # | Branch | In one line | Where it stands |
|---|---|---|---|
| 1 | [`dig/`](dig/) | Pull real quotes and facts out of a messy pile and prove each is real. | Built (code not in this repo yet) |
| 2 | [`patterns/`](patterns/) | Find the ways of working that carry from one job to the next. | Measured (code not in this repo yet) |
| 3 | [`hello/`](hello/) | The first conversation: questions that get a person's stories out. | Written, not yet tried on people |
| 4 | [`lenses/`](lenses/) | Too big for one view? Look through several. | Exploring |
| 5 | [`notebook/`](notebook/) | Run experiments so we can't fool ourselves. | Built (code not in this repo yet) |
| 6 | [`bench/`](bench/) | How fast is a graphics card, in pages read and written? | Five cards measured |
| 7 | [`humans/`](humans/) | Desks, chairs, attention, and what fits in your head. | Drafts |

A branch has four core pages: what it is, how it works, the scores, and how to try it. A few carry extras, such as a method or a source list. Only `bench/` ships the code and the result rows today; the other branches describe work whose data stays home.

## Two promises

**The method goes out. Your data stays home.** We will publish recipes, tests and results. Never anyone's personal data, with one exception made on purpose: the founder shares three of his own working modes in `lenses/how.md`.

**We show our misses.** When a small trained model lost to a bigger one we did not train further, we wrote down the score. See `patterns/scores.md`.

## Words we use

| Word | Means here |
|---|---|
| pattern | A way of working that carries from one job to the next. |
| family | A group of related patterns. |
| lens | One question asked of the same pile. |
| gate | A check done by code: a quote stays only if its exact words are in the source. |
| bar | The score a test must reach, written down before it runs. |

## Why seven?

We cap top-level menus at seven. That is a bet, not a measurement; `humans/seven/` grades the evidence as weak. Up to four under each, then up to seven again. Ceilings, not quotas, for menus, not tables inside a page. See `humans/`.

## License

Code: Apache-2.0 or MIT, your choice (`LICENSE-APACHE`, `LICENSE-MIT`). Docs and the published result rows follow the same terms. To help, read `CONTRIBUTING.md`. To report a problem, read `SECURITY.md`.
