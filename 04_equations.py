"""Du Grafcet aux équations : pour chaque étape, X = CAX + CDX' . X. On vérifie sur des milliers d'entrées au hasard."""
import random
from grafcet import Grafcet

tr = [([0], "dcy", [1, 2]), ([1], "a", [3]), ([2], "b", [4]), ([3, 4], "True", [5]), ([5], "c", [0])]
def equations(tr):
    lignes = []
    for s in sorted({s for a, _, b in tr for s in (*a, *b)}):
        activ = [f"FT{i}" for i, (_, _, b) in enumerate(tr) if s in b]; desac = [f"FT{i}" for i, (a, _, _) in enumerate(tr) if s in a]
        lignes.append(f"X{s} = {' + '.join(activ)} + X{s}.{'.'.join(d + chr(39) for d in desac)}" + ("  + init" if s == 0 else ""))
    return [f"FT{i} = {'.'.join('X%d' % k for k in a)}{'' if r == 'True' else '.' + r}" for i, (a, r, _) in enumerate(tr)] + lignes
print("\n".join(equations(tr)))

def cycle(X, e):                                         # exactement ces équations, comme dans un automate
    FT = [all(X[k] for k in a) and eval(r, {}, e) for a, r, _ in tr]
    return {s: any(FT[i] for i, t in enumerate(tr) if s in t[2]) or (X[s] and not any(FT[i] for i, t in enumerate(tr) if s in t[0])) for s in X}
random.seed(1); g = Grafcet([0], tr); X = {s: s == 0 for s in range(6)}; ecarts = 0
for _ in range(20000):
    e = {k: random.random() < .3 for k in ("dcy", "a", "b", "c")}; e["c"] = e["c"] and not e["dcy"]; g.evoluer(e)
    for _ in range(6): X = cycle(X, e)                    # quelques cycles : le temps d'arriver à l'état stable
    ecarts += {s for s in X if X[s]} != g.x
print("20 000 combinaisons au hasard, désaccords entre le dessin et les équations :", ecarts)
