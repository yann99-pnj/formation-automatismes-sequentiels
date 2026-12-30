"""Poinçonneuse : le vérin A serre la pièce, le vérin B poinçonne, puis tout revient. Séquence A+ B+ B- A-."""
from grafcet import Grafcet

class Verin:                                             # distributeur bistable 5/2 : il garde sa position sans courant
    def __init__(self, duree): self.x, self.sens, self.v = 0.0, 0, 1 / duree
    def bouger(self, plus, moins, dt):
        if plus and moins: raise RuntimeError("les deux bobines du distributeur sont alimentées ensemble")
        self.sens = 1 if plus else -1 if moins else self.sens
        self.x = min(1, max(0, self.x + self.sens * self.v * dt))
    a0 = property(lambda s: s.x <= 0); a1 = property(lambda s: s.x >= 1)

def machine():
    return Grafcet([0],
        [([0], "dcy and piece and a0 and b0", [1]), ([1], "a1 and 0.3s/X1", [2]), ([2], "b1", [3]), ([3], "b0", [4]), ([4], "a0", [5]), ([5], "not dcy", [0])],
        actions={1: ["Aplus"], 2: ["Bplus"], 3: ["Bmoins"], 4: ["Amoins"]}, nom="poinçonneuse")

def jouer(panne=None, T=6.0, dt=.02):
    A, B, g = Verin(.8), Verin(.5), machine(); trace = {"A": [], "B": []}; cap = {"dcy": [], "a1": [], "b1": []}; etapes = []; vus = {}
    for k in range(int(T / dt)):
        t = k * dt; e = dict(dcy=.3 < t < .6, piece=True, a0=A.a0, a1=A.a1 and panne != "a1 coupé", b0=B.a0, b1=B.a1)
        g.evoluer(e, dt); s = g.sorties(); A.bouger(s.get("Aplus"), s.get("Amoins"), dt)
        if panne != "B coincé" or B.x < .5: B.bouger(s.get("Bplus"), s.get("Bmoins"), dt)
        vus = {n: (k % 5 != 0 and vus[n]) or bool(e[n]) for n in cap}                 # ne pas rater un contact bref
        if k % 5 == 4:
            for n, v in (("A", A), ("B", B)): trace[n].append(v.x)
            for n in cap: cap[n].append(vus[n])
        if not etapes or etapes[-1][1] != sorted(g.x)[0]: etapes.append((t, sorted(g.x)[0]))
        assert not (B.x > 0 and A.x < 1), "poinçon descendu sur une pièce non serrée"
    return trace, cap, etapes, g

trace, cap, etapes, g = jouer()
print("diagramme des phases (0,1 s par caractère)")
for n, l in trace.items(): print(f"  vérin {n}  " + "".join(" ▁▂▃▄▅▆▇█"[round(x * 8)] if round(x * 8) else "_" for x in l))
for n, l in cap.items(): print(f"  {n:7s}  " + "".join("█" if x else "·" for x in l))
print("étapes :", ", ".join(f"{t:.2f} s → {e}" for t, e in etapes))
for p in ("a1 coupé", "B coincé"):
    *_, etapes, g = jouer(p); print(f"panne « {p} » : bloqué à l'étape {sorted(g.x)[0]} depuis {g.duree(sorted(g.x)[0]):.1f} s, rien ne le signale")
