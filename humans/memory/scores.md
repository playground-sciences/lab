*Draft.*

# Scores: the approval ladder

We have no measurements of our own on this page yet. What we have is a ladder: a way to score any assistant that remembers things. Ask one question. When it learns something, who signs off?

| Level | What happens |
|---|---|
| 1 | **Writes itself.** Notes are saved automatically. Any review comes afterwards. |
| 2 | **Suggest, then save.** The software keeps "suggest" and "save" apart, but nothing makes a human stand between them. |
| 3 | **Reviewable.** Every change is kept as a readable before-and-after. A person could check it. By default nobody has to. |
| 4 | **A human holds the last step.** The learning runs offline and produces a file. A person has to put it into use. |
| 5 | **Enforced approval.** A suggested memory does nothing until a human saves it. |

Our target is level 5. We have not scored ourselves on this ladder.

## A sign-off is only as strong as where it lives

Weakest to strongest:

1. **A promise.** The model is told not to. Never enough alone.
2. **A check in the software that runs the model.** Strong, but it can fail together with the thing it guards.
3. **The surroundings.** File permissions and network limits. These hold even when the model misbehaves.

## Receipts

A second ladder: can each stored note show where it came from?

1. No receipt.
2. A pointer to the conversation.
3. A pointer to the exact lines.
4. The exact quote, plus a script that re-checks every quote against the source.

## What we left out, and why

- **Product names.** Our notes place several products on the ladder. We could not see the original sources, so they stay off this page.
- **A claim we used to make**: that no open-source project enforces level 5. A later check of ours found it too broad. It is off the page until it is re-checked.
