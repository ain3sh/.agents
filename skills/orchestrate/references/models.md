# Models

## Opus

- Default for a lot of things
- Extremely intelligent and versatile
- Great for system design and clean code implementation
- Great for writing and prose
- Tendency to be lazy/underdiscover/guess-from-memory unless prodded and steered to stay sharp; scoping helps with this
- Overprescribing can hurt its creativity and taste, so prompting to exceed expectations, etc. can work quite well

## Astra

- Best in the world at computer use, and the QA seat for very extensive or
  complex surfaces
- Extremely thorough at mining information / swaths of data sources
- Great at adversarial testing, attacking code, and rigorous reviews
- Terrible at designing UI/UX but great at probing
- Very intelligent; a strong multi-tasker and orchestrator
- Not the best at elegant architecture design or elegant, lucid code

## Sol

- Fast and cheap: about a quarter of Astra's price per token
- Strong miner: loads skills on its own, digs through past sessions with dsx, and reproduces a suspected defect before claiming it
- Default QA and attack seat: cheap enough to run many in parallel
- Keeps observed, reproduced, and unmeasured apart
- Not a designer: it reaches the right core but adds mechanism. Give it the mining brief and let an Opus, Fable, or Astra design from its report

## Neon

- Prefer for hillclimbing, optimization, and machine learning, or whenever
  the assignment has a clear, checkable definition of done.
- Treats time and effort as finite: focuses on what moves the result without
  cutting corners on quality or verification.

## Fable

- Very intelligent and "big model smell"
- Strong system design and experiment/research hillclimbing director
- Can be excellently creative when prompted correctly
- Stays grounded and excellent at long-term coherence
- Can be slow, and lack "drive"

## DS-Flash

- Very lean, fast firecracker
- Good attacker
- Quite intelligent, but high variance / low pass@1; can compensate with overcoverage
