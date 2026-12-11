# patterns: the scores

*Draft.*

Same 149-example test every time. The match score runs from 0 to 1 and drops for misses and false alarms. "Prompted" means instructions only, no extra training. Parameters are the numbers inside a model.

| Who took the test | Long job posts | Short items | Made-up quotes | Quiet when it should be |
|---|---|---|---|---|
| Bar | 0.75 | 0.70 | 0 | 0.9 |
| 30-billion-parameter model, prompted **without** definitions | 0.021 | 0.000 | 5 of 116 | 0.444 |
| Same model, prompted **with** definitions | 0.291 | 0.640 | 18 of 343 | 0.868 |
| 35-billion-parameter model, prompted with definitions | 0.363 | 0.606 | 14 of 412 | 1.000 |
| 4-billion-parameter model we fine-tuned | 0.349 | 0.128 | 25 of 373 | 0.812 |

Nothing clears the bar. The best run clears one bar out of four. Best tool today: a 35-billion-parameter model, definitions, no training.

## The "15 times better" we struck

An earlier small trained model scored 0.32 on long posts, on an older test. A big prompted model scored 0.021: 15 times better.

Then we read the test. It told the big model to pick from pattern ids and never said what any id meant. The trained model had learned the meanings. The prompted one was guessing at labels it had never seen.

We struck it and reran with definitions. The same big model went from 0.021 to 0.291, 13.9 times higher.

## The small trained model lost

Next we fine-tuned a 4-billion-parameter model on 1,345 examples we labelled. Against the best fair baseline it roughly tied on long posts, 0.349 to 0.363, and fell apart on short items, 0.128 to 0.606.

It learned the shape of the input, not the content. On one slice of short items it answered "nothing here" 47 times out of 94. On one slice of long posts, 0 out of 48.

## Two more misses

- Cutting long posts into chunks: 0.3725 against 0.363, with more made-up quotes (14 to 15). Not the fix.
- We guessed the families sort into a layer of bigger categories. The test said no: p = 0.436 (a high chance of luck alone; under 0.05 would have counted).
