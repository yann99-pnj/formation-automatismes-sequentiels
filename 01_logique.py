"""Équation à partir d'une table de vérité, puis simplification automatique (méthode de Quine-McCluskey)."""
from itertools import combinations, product

def simplifier(uns, n, libres=()):
    """uns : numéros des lignes à 1. libres : lignes où la sortie n'a pas d'importance."""
    groupes = {format(i, f"0{n}b") for i in (*uns, *libres)}; premiers = set()
    while groupes:                                       # fusionner deux lignes qui diffèrent d'un seul bit
        suivant, pris = set(), set()
        for a, b in combinations(sorted(groupes), 2):
            d = [k for k in range(n) if a[k] != b[k]]
            if len(d) == 1 and "-" not in (a[d[0]], b[d[0]]): suivant.add(a[:d[0]] + "-" + a[d[0] + 1:]); pris |= {a, b}
        premiers |= groupes - pris; groupes = suivant
    couvre = lambda t, i: all(c in ("-", b) for c, b in zip(t, format(i, f"0{n}b")))
    for k in range(1, len(premiers) + 1):                # la plus petite couverture
        bons = [c for c in combinations(sorted(premiers), k) if all(any(couvre(t, i) for t in c) for i in uns)]
        if bons: return min(bons, key=lambda c: sum(ch != "-" for t in c for ch in t))
    return ()

def ecrire(termes, noms):
    f = lambda t: ".".join(x + ("" if c == "1" else "'") for x, c in zip(noms, t) if c != "-") or "1"
    return " + ".join(f(t) for t in termes) or "0"

if __name__ == "__main__":
    # Une presse : elle descend si les deux mains sont posées, ou en mode réglage avec la clé et une main
    noms = ["g", "d", "c", "r"]                          # main gauche, main droite, clé, mode réglage
    voulu = lambda g, d, c, r: (g and d and not r) or (r and c and (g or d))
    uns = [i for i, v in enumerate(product((0, 1), repeat=4)) if voulu(*v)]
    t = simplifier(uns, 4); print("lignes à 1 :", uns); print("brut      :", ecrire([format(i, "04b") for i in uns], noms)); print("simplifié :", ecrire(t, noms))
    # Segment « a » d'un afficheur : les codes 10 à 15 n'arrivent jamais
    a = [0, 2, 3, 5, 6, 7, 8, 9]
    print("segment a, sans les cas impossibles :", ecrire(simplifier(a, 4), "DCBA")); print("segment a, en les utilisant        :", ecrire(simplifier(a, 4, range(10, 16)), "DCBA"))
