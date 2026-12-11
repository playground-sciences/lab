*Draft.*

# Memory: how a model remembers

Here is a surprise: a language model has no memory.

A tiny example (made up). You tell a chat assistant your dog is called Biscuit. Next week it asks how Biscuit is doing. The model did not remember. Software around the model saved a note, "dog: Biscuit", and pasted it into the conversation before your message arrived. The model read it fresh, like a sticky note on the fridge.

## Why it works that way

Once training ends, a model is frozen. Nothing you say changes it. On each request it knows exactly two things: what was baked in during training, and what is on the page in front of it right now. Everything called "memory" is engineering built around the model.

## Six building blocks

That engineering has six parts.

| Block | In plain words |
|---|---|
| Context | What is on the page right now |
| Store | Notes written down to fetch later |
| Weights | What training baked in |
| Loop | The routine that moves things between those three |
| Sign-off | Who decides what may be written |
| Audit | How you check all of it from outside |

[how.md](how.md) gives each one an everyday comparison.

## The one rule this lab aims for

**A person approves before anything is written into long-term memory.**

The assistant may suggest a note. The note does nothing until a human saves it.

Why so strict? You can watch an action happen and stop it. A memory write is quiet. It changes what the assistant does later, when nobody is looking, and one bad note feeds the thinking that writes the next one.

## Where it stands

This room is an explainer. We have no measurements of our own here yet.

## Read next

- [how.md](how.md): the six blocks, one comparison each.
- [scores.md](scores.md): a five-step ladder for scoring any assistant that remembers.
- [try-it.md](try-it.md): sort your own notes with pen and paper.
