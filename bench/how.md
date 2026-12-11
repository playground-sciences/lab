*Draft.*

# How the bench works

This is the short version. The full method, with every formula and the list of flaws, is in [METHOD.md](METHOD.md). The scripts are in [kit/](kit/) (a first draft) and the rows in [results/](results/).

## First, a page

One page is 500 words. For the model we test, 500 words came to 636 tokens, measured with that model's own word-splitter. Divide tokens by 636 and you have pages.

## The three numbers

**Pages read per minute.** Send a document of about 10 pages from one person. Time the wait until the first word of the answer. That wait is the card reading.

```
6,154 tokens in, first word after 1.223 seconds
6,154 / 1.223 x 60 / 636 = 474.7 pages a minute
```

**Pages written per minute, per user.** Once the answer is flowing, count tokens per second.

```
117.598 tokens a second x 60 / 636 = 11.09 pages a minute
```

**Pages held open.** Load the model, see how much card memory is left, and work out how many tokens of text fit. Divide by 636. The two engines work this out differently; see [scores](scores.md).

## The power number

Let the card sit idle for ten minutes. Read its power draw once a second. Average the watts.

```
10.95 watts x 8.766 = 96.0 kilowatt-hours a year
```

(8.766 is the hours in a year, divided by a thousand.)

## Held the same on every card

- One model: Qwen3.5-9B in 4-bit form (compressed).
- One fixed set of prompts with a recorded checksum. The kit refuses to run on a mismatch.
- 200 requests per test (20 on the 50-page tests), three times over, with replies of 200 tokens.
- Ten minutes of warm-up load before anything counts.
- Two engines (programs that run the model), llama.cpp and vLLM, each scored on its own. They load different 4-bit files.

## How results are reported

Each test runs three times. The headline is the median, the middle of the three. The lowest and highest sit next to it, so you can see the spread.

Tests also run with 1, 4, 8 and 16 people at once.

## No pass or fail

Nobody has decided what wait is too long. Wait-time lines are marked provisional and nothing is ranked. A test that cannot run still gets a row with a status such as "will not fit", "skipped" or "not run". The reason is in the run notes.
