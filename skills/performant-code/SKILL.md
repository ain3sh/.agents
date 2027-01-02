---
name: performant-code
description: "Load before speeding up a hot path, reducing memory, investigating scaling or deciding which performance change to keep. Skip correctness-only fixes."
---

# Performant code

Optimize the operation the user cares about, not the easiest part to time.

## Before optimizing

1. **Reproduce the whole flow.** Pin the input, state and success condition.
   Extend the owning harness until one command runs the real entry point,
   captures raw observations and checks the result every time.
2. **Attribute the cost.** Instrument phases and trace a slow run end to end.
   Account for waits, children, overlap and unexplained gaps. Rank costs on
   that run's critical path; never sum phase percentiles. For memory, separate
   allocation rate, peak live bytes and what survives repeated operations.
3. **Check volume.** Compare time and space Θ. At actual input sizes, multiply
   the savings per call by call frequency; for peak memory count only
   overlapping lifetimes. Pursue a better growth rate where the volume or a
   credible worst case makes it pay. Keep cold bug fixes simple.
4. **Calculate the hardware ceiling.** Divide unavoidable bytes by sustained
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
typical and heavy inputs; separate first use from steady state. Use untraced
runs to decide and separate traces to explain. Check where deferred work lands.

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

## Check the boundary

For Factory CLI use **cli-resource-analysis**; for Desktop use **desktop-perf**.
Keep their acceptance verdicts intact. Report the tail comparison separately
if the harness judges a different metric.

- **Startup:** Measure when the first key works and verify tool readiness. A painted shell can still be blocked.
- **Exit:** Follow quit through cleanup, terminal handback and process exit. A returned handler can leave a child running.
- **Update:** Apply the update, compare first and second usable launches with state preserved, then isolate one-off reconciliation. Don't pool these with ordinary launches.
- **Worker first inference:** Pin the session and configuration. Separate fresh and reused workers. Count requests still in flight at turn start, even if issued earlier.
