import os
import csv
import re
import subprocess
from ete3 import Tree

folder = r"d:\Faks\Diplomski\2.godina\2.semestar\Diplomski rad\all_trees"
grfworkerscript = "grf_worker.py"

def getnumericsuffix(filename):
    match = re.search(r'_(\d+)\.txt', filename)
    if match:
        return int(match.group(1))
    return -1

def listtreefilesfiltered(folder, allowedkeywords=['avsb', 'bvsa', '1leafvslarger', 'largervs1leaf', 'mirrored']):
    files = [f for f in os.listdir(folder) if f.endswith('.txt')]
    filteredfiles = []
    for f in files:
        for kw in allowedkeywords:
            if kw.lower() in f.lower():
                filteredfiles.append(f)
                break
    filteredfiles.sort(key=getnumericsuffix)
    return filteredfiles

def rungrf(filepath, timeout=30):
    cmd = [os.sys.executable, grfworkerscript, filepath]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        if proc.returncode != 0:
            print(f"Error for {filepath}: {proc.stderr.strip()}")
            return "NA,NA,NA,NA"
        return proc.stdout.strip()
    except subprocess.TimeoutExpired:
        print(f"Timeout ({timeout}s) for {filepath}")
        return "TIMEOUT,TIMEOUT,TIMEOUT,TIMEOUT"
    except Exception as e:
        print(f"Exception running {filepath}: {e}")
        return "ERROR,ERROR,ERROR,ERROR"

def extract_treesizes(filepath):
    with open(filepath, 'r') as f:
        content = f.read()

    tree1_match = re.search(r'tree1\s*=\s*Tree\s*\(\s*["\']([^"\']+)["\']\s*\)', content, re.DOTALL)
    tree2_match = re.search(r'tree2\s*=\s*Tree\s*\(\s*["\']([^"\']+)["\']\s*\)', content, re.DOTALL)

    if tree1_match and tree2_match:
        try:
            tree1 = Tree(tree1_match.group(1))
            tree2 = Tree(tree2_match.group(1))
            return len(tree1.get_leaf_names()), len(tree2.get_leaf_names())
        except:
            return "PARSE_ERROR", "PARSE_ERROR"
    return "NA", "NA"

def batchruneachfile(folder):
    files = listtreefilesfiltered(folder)
    results = []
    header = ["Iteration", "File", "SizeTree1", "SizeTree2", "Cost", "ExecutionTime(s)", "CPUpercent", "MemoryMB"]

    for i, filename in enumerate(files, 1):
        filepath = os.path.join(folder, filename)
        print(f"GRF - {filename} iteration {i}...")

        size1, size2 = extract_treesizes(filepath)
        print(f"  Sizes: Tree1={size1}, Tree2={size2}")

        output = rungrf(filepath, timeout=60)
        parts = output.split(',')
        if len(parts) == 4:
            cost, etime, cpu, mem = parts
        else:
            cost = etime = cpu = mem = "NA"

        results.append((i, filename, size1, size2, cost, etime, cpu, mem))
        print(f"  Result: cost={cost}, time={etime}s, CPU={cpu}%, mem={mem}MB")
        print("-" * 60)

    with open('batchresults_filtered.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(results)

    print("Batch finished. Saved as batchresults_filtered.csv.")

if __name__ == "__main__":
    batchruneachfile(folder)
