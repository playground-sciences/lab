*Draft.*

# Try it: your card, in pages

The full kit is a first draft, in [kit/](kit/). You can still get the same kind of numbers by hand, with any program that runs a model on your computer and reports its speed.

## 1. Find two numbers

After a reply, many model runners show:

- **time to first token**: seconds before the answer starts
- **tokens per second**: how fast the answer flows

Also note how many tokens were in your prompt.

## 2. Turn them into pages

We measured 636 tokens per 500-word page for our test model. Yours may differ a little. 636 is fine to start.

```
pages read per minute    = prompt tokens / seconds to first token x 60 / 636
pages written per minute = tokens per second x 60 / 636
```

A made-up example: a 3,000-token prompt, first token after 2 seconds, then 40 tokens a second.

```
read:    3,000 / 2 x 60 / 636 = 141.5 pages a minute
written: 40 x 60 / 636        = 3.8 pages a minute
```

## 3. The power number

With nothing running, read the card's power once a second for ten minutes and average it. On an NVIDIA card:

```
nvidia-smi --query-gpu=power.draw --format=csv,nounits -l 1
```

Then:

```
kWh per year = average watts x 8.766
```

Made-up example: 12 watts idle comes to 105.2 kWh a year.

## 4. Be fair to yourself

- Run each test three times. Report the middle one. Show the lowest and highest.
- Keep the prompt, the model file and the reply length the same every time.
- Warm the card up first. Our kit runs ten minutes of load before counting.
- Write down what you could not measure. We had no meter at the wall, and we say so.

## 5. No pass or fail

What wait feels fine is yours to decide. Write the number down, then see how it feels on a real job.
