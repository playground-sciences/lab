# How patterns works

*Draft.*

Take one line from a job post we made up:

> "Got every order out with two of the five packers off sick."

Which way of working does it demand? Making do with less than the job needs. The proof: the exact words "with two of the five packers off sick". (This pattern is an example made up for this page. It is not on the lab's list.)

## The recipe

**1. Start with a rubric.** A list of patterns, each with an id, a name and a one-line description. You match against the description.

**2. Read one item at a time.** For a short item, mark up to three patterns. Zero is a correct answer.

**3. Quote or drop.** Every match needs an exact phrase from the item. No quote, no claim.

**4. Describe the leftovers, never name them.** A line shows a real pattern that is not on the list? Write one plain sentence. No title. Naming is a person's job.

**5. Grow families from the leftovers.** Our first pass left 550 described patterns. They grouped into 21 candidate families. Each was checked against 32 fresh job posts from 11 occupations. The bar: at least 3 posts across at least 2 fields. 16 cleared it. A person named, merged and cut. 13 remained. No family has been tested on a person yet.

## Why not let the math sort it?

We tried that first. An embedding turns text into a list of numbers, so similar text lands close together. Clustering draws circles around the crowds.

On 33,583 job-task and skill descriptions, the circles came out as industries: fishing, finance, aviation. 53% of items fit no circle. A second try on shorter text put 61% of everything into one giant blob.

So sorting needed judgment, a rubric and exact quotes.

## The test

149 examples with model-written, quote-checked answers (see [sources.md](sources.md)). Four measures:

| Measure | Plain meaning | Bar |
|---|---|---|
| Match score | Right patterns found? 0 to 1, lower for misses and false alarms. | 0.75 long posts, 0.70 short items |
| Made-up quotes | Evidence not in the text. | 0 |
| Quiet when it should be | When it says "nothing here", how often is that right? | 0.9 |
| Leftover handling | Are strays described, not forced onto the list? | Reported, no bar |

Where the text came from, and what we cannot share: [sources.md](sources.md).
