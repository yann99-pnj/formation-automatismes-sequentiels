from grafcet import Grafcet

print("1. Un parallélisme : l'étape 5 attend les deux branches")
g = Grafcet([1], [([1], "m", [2, 3]), ([2], "a", [4]), ([4, 3], "b", [5]), ([5], "not m", [1])])
for e in (dict(m=1, a=0, b=0), dict(m=1, a=0, b=1), dict(m=1, a=1, b=0), dict(m=1, a=0, b=1), dict(m=0, a=0, b=0)):
    g.evoluer(e); print("  ", e, "→", sorted(g.x))

print("2. Deux transitions franchies en même temps (règle 4)")
g = Grafcet([1, 11], [([1], "a", [2]), ([11], "a and X1", [12])]); g.evoluer(dict(a=1)); print("   →", sorted(g.x))

print("3. Une étape activée et désactivée à la fois reste active (règle 5)")
g = Grafcet([1, 2], [([1], "f_a", [2]), ([2], "f_a", [3])]); g.evoluer(dict(f_a=1)); print("   →", sorted(g.x), " 1 a réactivé 2 pendant que 2 activait 3")

print("4. Deux branches en OU dont les conditions se recouvrent : les deux partent !")
g = Grafcet([1], [([1], "a", [2]), ([1], "b", [3])]); g.evoluer(dict(a=1, b=1)); print("   →", sorted(g.x), " à corriger : b and not a")

print("5. Un cycle sans étape stable")
try: g = Grafcet([1], [([1], "a", [2]), ([2], "a", [1])], nom="mauvais"); g.evoluer(dict(a=1))
except RuntimeError as err: print("  ", err)
