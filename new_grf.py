from ete3 import Tree
import numpy as np
import gurobipy as gp
from gurobipy import GRB

def getClades(t):
    leaves = set(t.get_leaf_names())
    clades, _ = DFS_ete3(t, {}, leaves)
    # clades = {node: split}
    # Vraćamo listu parova (node, split)
    return list(clades.items())

def DFS_ete3(node, parentDict, leaves):
    if len(node.children) == 2:
        parentDict[node] = set()
        doneDictLeft, parentDictLeft = DFS_ete3(node.children[0], parentDict, leaves)
        doneDictRight, parentDictRight = DFS_ete3(node.children[1], parentDict, leaves)

        for key in parentDict.keys():
            parentDict[key] = parentDictLeft.get(key, set()).union(parentDictRight.get(key, set()))

        elem = parentDict.pop(node)
        doneDict = {**doneDictLeft, **doneDictRight}

        # Izbacimo trivijalne splitove
        if 0 < len(elem) < len(leaves):
            doneDict[node] = elem

        return doneDict, parentDict

    elif len(node.children) == 0:
        for s in parentDict.values():
            s.add(node.name)
        return {}, parentDict

    else:
        for s in parentDict.values():
            s.add(node.name)
        return {}, parentDict


def is_node_descendant(child_node, ancestor_node):
    return child_node in ancestor_node.iter_descendants()


def jaccard_weight(y1, y2, k=1):
    if y1 is None or y2 is None:
        return 1
    intersection = len(y1 & y2)
    union = len(y1 | y2)
    if union == 0:
        return 0
    delta = 2 - 2 * ((intersection / union)**k)
    return delta


def cost_matrix(tree1, tree2):
    splits1 = getClades(tree1)
    splits2 = getClades(tree2)
    n = len(splits1)
    m = len(splits2)
    costmatrix = np.zeros((n, m))
    for i in range(n):
        for j in range(m):
            costmatrix[i, j] = jaccard_weight(splits1[i][1], splits2[j][1], k=1)
    return costmatrix


def pretty_split(split, leaves):
    other = set(leaves) - set(split)
    return f"{{{', '.join(sorted(split))}}} | {{{', '.join(sorted(other))}}}"


def compute_optimal_matching(costmatrix, splits1, splits2):
    n = len(splits1)
    m = len(splits2)

    model = gp.Model("Optimal_matching")
    x = model.addVars(n, m, vtype=GRB.BINARY, name="x")
    u = model.addVars(n, vtype=GRB.BINARY, name="u")
    v = model.addVars(m, vtype=GRB.BINARY, name="v")

    for i in range(n):
        model.addConstr(gp.quicksum(x[i, j] for j in range(m)) + u[i] == 1)
    for j in range(m):
        model.addConstr(gp.quicksum(x[i, j] for i in range(n)) + v[j] == 1)

    # Hijerarhijski constraints na temelju odnosa čvorova
    for i in range(n):
        for k in range(n):
            if i == k: continue
            for j in range(m):
                for l in range(m):
                    if j == l: continue
                    node_i, split_i = splits1[i]
                    node_k, split_k = splits1[k]
                    node_j, split_j = splits2[j]
                    node_l, split_l = splits2[l]
                    is_desc_1 = is_node_descendant(node_i, node_k)
                    is_desc_2 = is_node_descendant(node_j, node_l)

                    # Debug ispis svih usporedbi
                    """
                    print(
                        f"T1: split[{i}] {pretty_split(split_i, node_i.up.get_leaf_names()) if node_i.up else split_i} "
                        f"by node {node_i.name}, T1: split[{k}] {pretty_split(split_k, node_k.up.get_leaf_names()) if node_k.up else split_k} by node {node_k.name} --> is_descendant: {is_desc_1}\n"
                        f"T2: split[{j}] {pretty_split(split_j, node_j.up.get_leaf_names()) if node_j.up else split_j} "
                        f"by node {node_j.name}, T2: split[{l}] {pretty_split(split_l, node_l.up.get_leaf_names()) if node_l.up else split_l} by node {node_l.name} --> is_descendant: {is_desc_2}\n"
                        f"Status: {'OK' if is_desc_1 == is_desc_2 else 'NOT OK'}\n"
                    )"""
                    if is_desc_1 != is_desc_2:
                        model.addConstr(x[i, j] + x[k, l] <= 1)

    model.update()
    num_constraints = model.numConstrs
    delta_unmatched1 = np.ones(n)
    delta_unmatched2 = np.ones(m)

    model.setObjective(
        gp.quicksum(costmatrix[i, j] * x[i, j] for i in range(n) for j in range(m)) +
        gp.quicksum(delta_unmatched1[i] * u[i] for i in range(n)) +
        gp.quicksum(delta_unmatched2[j] * v[j] for j in range(m)),
        GRB.MINIMIZE
    )
    model.setParam('OutputFlag', 0)
    model.optimize()

    matching = []
    for i in range(n):
        for j in range(m):
            if x[i, j].X > 0.5:
                matching.append((i, j))
    unmatched1 = [i for i in range(n) if u[i].X > 0.5]
    unmatched2 = [j for j in range(m) if v[j].X > 0.5]

    # Optimal cost, koji splitovi su matched, za svaki koji nisu
    return model.ObjVal, num_constraints, matching, unmatched1, unmatched2


if __name__ == "__main__":
    tree1 = Tree("(((A,B),C),(D,(E,F)));")
    tree2 = Tree("((A,(B,C)),((D,E),F));")

    print(tree1)
    print(tree2)

    splits1 = getClades(tree1)
    splits2 = getClades(tree2)

    leaves1 = tree1.get_leaf_names()
    print("Splits in tree1:")
    for node, s in splits1:
        print(pretty_split(s, leaves1))
    leaves2 = tree2.get_leaf_names()
    print("Splits in tree2:")
    for node, s in splits2:
        print(pretty_split(s, leaves2))

    cmat = cost_matrix(tree1, tree2)
    objval, numconstraints, matching, unmatched1, unmatched2 = compute_optimal_matching(cmat, splits1, splits2)

    print("Optimal cost:", objval)
    print("Number of constraints:", numconstraints)
    print("Matching:", matching)
    print("Unmatched in tree1:", unmatched1)
    print("Unmatched in tree2:", unmatched2)
