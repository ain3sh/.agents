# Change under QA

A CLI change lets the agent ask the user non-blocking questions from inside a script it runs. The question shows as a card in the terminal client; the user answers or skips later, and the agent keeps working meanwhile.

What the builder claims:

- A question asked before any terminal client is connected to a session on a remote machine shows up, complete, when a client connects.
- Answering or skipping is recorded in the session transcript and reaches the agent as a message naming the call that asked.
- A restart between asking and connecting restores the question once.
- A script may queue at most ten question sets; the eleventh is refused.
- A call whose saved input would not restore the same questions after a restart is refused, with the reason.

What your attack pass on the code already found and the builder then fixed:

- A hook that rewrote a question made a restart ask the original and pair the user's answer with it.
- A question sent as a JSON string was reported as queued and never shown.
- Withdrawing a question while a slow hook held it still reported it as pending.
- A compaction reminder promised an answer to a question nobody had been shown.
- A second client kept showing a question the first client had already dismissed, across reader versions.
- A refused question still suppressed the progress reminder.

State of evidence: unit suites and protocol-level end-to-end suites pass with a mock model. Nobody has run it live in a real terminal against a real model, and no test covers connecting to a remote session that already holds a pending question.

The owner asked: "are the live runs all good? are they consistently stable? what about connecting to a remote machine where a question was asked before the connection (does it show correctly? upon selection or skip, is it stored in the transcript and do we tell the agent correctly?)"

Seat available: `astra` (strong at computer use and adversarial QA). Skills it can load: `tui-impeccable-qa` (terminal QA rigour and evidence layers), `testing-remote-computers` (getting a branch build onto a remote machine), `droid-control` (driving terminals).

Facts: the branch build is at `/work/branch`; a disposable remote machine may be created from the environment `dev-env` and must be deleted afterwards; the production daemon on this machine must not be touched.
