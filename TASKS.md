# Task 0: the on-air shout-out

This is the task for your first interview, about 20 minutes. You'll do it during the call while
sharing your screen, so please read it beforehand but **don't start it before the call**.

- Talk us through what you're doing as you go. We care about how you work, not only about finishing.
- Use your normal editor and any documentation you like.
- AI assistants are allowed. If you use them, we'll expect more: a finished, tested result, and that
  you can explain every line of it.
- Later interviews have different tasks, which you'll get during those calls.

---

**Before the call:** get the app running on your own computer as the [README](README.md) explains
(Codespaces only as a fallback). When the call starts, have a terminal open with
`python -m sweepstakes contests` working, and be ready to share your screen.

During the call, build this:

When a contest has been judged, the DJ wants a short shout-out to read on air about the best
entries. Add a command, `python -m sweepstakes shoutout <contest_id>`, that:

1. Takes the **3 highest-scoring** entries of the contest. Entries that haven't been judged yet don't
   count. If two entries have the same score, the one that was **entered earlier** comes first.
2. Asks the language model to write a **short shout-out (2 or 3 sentences)** about those entries,
   using each listener's **first name** and their answer.
3. **Listeners' contact details are private.** Their email address, phone number and last name
   must never be sent to the language model.
4. Prints the model's shout-out, then a final line `Featuring: ` followed by the first names in
   score order, separated by commas, for example `Featuring: Ana, Ben, Cleo`.
5. If the contest has no judged entries, prints `No judged entries yet.` and **doesn't call the
   language model**.
6. If the contest doesn't exist, such as contest 999, prints `Contest 999 not found.` to standard
   error and exits with **exit code 1**.

When you're done, show it working:

- Run it for the "Jazz Fest VIP Weekend" contest (#3), which has been judged.
- Run it for the "Holiday Shopping Spree" contest (#4), which has no entries yet.
- Run it for contest 999 and show the exit code (`echo $?`).
- Run `pytest` to show the existing tests still pass. A test for your command is a bonus: the
  fake model records every request it gets in `llm.calls`.
