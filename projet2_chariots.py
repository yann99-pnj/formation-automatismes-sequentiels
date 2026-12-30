"""Deux chariots, une zone commune. On explore TOUTES les situations possibles, au lieu d'en essayer quelques-unes."""
from collections import deque
from grafcet import Grafcet

# Chaque chariot : 0 au départ, 1 roule vers la zone, 2 dans la zone, 3 revient.
def dessin(version):
    tr, init = [], [10, 20]
    for c in (10, 20):
        autre = 30 - c
        if version == "naïve":       entrer = ([c + 1], f"z{c} and not X{autre + 2}", [c + 2]); sortir = ([c + 2], f"s{c}", [c + 3])
        elif version == "sémaphore": entrer = ([c + 1, 1], f"z{c}" + ("" if c == 10 else " and not (X11 and z10)"), [c + 2]); sortir = ([c + 2], f"s{c}", [c + 3, 1])
        elif version == "sans remise": entrer = ([c + 1, 1], f"z{c}" + ("" if c == 10 else " and not (X11 and z10)"), [c + 2]); sortir = ([c + 2], f"s{c}", [c + 3])
        tr += [([c], f"d{c}", [c + 1]), entrer, sortir, ([c + 3], f"r{c}", [c])]
    return Grafcet(init + ([1] if version != "naïve" else []), tr, nom=version)

ENTREES = [dict(zip(("d10", "d20", "z10", "z20", "s10", "s20", "r10", "r20"), (n >> k & 1 for k in range(8)))) for n in range(256)]

def explorer(g):
    """Parcours en largeur : de chaque situation, on applique les 256 combinaisons d'entrées, une transition simultanée à la fois."""
    depart = frozenset(g.init); vu = {depart: None}; file = deque([depart]); collision = None; suites = {}
    while file:
        x = file.popleft(); suites[x] = set()
        if {12, 22} <= x and collision is None: collision = x
        for n, e in enumerate(ENTREES):
            g.x = set(x); f = [(a, b) for a, r, b, _ in g.tr if a <= g.x and r(e, g)]
            y = frozenset((x - set().union(*(a for a, _ in f))) | set().union(*(b for _, b in f))) if f else x
            if y != x: suites[x].add(y)
            if y not in vu: vu[y] = (x, e); file.append(y)
    # une situation est bonne si l'on peut toujours revenir au départ
    bons = {depart}
    while True:
        plus = {x for x in suites if x not in bons and suites[x] & bons}
        if not plus: break
        bons |= plus
    return vu, collision, [x for x in suites if x not in bons]

def chemin(vu, x):
    r = []
    while vu[x]: p, e = vu[x]; r.append(f"{sorted(p)} --{'+'.join(k for k, v in e.items() if v)}--> {sorted(x)}"); x = p
    return r[::-1]

for v in ("naïve", "sans remise", "sémaphore"):
    vu, col, bloque = explorer(dessin(v))
    print(f"{v:12s} : {len(vu):2d} situations, collision {'POSSIBLE' if col else 'impossible'}, situations sans retour : {len(bloque)}")
    if col: print("   le plus court chemin vers l'accident :"); print("\n".join("     " + c for c in chemin(vu, col)))
    elif bloque: print("   exemple de blocage :", sorted(min(bloque, key=lambda x: len(chemin(vu, x)))))
