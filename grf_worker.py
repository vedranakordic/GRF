import sys
import time
import psutil
import re
import os
from ete3 import Tree
import new_grf

def extractnewickfrompyfile(filename):
    with open(filename, 'r') as f:
        content = f.read()

    tree1_match = re.search(r'tree1\s*=\s*Tree\s*\(\s*["\']([^"\']+)["\']\s*\)', content, re.DOTALL)
    tree2_match = re.search(r'tree2\s*=\s*Tree\s*\(\s*["\']([^"\']+)["\']\s*\)', content, re.DOTALL)

    if not tree1_match or not tree2_match:
        print(f"ERROR: Invalid file format {filename}", file=sys.stderr)
        sys.exit(1)

    return tree1_match.group(1), tree2_match.group(1)

def main():
    if len(sys.argv) != 2:
        print("Usage: grf_worker.py treefile", file=sys.stderr)
        sys.exit(1)

    treefile = sys.argv[1]
    newick1, newick2 = extractnewickfrompyfile(treefile)

    try:
        tree1 = Tree(newick1)
        tree2 = Tree(newick2)
    except Exception as e:
        print(f"TREE PARSE ERROR: {e}", file=sys.stderr)
        sys.exit(1)

    process = psutil.Process(os.getpid())
    psutil.cpu_percent(interval=None)

    membefore = process.memory_info().rss
    tstart = time.perf_counter()

    try:
        splits1 = new_grf.getClades(tree1)
        splits2 = new_grf.getClades(tree2)
        costmat = new_grf.cost_matrix(tree1, tree2)
        cost, _, _, _, _ = new_grf.compute_optimal_matching(costmat, splits1, splits2)
    except Exception as e:
        print(f"COMPUTE ERROR: {e}", file=sys.stderr)
        sys.exit(1)

    tend = time.perf_counter()
    memafter = process.memory_info().rss

    elapsed = tend - tstart
    memused = max(0, memafter - membefore) / 1024 / 1024
    cpu = psutil.cpu_percent(interval=0.1)

    print(f"{cost},{elapsed:.6f},{cpu},{memused:.6f}")

if __name__ == "__main__":
    main()
