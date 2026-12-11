*Draft.*

# Bench

"This graphics card does 118 tokens per second."

Is that good? Hard to say. A token is a word-piece, the unit a language model counts in, and nobody thinks in word-pieces.

Try it this way: "it writes 11 pages a minute." Now you can picture it.

This branch measures graphics cards (the part of a computer that runs AI models) in pages. Same model, same prompts, and as close to the same method as we could get on every card, so the cards can be compared. The differences are listed in [the scores](scores.md).

## Three numbers, plus one

| Number | Plain meaning |
|---|---|
| Pages read per minute | How fast the card takes in a document it has not seen before. |
| Pages written per minute, per user | How fast each person gets their answer. |
| Pages held open | How much text the card can keep in memory at once. |
| Idle power per year | What it uses when left on, doing nothing. |

A page here is 500 words.

## Why you might care

If you want a model running at home, the card is the big choice. Our own older results could not be laid side by side: they differed by machine, software version, prompt length and power method all at once. So we started over with one method.

## What is in this branch

| Page | What you get |
|---|---|
| [`how.md`](how.md) | The sums behind each number, and what is held the same. |
| [`scores.md`](scores.md) | A table for five cards, and a list of what to keep in mind. |
| [`try-it.md`](try-it.md) | How to get page numbers for your own card by hand. |
| [`METHOD.md`](METHOD.md) | The full method: formulas, what is held the same, what is not measured, known flaws. |
| [`kit/`](kit/) | The scripts that run one card and fold the output into rows (draft). |
| [`results/`](results/) | The result rows for the five cards, with what was removed before publishing. |

## Where it stands

**Five cards measured** on a first pass. One more had not finished when this was written. The kit of scripts is a **first draft**, and the result rows have not had a second-reader check against the raw files. Treat the scores as a first look.

There is no pass or fail. We report what each card did. You decide what is fast enough.
