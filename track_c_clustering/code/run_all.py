"""Make every output of track C: python -m track_c_clustering.code.run_all, from the repository root."""
from time import perf_counter

from flourish.run_info import write_run_info
from track_c_clustering.code import (RESULTS, cluster_grid, cluster_profiles, error_profiles, representation,
                                     shared_errors, strategy_stability)


def main():
    RESULTS.mkdir(parents=True, exist_ok=True)
    for step in (representation, cluster_grid, strategy_stability, cluster_profiles,
                 shared_errors, error_profiles):
        start = perf_counter()
        step.main()
        print(f"{step.__name__}: {perf_counter() - start:.1f}s", flush=True)
    write_run_info(RESULTS, seed=representation.SEED)


if __name__ == "__main__":
    main()
