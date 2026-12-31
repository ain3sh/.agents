## Description

**What**

`tally list` now ends with a progress bar: the done count, the total and a ten-cell bar, so one glance says how far along the list is. `tally list --tag TAG` shows one tag's tasks with a bar that counts only those, and `tally bar` prints the bar alone for a prompt or a status line. The video below walks one session.

{video}

**Why**

A list longer than a screen hid how much was left, and there was no way to see one tag's progress or to put the bar in a prompt.

**How**

`render_list` keeps one tag's tasks when a tag is given, counts done and total once and appends one line. `tally bar` prints that line for the whole list. Nothing new is stored.

## Visual Evidence

The video above walks one session, recorded with `scripts/record-demo` at 100x30 with each command held for two seconds: three `tally add` calls across two tags, `tally done 2`, then `tally list` printing the three rows and the bar at 1/3.

## Architecture

Where does the bar get its numbers?

<img alt="tally list calls render_list, which counts done and total from the loaded tasks and appends the bar line; nothing new is stored." src="https://github.com/user-attachments/assets/5f0c1d2e-7a3b-4c9d-8e1f-2b6a9d4c7e10" width="100%">

## Related Issue

No ticket.

## Reviewer Guide

**Diff shape:** three functions in `tally`, two lines of `README.md`.
**Review depth:** Skim. Rendering only.
**Read order:**
1. `tally`: `bar` and `render_list`.
2. `tally`: `show` and the `bar` command.

## Risk & Impact

`tally list` prints one more line. A script that parses its output sees that line too. `tally list --tag` and `tally bar` are new and change nothing for existing callers.

## Verification

**Behavior verified @ `{base_short}`:** empty task file, three adds, `tally done 2`, `tally list`: three rows and `1/3 done [###-------]`. `tally list --tag trip` then prints the two trip rows and `1/2 done [#####-----]`, and `tally bar` prints `1/3 done [###-------]`.
**Regression coverage:** none. The repository has no tests yet.
**Not tested:** lists of more than 100 tasks.
**Standard validators:** `python3 -m py_compile tally` passes.

<!-- pr-desc-sessions: 6d1f0c5e-3b7a-4e2d-9c18-a4f2e7b90d31 -->
<!-- pr-desc-base: {base} -->
