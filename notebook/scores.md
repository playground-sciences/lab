*Draft.*

# Notebook scores

Each entry is a catch, or the miss that made us adopt the habit. The numbers are real.

**The unfair comparison (bar first).** An early result said a small trained model beat a larger prompted one about 15 times over. Nobody had reviewed the test as a design. The prompted model had to pick labels by ID and was never told what the IDs meant. A fair re-run, plan written first, moved its score from 0.021 to 0.291. The claim was withdrawn.

**The bar that held (bar first).** Bars were 0.75 and 0.70. The trained model scored 0.349 and 0.128. The plan had already said what that would mean.

**The layer that wasn't (blinding).** We suspected our categories hid a deeper layer. Written beforehand: at least 60% of leftover items must land there in a blind vote. 31% did.

**Same inputs, proven (fingerprints).** Before the re-run, checksums of the test file and scoring code were compared with the older run's record. Both matched, so the planned change was the only change.

**The budget (logs).** One batch of work was declared at 500,000 tokens (word-pieces, the unit model usage is counted in). It spent 1,221,408, or 2.44 times that.

**The audit (a human approves).** Three automated reviewers read a written profile against 62 source sessions: is it grounded, is it flattering, is anything missing? They found a quote with a word dropped, used twice, and figures in quote marks that were nowhere in the source. The figures were cut and the quote fixed. A later round found the reading tool had been skipping 1,577 messages across 40 sessions. Its fixes went in only after a person said yes.

**The stand-ins (habit 7).** 407 passing tests once certified a button that worked in no browser. A page counter printed "2 pages" for weeks after its page-making tool was gone; it was reading an old file.

**The habit we switched off, on purpose.** One project removed the approval step and logged each decision with a flag: "this would have needed a yes." 15 decisions logged, 9 flagged. The plan wants about 30 before any conclusion.
