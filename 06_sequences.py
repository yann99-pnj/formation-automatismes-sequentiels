"""Séquences de vérins : un même problème, facile ou difficile selon l'ordre des mouvements."""
def analyser(seq):
    """« A+ B+ B- A- » : relever l'état des fins de course avant chaque mouvement, chercher les situations identiques."""
    pos = {m[0]: 0 for m in seq.split()}; vus = {}; conflits = []
    for m in seq.split():
        etat = tuple(pos.values())
        if etat in vus: conflits.append((vus[etat], m, dict(pos)))
        vus[etat] = m; pos[m[0]] = m[1] == "+"
    return conflits
def groupes(seq):
    """Méthode cascade : un nouveau groupe dès qu'une lettre se répète."""
    g = [[]]
    for m in seq.split():
        if any(x[0] == m[0] for x in g[-1]): g.append([])
        g[-1].append(m)
    if len(g) > 1 and not {x[0] for x in g[0]} & {x[0] for x in g[-1]}: g[0] = g.pop() + g[0]
    return g
for s in ("A+ B+ A- B-", "A+ B+ B- A-", "A+ B+ B- C+ C- A-"):
    c = analyser(s); print(f"{s}\n   groupes : {' | '.join(' '.join(x) for x in groupes(s))}")
    for a, b, p in c: print(f"   mêmes capteurs avant {a} et avant {b} : il faut une mémoire")
    if not c: print("   chaque situation est unique : les capteurs suffisent")
