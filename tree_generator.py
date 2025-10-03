from ete3 import Tree
from generator import random_newick
import random


def mirror_tree(tree):
    def mirror(node):
        if not node.is_leaf():
            for child in node.children:
                mirror(child)
            node.children = node.children[::-1]

    new_tree = Tree(tree.write(format=9))
    mirror(new_tree)
    return new_tree


def generate_mirrored_trees_random(leaves=10):
    size = leaves
    t1 = random_newick(size)
    t2 = mirror_tree(t1.copy())  
    return t1, t2


def generate_1leaf_vs_larger_random(leaves=10):
    size = leaves
    t1 = Tree("(L1);")
    t2 = random_newick(size)
    return t1, t2


def generate_A_vs_B_random(leaves=10):
    size = leaves
    t1 = random_newick(size)
    leaves = t1.get_leaf_names()
    random.shuffle(leaves)
    newick_B = build_binary_newick_from_leaves(leaves) + ";"
    t2 = Tree(newick_B)
    return t1, t2


def generate_random_trees(leaves=10):
    t1 = random_newick(leaves)
    t2 = random_newick(leaves)
    return t1, t2


def build_binary_newick_from_leaves(leaves):
    if len(leaves) == 0:
        return ";"
    elif len(leaves) == 1:
        return leaves[0]
    else:
        mid = len(leaves) // 2
        left = build_binary_newick_from_leaves(leaves[:mid])
        right = build_binary_newick_from_leaves(leaves[mid:])
        return f"({left},{right})"

