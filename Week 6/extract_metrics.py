
import re
import csv
from pathlib import Path

# ============================================================
# Configuration
# ============================================================

RESULTS_DIR = Path("results")
OUTPUT_FILE = Path("results/metrics_summary.csv")


# ============================================================
# Read gem5 statistics
# ============================================================

def read_stat(stats, name):
    """Read a numeric statistic from gem5 stats.txt."""

    pattern = (
        rf"^{re.escape(name)}\s+"
        rf"([-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)"
    )

    match = re.search(pattern, stats, re.MULTILINE)

    return float(match.group(1)) if match else None


# ============================================================
# Extract cache statistics
# ============================================================

def read_cache_stats(stats, cache_name):
    """Extract cache accesses, hits, misses and miss rate."""

    # L1 caches are located under system.cpu
    if cache_name in ("icache", "dcache"):
        prefix = f"system.cpu.{cache_name}."
    else:
        # L2 cache is located directly under system
        prefix = f"system.{cache_name}."

    accesses = read_stat(
        stats,
        prefix + "overallAccesses::total"
    )

    misses = read_stat(
        stats,
        prefix + "overallMisses::total"
    )

    if accesses is None or misses is None:
        return {
            "accesses": None,
            "misses": None,
            "hits": None,
            "miss_rate_percent": None
        }

    hits = accesses - misses

    miss_rate = (
        misses / accesses * 100
        if accesses > 0 else 0
    )

    return {
        "accesses": int(accesses),
        "misses": int(misses),
        "hits": int(hits),
        "miss_rate_percent": round(miss_rate, 4)
    }


# ============================================================
# Extract metrics from one simulation
# ============================================================

def extract_metrics(stats_path):

    stats = stats_path.read_text(errors="ignore")

    # CPU statistics
    sim_ticks = read_stat(stats, "simTicks")
    sim_insts = read_stat(stats, "simInsts")
    cycles = read_stat(stats, "system.cpu.numCycles")
    ipc = read_stat(stats, "system.cpu.ipc")
    cpi = read_stat(stats, "system.cpu.cpi")

    # Basic metrics
    metrics = {
        "configuration": stats_path.parent.name,

        "sim_ticks": sim_ticks,

        "sim_time_ms": (
            sim_ticks / 1e9
            if sim_ticks is not None else None
        ),

        "sim_instructions": sim_insts,
        "cpu_cycles": cycles,
        "ipc": ipc,
        "cpi": cpi,
    }

    # Cache statistics
    for cache in ("icache", "dcache", "l2cache"):

        cache_stats = read_cache_stats(stats, cache)

        for metric, value in cache_stats.items():
            metrics[f"{cache}_{metric}"] = value

    return metrics


# ============================================================
# Main function
# ============================================================

def main():

    stats_files = sorted(
        RESULTS_DIR.glob("*/stats.txt")
    )

    if not stats_files:
        print("No stats.txt files found in results/")
        return

    # Extract all simulation results
    results = [
        extract_metrics(path)
        for path in stats_files
    ]

    # Export CSV
    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    fieldnames = list(results[0].keys())

    with OUTPUT_FILE.open("w", newline="") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(results)

    # Print results
    print(f"\nFound {len(results)} simulation results.\n")

    for item in results:

        print("=" * 65)

        print(
            f"Configuration: {item['configuration']}"
        )

        print(
            f"Simulated time : {item['sim_time_ms']} ms"
        )

        print(
            f"Instructions   : {item['sim_instructions']}"
        )

        print(
            f"CPU cycles     : {item['cpu_cycles']}"
        )

        print(
            f"IPC            : {item['ipc']}"
        )

        print(
            f"CPI            : {item['cpi']}"
        )

        # Display cache metrics
        for cache in ("icache", "dcache", "l2cache"):

            accesses = item[f"{cache}_accesses"]

            if accesses is not None:

                print(
                    f"{cache}: "
                    f"accesses={accesses}, "
                    f"hits={item[f'{cache}_hits']}, "
                    f"misses={item[f'{cache}_misses']}, "
                    f"miss rate="
                    f"{item[f'{cache}_miss_rate_percent']}%"
                )

    print("\nCSV exported to:", OUTPUT_FILE)


# ============================================================
# Entry point
# ============================================================

if __name__ == "__main__":
    main()

