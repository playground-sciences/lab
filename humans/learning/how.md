*Draft.*

# How the method works

## Four passes, in order

| Pass | You look at | You are done when you can |
|---|---|---|
| 1. Syntax | The pieces themselves | Read any file in your pile and name every piece |
| 2. Idiom | The language's "way": what gets reached for, what gets avoided | Predict how a new feature would be shaped before you see it |
| 3. Design pattern | Code structures that keep coming back | Explain a project's structures to someone else in the field's words |
| 4. Architecture | Why the whole project has the shape it has | Review a proposed change and catch one that breaks the shape |

## Four questions for every piece

What is it? How does it work? Where is it used? Why is it there?

The "why" has to be the real reason in your project, not the textbook's reason.

## One card per piece

Each example becomes a small card: the language, the level, the name of the piece, exactly where it lives (project, file, lines), the answers, and one plain-language reading of the lines.

A made-up card:

> **Piece:** a list that cannot be changed once it is made.
> **Where:** the rules file, lines 10 to 14.
> **Why:** it is the list of allowed actions, so nothing may edit it while the program runs.
> **Reads as:** "Here are the allowed actions. Hands off."

## Rules of a pass

- Start from a feature you asked for recently. The reason is freshest.
- One example per piece, preferably where the piece is the whole point.
- Point at exact lines. Quote only a few.
- Every example comes from your own projects.
- Keep a dated log of what each pass covered. Add to it, never rewrite it.

## Then, writing

Three ideas are parked, none picked:

- Rebuild a small function that already exists in your pile, then compare with the original. The original is the answer key.
- Find a test that already exists and write the function it describes.
- Take a function you can read and change its shape without changing what it does. The tests are the referee.
