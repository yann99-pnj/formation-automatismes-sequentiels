"""Choisir un vérin et prévoir sa consommation d'air."""
from math import pi
P = 6e5                                                  # 6 bar au manomètre
DIAM = {12: 6, 16: 6, 20: 8, 25: 10, 32: 12, 40: 16, 50: 20, 63: 20, 80: 25, 100: 25}      # alésage : tige (mm)
def force(D, tige=0): return P * pi / 4 * ((D / 1000) ** 2 - (tige / 1000) ** 2)
def choisir(effort, taux):                               # taux de charge : 0,5 à 0,7 selon la vitesse voulue
    for D, d in DIAM.items():
        if force(D) * taux >= effort: return D, d
def air(D, d, course, cadence):                          # litres d'air détendu par minute, aller et retour
    v = pi / 4 * (2 * (D / 1000) ** 2 - (d / 1000) ** 2) * course / 1000
    return v * (P + 1.013e5) / 1.013e5 * 1000 * cadence
print(f"{'alésage':>8s} {'sortie':>8s} {'rentrée':>8s}")
for D in (20, 32, 50, 80): print(f"{D:6d} mm {force(D):6.0f} N {force(D, DIAM[D]):6.0f} N")
D, d = choisir(25 * 9.81 + 40, .6)
print(f"\nlever 25 kg, frottement 40 N, taux 0,6 : alésage {D} mm (taux réel {(25 * 9.81 + 40) / force(D):.2f})")
print(f"course 200 mm, 12 cycles/min : {air(D, d, 200, 12):.0f} litres d'air par minute")
