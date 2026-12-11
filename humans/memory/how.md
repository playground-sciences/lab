*Draft.*

# The six building blocks

One sentence to keep: a model has no memory. Everything called memory moves information between context, store and weights, through a loop, past a sign-off, under an audit.

The comparisons below are ours. They are pictures, not science.

**1. Context: the desk.** Everything the model can see for this one request. Only what is on the desk gets used, and the desk is cleared afterwards. Piling more on does not help: an overstuffed desk means things get missed. Well chosen beats more.

**2. Store: the filing cabinet.** Anything written down outside the model and fetched later. It lasts, it is cheap, and you can read and fix it. Its weak spot is fetching: the right note has to reach the desk at the right moment.

**3. Weights: habits.** What training baked into the model. Like riding a bike, it is always there and quick to use. It is also very hard to inspect, and risky to change.

**4. Loop: the daily round.** Take in, fetch, think, act, write down. Every assistant runs some version of this. The last step, writing down, is where the risk sits.

**5. Sign-off: the signature.** Whatever decides which writes are allowed. Think of a form that is not filed until someone signs it.

**6. Audit: the second reader.** A way to check the other five from outside. A model's own account of what it did is not proof, so someone checks the record. Like a teacher who marks your working and not only your answer.

## Where should a thing live?

| | Context | Store | Weights |
|---|---|---|---|
| Lasts | This request only | Until deleted | Until retrained |
| Cost to write | Free | Cheap | Expensive |
| Cost to read | Paid on every request | Low | None |
| Can you check it? | Yes | Yes | Barely |

The rule of thumb: **train the how, store the what.** Style and procedure can become habit. Facts you may need to source, correct or delete belong in the cabinet. Whatever is being worked on right now belongs on the desk.
