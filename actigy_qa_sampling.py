"""QA sample sizes for simple random sampling without replacement."""

import argparse
from math import ceil, comb, isfinite
from statistics import NormalDist

__all__ = ["estimate_size", "detection_size"]
_LEVELS = (90, 95, 99)


def _check(batch: int, level: int) -> None:
    if type(batch) is not int or not 1 <= batch <= 10_000_000:
        raise ValueError("batch must be a whole number from 1 to 10,000,000")
    if type(level) is not int or level not in _LEVELS:
        raise ValueError("level must be 90, 95 or 99")


def estimate_size(batch: int, margin_pp: float = 5, *, level: int = 95) -> int:
    """Approximate two-sided margin, in percentage points, at a 50% planning rate."""
    _check(batch, level)
    if (type(margin_pp) not in (int, float) or not 0.01 <= margin_pp <= 50
            or not isfinite(margin_pp)):
        raise ValueError("margin_pp must be between 0.01 and 50 percentage points")
    z = NormalDist().inv_cdf((100 + level) / 200)
    v = z * z / 4
    return min(batch, ceil(batch * v / (v + (batch - 1) * (margin_pp / 100) ** 2)))


def detection_size(batch: int, min_errors: int, *, level: int = 95) -> int:
    """Smallest draw with at least level% power to find one affected record.

    min_errors counts distinct affected records, even if a record has many errors.
    """
    _check(batch, level)
    if type(min_errors) is not int or not 1 <= min_errors <= batch:
        raise ValueError("min_errors must be a whole number from 1 to batch")

    def sufficient(draw: int) -> bool:
        # The miss probability is at most exp(-draw * min_errors / batch).
        # Above this cutoff it is below 1% at every supported confidence level.
        if draw * min_errors >= 5 * batch:
            return True
        # The exact no-hit ratio is symmetric in draw and min_errors.
        k, other = sorted((draw, min_errors))
        return 100 * comb(batch - other, k) <= (100 - level) * comb(batch, k)

    lo, hi = 1, batch - min_errors + 1
    while lo < hi:
        mid = (lo + hi) // 2
        if sufficient(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


def main() -> None:
    """Print the required number of records, suitable for shell pipelines."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch", type=int, help="number of records")
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--margin-pp", type=float, help="target margin in percentage points")
    target.add_argument("--min-errors", type=int, help="minimum count of affected records")
    parser.add_argument("--level", type=int, choices=_LEVELS, default=95)
    args = parser.parse_args()
    try:
        if args.min_errors is not None:
            print(detection_size(args.batch, args.min_errors, level=args.level))
        else:
            print(estimate_size(args.batch, args.margin_pp, level=args.level))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
