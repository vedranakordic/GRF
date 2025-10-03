from ete3 import Tree


# tree1 = "(A,B,(C,D));"
# tree2 = "(A,(B,(C,D)));"

#tree1 = "(A,(B,(C,D)));"
#tree2 = "((A,B),(C,D));"

# tree1 = "((A,B),(C,(D,E)));"
# tree2 = "(((A,B),C),(D,E));"

tree1 = "((A,B),(C,(D,(E,F))));"
tree2 = "(((A,B),C),((D,E),F));"

t1 = Tree(tree1, format=1)
t2 = Tree(tree2, format=1)

t1 = Tree("(((A,B),C),(D,(E,F)));")
t2 = Tree("((A,(B,C)),((D,E),F));")

if set(t1.get_leaf_names()) != set(t2.get_leaf_names()):
    raise ValueError("The trees do not have the same set of leaves!")


def pretty_split(split, leaves):
    other = set(leaves) - set(split)
    return f"{{{', '.join(sorted(split))}}} | {{{', '.join(sorted(other))}}}"


def getClades(t):
    leaves = set(t.get_leaf_names())
    clades, _ = DFS_ete3(t, {}, leaves)
    return list(clades.values())

def DFS_ete3(node, parentDict, leaves):
    if len(node.children) == 2:
        parentDict[node] = set()
        doneDictLeft, parentDictLeft = DFS_ete3(node.children[0], parentDict, leaves)
        doneDictRight, parentDictRight = DFS_ete3(node.children[1], parentDict, leaves)

        for key in parentDict.keys():
            parentDict[key] = parentDictLeft.get(key, set()).union(parentDictRight.get(key, set()))

        elem = parentDict.pop(node)
        doneDict = {**doneDictLeft, **doneDictRight}

        # Izbacimo trivijalne splitove: one koje su prazne ili jednake svim listovima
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


splits1 = getClades(t1)
splits2 = getClades(t2)

leaves = t1.get_leaf_names()
print("Splits in tree1:")
for s in splits1:
    print(pretty_split(s, leaves))

leaves = t2.get_leaf_names()
print("Splits in tree2:")
for s in splits2:
    print(pretty_split(s, leaves))

set_splits1 = set(map(frozenset, splits1))
set_splits2 = set(map(frozenset, splits2))

rf = len(set_splits1.symmetric_difference(set_splits2))
print("RF distance:", rf)


rf_result = t1.robinson_foulds(t2)
print(rf_result)