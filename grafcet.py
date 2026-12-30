"""Un moteur de Grafcet : étapes, transitions, parallélisme, actions, temporisations. Il applique les cinq règles de la norme."""
import re

class Grafcet:
    def __init__(self, initiales, transitions, actions=None, memorisees=None, nom="G"):
        """transitions : (étapes avant, réceptivité, étapes après). Réceptivité : texte, ou fonction(e, g)."""
        self.nom, self.init = nom, set(initiales); self.tr = [(set(a), self.compiler(r), set(b), r) for a, r, b in transitions]
        self.actions, self.mem = actions or {}, memorisees or {}
        self.etapes = self.init | {s for a, _, b, _ in self.tr for s in a | b}; self.remettre()

    def remettre(self):
        self.x = set(self.init); self.t = 0.0; self.depuis = {s: 0.0 for s in self.x}; self.sorties_mem = {}; self.fige = False; self.memoriser(self.x)

    def compiler(self, r):
        if callable(r): return r
        r = re.sub(r"([\d.]+)s/X(\d+)", r"g.duree(\2) >= \1", r)                       # « 3s/X2 » : étape 2 active depuis 3 s
        r = re.sub(r"\bX(\d+)", r"(\1 in g.x)", r).replace(".et.", " and ")
        noms = lambda e: {k: v for k, v in e.items()}
        c = compile(r, "receptivite", "eval"); return lambda e, g: bool(eval(c, {"g": g}, noms(e)))

    def duree(self, s): return round(self.t - self.depuis[s], 6) if s in self.x else -1

    def memoriser(self, nouvelles):
        for s in sorted(nouvelles): self.sorties_mem.update(self.mem.get(s, {}))

    def evoluer(self, e, dt=0.0):
        """Franchit EN MÊME TEMPS toutes les transitions possibles, jusqu'à une situation stable.
        Une entrée dont le nom commence par « f_ » est un front : vraie pour un seul franchissement."""
        self.t += dt
        if self.fige: return False
        for tour in range(20):
            f = [(a, b) for a, r, b, _ in self.tr if a <= self.x and r(e, self)]
            if not f: return tour > 0
            moins = set().union(*(a for a, _ in f)); plus = set().union(*(b for _, b in f))
            nouvelles = plus - (self.x - moins); self.x = (self.x - moins) | plus      # activée ET désactivée : reste active
            for s in nouvelles: self.depuis[s] = self.t
            self.memoriser(nouvelles); e = {k: 0 if k.startswith("f_") else v for k, v in e.items()}
        raise RuntimeError(f"{self.nom} : cycle instable, étapes {self.x}")

    def forcer(self, etapes): self.x = set(etapes); self.depuis = {s: self.t for s in self.x}; self.sorties_mem = {}; self.memoriser(self.x)

    def sorties(self):
        s = dict(self.sorties_mem)
        for x in self.x:
            for a in self.actions.get(x, []): s[a] = 1
        return s
