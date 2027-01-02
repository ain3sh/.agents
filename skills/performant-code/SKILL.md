---
name: performant-code
description: "Load before instrumenting a flow, building a benchmark, diagnosing latency, optimizing code or weighing speed and memory tradeoffs. Skip correctness-only fixes."
---

# Performant code

Optimize the operation the user cares about, not the easiest part to time.

## Build a measurement before optimizing

1. **Define success from outside.** Start at the action the user takes and
   stop when they can use the correct result. Acknowledging a request isn't
   completing it. Track deferred work through the next action and teardown
   so moving a wait past the stop marker can't pass for removing it.
2. **Make one command reproduce it.** Drive the real entry point with pinned
   inputs, initial state and concurrency. Reset state between independent
   trials. To isolate one-off reconciliation, preserve state from the first
   run into the next. Keep cold, first-use and steady-state samples separate.
3. **Capture one raw observation per attempt.** Time both boundaries on one
   monotonic clock. Record the run ID, revision, workload, elapsed time and
   outcome outside the timed path. Validate the result. Keep failures and
   timeouts visible, never as fast completions.
4. **Explain the tail in separate traced runs.** Mark phase start and end,
   carrying the run ID across queues and workers. Include work already in
   flight at the start. Follow dependencies backward from completion; count
   overlap once and investigate gaps. Rank costs on that run's critical path,
   never by adding phase percentiles. For memory, separate allocation rate,
   peak live bytes and what survives repeated operations.

## Choose the target

1. **Check volume.** Compare time and space Θ. At actual input sizes, multiply
   the savings per call by call frequency; for peak memory count only
   overlapping lifetimes. Pursue a better growth rate where the volume or a
   credible worst case makes it pay. Keep cold bug fixes simple.
2. **Calculate the hardware ceiling.** Divide unavoidable bytes by sustained
   bandwidth measured with a raw transfer at the same size and cache state,
   not a library operation or a guessed rate. For compute, use cycles ÷ usable
   cycles/s (one core for serial work). For memory, count bytes that must be
   live together.

## Optimize and prove it

Cut repeated work or change the algorithm before tuning instructions. Never
mask slow work with caches, caps, limits or timeouts. Make the uncached full
path fast first. Preserve required safeguards; measure existing hits and
misses separately.

**Don't stop at the first gain.** Reprofile the whole flow, then benchmark a
materially different implementation. Look for work you can remove entirely.
Keep only reproducible wins on the requested metric. If the microbenchmark
wins but the flow doesn't, find the next bottleneck or undo the experiment.

Match host, build, state and workload. Alternate order (A/B/B/A). Cover
typical and heavy inputs. Decide on untraced runs so instrumentation
overhead can't become the result.

## Before claiming a win

Report all three. If evidence is missing, collect it or withhold the verdict.

- **Baseline vs first gain vs challenger:** compare the requested metric for
  each. For latency use measured **p95**, p90 only if p95 is unavailable,
  never p50. Collect raw samples if the harness prints medians. For memory
  report peak or retained bytes as appropriate. Include sample counts, spread,
  failures and correctness. Honor stricter targets and hard limits separately.
- **Physical bound and gap:** show the arithmetic in the answer. For example,
  80 MB ÷ 20 GB/s ≈ 4 ms; 12 ms measured is 3× that estimated floor.
- **Reproduction:** command, inputs, revisions, phase attribution and which
  measured tradeoffs led you to keep or discard each approach.

Keep existing acceptance gates intact. If they judge a different metric,
report the tail comparison separately.
