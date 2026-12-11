# dig: the scores

*Draft.*

Every number here comes from runs on one person's own pile. One pile is a start, not a study.

## The gate

**First pass.** A small, cheap model proposed 40 quotes. 6 failed the gate (15%). The surprise: none were reworded. All 6 were real quotes pinned to the wrong row. A real quote with a false address is worse than a fake one, because it looks checkable.

**After the gate learned to fix addresses.** 72 proposed: 65 exact, 7 re-addressed, 0 rejected.

**A bigger run.** From our run log (raw output not re-counted): 69 sessions (one saved chat each), 7,281 things said. The gate kept 383 quotes and turned away 100. That is 20.7% rejected, about one in five.

**The audit.** Three automated reviewers went over our first write-up: one for evidence, one for flattery, one for gaps. More than 25 spot-checked quotes held up word for word. The reviewers also caught a quote with one word dropped inside the quotation marks, and figures written in quote style that appeared nowhere in the source. Those were cut, after a person approved the fixes.

## Misses

| What went wrong | The number |
|---|---|
| Our trimming script could not see one kind of message: things typed while the AI was still busy. | 1,577 messages across 40 sessions, invisible until fixed |
| A minimum length of 24 characters threw away the shortest lines, which included some of the best. | A whole category vanished |
| We said four workers (copies of the job running side by side) would be faster than one. | 1.80 seconds per batch (a group of rows sent at once) with four, 1.41 with one. Claim retracted. |
| A model that "thinks out loud" wrote about 10,000 characters of reasoning to produce about 250 characters of answer. | About 36 seconds per batch |
| That thinking also ate the answer budget. | Half the batches in the first test run came back empty |

A model without the thinking step got through a 246-row chunk in 90 to 160 seconds.

## What we have not measured

Anything on a second pile. We have only run this on one.
