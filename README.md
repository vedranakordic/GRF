# Generalized Robinson–Foulds (GRF) Metric

Implementation of the **GRF metric** for comparing phylogenetic trees using **Integer Linear Programming (ILP)** and **Gurobi**.

## Overview
- Computes GRF distance between two trees (Newick format)
- Uses Jaccard-based cost function
- Solves optimal matching via ILP

## Methodology

The implementation consists of the following steps:

1. **Parsing trees**
   - Trees are given in **Newick format**

2. **Extracting clades (splits)**
   - Depth-first search (DFS) is used to extract all non-trivial clades

3. **Cost matrix construction**
   - Pairwise dissimilarity is computed using the **Jaccard-based function**:
     delta(Y1, Y2) = 2 - 2 * (|Y1 ∩ Y2| / |Y1 ∪ Y2|)

4. **ILP formulation**
   - Binary variables:
     - \(x_{i,j}\): matching splits
     - \(u_i, v_j\): unmatched splits
   - Objective:
     - minimize total matching cost + penalties for unmatched splits
   - Constraints:
     - each split is either matched or unmatched
     - hierarchical consistency (arboreal matching)

5. **Optimization**
   - Solved using **Gurobi**

---

## Experiments

The implementation was tested on:

- Small manually constructed trees (for validation)
- Randomly generated trees (sizes 25 and 50)
- Special cases:
  - tree vs single-node tree
  - mirrored trees
  - symmetry checks (A vs B and B vs A)

Measured metrics:

- GRF distance
- Execution time
- Memory usage
- Number of constraints in the ILP model

---

## Results

- The implementation produces **consistent and symmetric results**
- GRF can detect differences between tree structures
- Runtime increases with tree size due to the complexity of ILP
- Memory usage remains stable for moderate input sizes

---

## Usage

1. Prepare two trees in Newick format  
2. Run the main script:

```bash
python new_grf.py
```

3. The output will include:
   - GRF distance
   - optimal matching
---

## Requirements

- Python 3.x
- numpy
- ete3
- gurobipy (Gurobi Optimizer)

---

## Reference

- Böcker, S., Canzar, S., Klau, G. W.  
  *The Generalized Robinson–Foulds Metric*, Bioinformatics, 2013

- Borozan, L.  
  *Combinatorial Optimization Algorithms for (Pseudo)Alignment in Bioinformatics*, PhD thesis, University of Zagreb, 2021

- Borozan, L., Matijević, D., Canzar, S.  
  *Properties of the Generalized Robinson-Foulds Metric*, MIPRO 2019, Opatija, Croatia, 2019

---

## 👩‍💻 Author

Vedrana Kordić  
Master's thesis – Mathematics (Mathematics and Computer Science module)  
Faculty of Applied Mathematics and Informatics, Osijek

---
