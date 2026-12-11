# How dig works

*Draft.*

Tiny version first. You have a folder of notes and want every time you changed your mind. Here is the path.

## 1. Gather

List your piles: notes, chat exports, project logs. Give each pile one of three labels.

| Label | What it is | What the tools may do |
|---|---|---|
| Yours | You made it and it is about you. | Read it. |
| Sensitive | Yours, but it touches private matters. | Read it only on your own machine. Nothing leaves. |
| Someone else's | Another person's data sitting in your folder. | Count the files. Never open them. |

The first tool only counts files and sizes. It opens nothing. If a pile shrinks, it raises a flag: something may have been deleted.

## 2. Index

Plain code, no AI, turns the piles into a table. One row per thing said: who said it, when, and its address (file and line). On our pile a full rebuild took 22 seconds.

Trimming helps: keeping the person's own words and dropping tool chatter took 62 work sessions from 523 MB to 5.8 MB.

## 3. Lenses

A lens is a question, a scoring guide and a version number. "Find every change of plan" is a lens. Each run is dated and logged. New question? New lens. Same index.

## 4. The gate

A model reads rows and proposes quotes. Plain code then checks each quote against the row it claims to come from.

| Verdict | Meaning |
|---|---|
| exact | The words are in the source, character for character. Kept. |
| repaired | Only spacing or capitals differed. We keep the source's wording, not the model's. |
| re-addressed | Real quote, wrong row. If exactly one row holds it, we fix the address. If several do, we reject it. |
| rejected | No match. Dropped, and logged so the failure rate stays visible. |

The address always comes from the index, never from the model.

## 5. Proposals

The output is a list of suggestions, each with its evidence. Nothing writes itself into your profile. You keep, cut or edit each one.
