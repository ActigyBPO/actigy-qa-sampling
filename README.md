# QA sampling for Python

**How many tickets should you review from a batch of 1,000?** If the goal is to estimate the error rate within ±5 percentage points at 95% confidence, the planning estimate is **278**. If at least 10 tickets contain an error and the goal is a 95% chance of finding one, the smallest sample is **258**.

Actigy BPO built this library for operations teams that draw a simple random sample without replacement. It works offline with aggregate counts. No ticket data, network access or runtime dependencies are required.

## Try it

Use Python 3.10 or later. To install the source checkout, run `python -m pip install .` in the repository root. To work without installation, run the module directly from that folder.

```python
from actigy_qa_sampling import detection_size, estimate_size

assert estimate_size(1000, margin_pp=5, level=95) == 278
assert detection_size(1000, min_errors=10, level=95) == 258
```

The command line prints a single integer so a scheduled QA report can use it directly.

```sh
python -m actigy_qa_sampling 1000 --margin-pp 5 --level 95
python -m actigy_qa_sampling 1000 --min-errors 10 --level 95
```

After installation, `actigy-qa` provides the same commands.

## Choose a sampling goal

| Batch | Estimate a rate within ±5 pp | Find an error if at least 1% of records are affected |
| ---: | ---: | ---: |
| 100 | 80 | 95 |
| 500 | 218 | 225 |
| 1,000 | 278 | 258 |
| 10,000 | 370 | 294 |

All examples use 95% confidence or detection probability. These are calculated scenarios. They describe no client data or industry benchmarks.

**Estimate a rate.** `estimate_size(batch, margin_pp=5, *, level=95)` uses a two-sided normal approximation with a finite population correction. Given batch size N, fraction e = margin_pp / 100 and v = z² × 0.25, it rounds N × v / (v + (N − 1) × e²) up. The 50% planning rate maximizes variance. Confidence coverage can differ from the target for small batches or rare defects.

**Find an error.** `detection_size(batch, min_errors, *, level=95)` returns the smallest n for which the probability of missing all affected records is at most 1 − level / 100. With D affected records the exact miss probability is C(N − D, n) / C(N, n). At N = 1,000 and D = 10, 257 draws give a 94.952% detection chance and 258 give 95.020%.

The batch limit is 10,000,000 records. Levels are 90, 95 or 99. Use a margin of 0.01 to 50 percentage points. Supply a whole number of affected records between 1 and the batch size. A single record with three defects counts once. Invalid inputs raise `ValueError`.

## Apply the result

1. Freeze a batch, for example all closed support tickets from last week. Define a failure before sampling. The [Actigy BPO customer support QA scorecard](https://actigy.com/resources/customer-support-qa-scorecard-template/) gives example review criteria.
2. Draw the calculated number of distinct records uniformly at random in the source system. Keep separate risk-based escalations out of the random sample.
3. Record the sample size, error count and reasons. A sample with zero errors cannot establish that the whole batch is clean.

For handoffs between reviewers and agents, see how [Actigy BPO runs customer support quality checks](https://actigy.com/services/customer-support-outsourcing/). This calculator does not prescribe lot acceptance or implement AQL tables.

## Verify the calculations

Run `python -m unittest -v`. The tests independently check the hypergeometric probability on either side of the sample threshold and exercise the CLI.

- [Penn State STAT 506, sample sizes for proportions](https://online.stat.psu.edu/stat506/Lesson02)
- [R documentation, hypergeometric distribution](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/Hypergeometric.html)
