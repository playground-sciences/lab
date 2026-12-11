*Draft.*

# Lens scores

Looking through several lenses is a useful habit. Training a small model per lens has not won a test: one loss, and one run called off.

## Test 1: small trained model against larger prompted ones

The job: pick the right patterns from a list of 91. Scores run 0 to 1, over 149 rows. Bars were written first. "Prompted" means the model got instructions only, no extra training. Parameters are the numbers inside a model; more means bigger.

| Model | Long texts | Short texts |
|---|---|---|
| Small (4 billion parameters), trained for the job | 0.349 | 0.128 |
| Larger (35 billion), only prompted | 0.363 | 0.606 |
| Larger (30 billion), only prompted | 0.291 | 0.640 |
| Bar | 0.75 | 0.70 |

The trained model did not beat the best prompted model on either set. It edged the 30-billion model on long texts (0.349 to 0.291) and lost badly on short ones. Nobody passed. Training did buy tidy output: all 149 answers had the right format.

Limits: one job, one small size. A larger trained model is untried.

## Test 2: does a tiny "navigator" need training at all?

Before training a tiny tool-picking model, we tried three stock models as shipped, on ten cases.

| Stock model | Right first tool |
|---|---|
| About 35 billion parameters (same model as in Test 1) | 10 of 10 |
| About 80 billion | 7 of 10 |
| 3.8 billion | 0 of 10 |

The tiny one never made a usable tool call. A stock model scored 10, so the training run was called off.

Limits: ten cases is a small test. Part of the zero comes from how the tiny model was served.

## Two ideas we set down

- **A panel of small models.** Small trained models answering as a panel. We let that go.
- **Every box as one model.** A six-stage trail with a stop condition per stage. Stage one's: the trained model fails to beat a prompted larger model. We did not run exactly that; Test 1 is the closest, and it went against the trained model. Nothing past stage one was built.

## What we can say

No measurement here shows a set of small trained lenses beating one well-prompted larger model.
