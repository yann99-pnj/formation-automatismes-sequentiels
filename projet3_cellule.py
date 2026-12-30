"""Cellule robotisée à trois Grafcets : la sécurité commande la conduite, qui commande la production (guide GEMMA)."""
import random
from grafcet import Grafcet

class Cellule:
    def __init__(self):
        self.GS = Grafcet([90], [([90], "au_ok and rearm", [91]), ([91], "not au_ok", [90])], nom="GS")         # sécurité
        self.GC = Grafcet([50], [                                                                              # conduite
            ([50], "auto and marche and ref", [51]),           # A1 arrêt initial → F1 production normale
            ([50], "init and not ref", [53]),                  # A1 → A6 mise en position initiale
            ([51], "arret", [52]), ([52], "fin_cycle", [50]),  # A2 arrêt demandé en fin de cycle
            ([53], "ref", [50])], nom="GC")
        self.GP = Grafcet([0], [                                                                               # production
            ([0], "en_prod and piece", [1]), ([1], "en_bas", [2]), ([2], "0.5s/X2", [3]), ([3], "en_haut", [4]),
            ([4], "a_droite", [5]), ([5], "0.3s/X5", [6]), ([6], "a_gauche", [0])],
            actions={1: ["descendre"], 3: ["monter"], 4: ["droite"], 6: ["gauche"]}, memorisees={2: {"pince": 1}, 5: {"pince": 0}}, nom="GP")
        self.z = self.x = 0.0; self.pince = 0; self.n = 0; self.avant = set()

    def tour(self, dt=.02, **e):
        e = dict(auto=1, marche=0, arret=0, rearm=0, init=0, au_ok=1, piece=1) | e
        e |= dict(en_haut=self.z <= 0, en_bas=self.z >= 1, a_gauche=self.x <= 0, a_droite=self.x >= 1)
        e["ref"] = self.z <= 0 and self.x <= 0 and not self.pince
        self.GS.evoluer(e, dt)
        if 90 in self.GS.x:                                    # forçages : F/GC:{50}  F/GP:{0}, sorties coupées
            self.GC.forcer([50]); self.GP.forcer([0]); s = {"pince": self.pince}                  # la pince garde sa pièce !
        else:
            e["fin_cycle"] = 0 in self.GP.x; self.GC.evoluer(e, dt)
            e["en_prod"] = 51 in self.GC.x; self.GP.evoluer(e, dt); s = {"pince": self.pince} | self.GP.sorties()
            if 53 in self.GC.x:                                # A6 : monter d'abord, puis aller à gauche, puis ouvrir
                s = {"monter": 1, "pince": self.pince} if self.z > 0 else {"gauche": 1, "pince": self.pince} if self.x > 0 else {"pince": 0}
        self.s = s; v = 1.5 * dt
        self.z = min(1, max(0, self.z + v * (s.get("descendre", 0) - s.get("monter", 0)))); self.x = min(1, max(0, self.x + v * (s.get("droite", 0) - s.get("gauche", 0))))
        self.pince = s.get("pince", 0)
        if 6 in self.GP.x and 6 not in self.avant: self.n += 1
        self.avant = set(self.GP.x)
        assert not (0.02 < self.x < .98 and self.z > 0.02), "déplacement en position basse"
    def attendre(self, cond, T=30, **e):
        for _ in range(int(T / .02)):
            self.tour(**e)
            if cond(self): return True
        return False

c = Cellule(); c.tour(); c.tour(marche=1); print("marche sans réarmement → conduite", sorted(c.GC.x), "(rien ne part)")
c.tour(rearm=1); c.tour(marche=1); c.attendre(lambda c: c.n == 3); print("réarmement, marche → pièces posées :", c.n)
c.tour(arret=1); c.attendre(lambda c: 50 in c.GC.x); print("arrêt demandé → fin de cycle complète, position de référence :", c.z <= 0 and c.x <= 0)

random.seed(5); ok = tenue = 0; N = 2000
for k in range(N):                                             # un arrêt d'urgence à un instant quelconque
    c = Cellule(); c.tour(rearm=1); c.tour(marche=1)
    for _ in range(random.randrange(1, 400)): c.tour()
    tenait = c.pince; c.tour(au_ok=0)
    assert not any(c.s.get(a) for a in ("descendre", "monter", "droite", "gauche")), "un mouvement continue"
    z, x = c.z, c.x
    for _ in range(50): c.tour(au_ok=1, marche=1)               # bouton relâché, quelqu'un appuie sur Marche : rien ne doit bouger
    assert (c.z, c.x) == (z, x), "redémarrage sans réarmement"
    tenue += tenait and c.pince; c.tour(rearm=1); c.attendre(lambda c: 50 in c.GC.x and c.z <= 0 and c.x <= 0 and not c.pince, init=1)
    n = c.n; c.tour(marche=1); ok += c.attendre(lambda c: c.n > n)
print(f"{N} arrêts d'urgence au hasard : mouvements coupés {N} fois, reprise réussie {ok} fois, pièce tenue pendant l'arrêt {tenue} fois")
