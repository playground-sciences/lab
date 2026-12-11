*Draft.*

# Try it: one honest experiment

You need a text file, and a question about your own stuff. Here is a made-up one to borrow: "Does a chat model answer questions about my notes better if I paste the notes in first?"

## 1. Write the bar first

Make a file called `notebook.md`. Before you test anything, write:

```
## (today's date) entry 1: the plan
Question: does pasting my notes first help?
Test: 10 questions I know the answers to. Ask each one both ways.
Score: 1 point per right answer.
Bar: pasting wins by 3 points or more.
I am wrong if: the gap is under 3.
```

The numbers are examples. Pick your own, then do not move them.

## 2. Fingerprint the inputs

Save your questions in a file and get its checksum:

```
sha256sum questions.txt
```

On a Mac: `shasum -a 256 questions.txt`. Paste the code into the notebook. Edit the questions later and the code changes, so you will know.

## 3. Hide one thing

Write the answer key before you run, then close it. Better: ask a friend to shuffle the two sets of answers, so you grade without knowing which way made which.

## 4. Run, then add

Run the test. Add entry 2 with the scores. Leave entry 1 alone. Got something wrong in entry 2? That is entry 3.

## 5. Log each choice

One line per decision:

```
D-1 | dropped question 7, it was unclear | could have kept it | easy to undo
```

## 6. Did the check measure the thing?

"The model sounded confident" is a stand-in for "the answer is right." If your score counted the stand-in, write "stand-in" next to it, not "pass."

## 7. Get a second yes

Before you change how you work because of the result, show the notebook to one other person. They say yes, or they ask the question you missed.

## What you have now

A dated plan, a result you cannot quietly rewrite, and a record of your choices. If your idea lost, good. You have a loss with a date on it, and that is data too.
