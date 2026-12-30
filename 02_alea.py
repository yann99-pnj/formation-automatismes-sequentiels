"""Un aléa : la sortie devrait rester à 1, mais elle tombe un instant."""
def simuler(couverture):
    s = []; a_retarde = []
    for t in range(14):
        a = 1 if t < 5 else 0; b = c = 1
        a_retarde.append(a); non_a = 1 - a_retarde[max(0, t - 2)]          # la porte NON met 2 unités de temps
        s.append((a and b) or (non_a and c) or (couverture and b and c))
    return s
for nom, x in (("s = a.b + a'.c        ", 0), ("s = a.b + a'.c + b.c  ", 1)): print(nom, "".join("█" if v else "·" for v in simuler(x)))
print("a passe de 1 à 0 au temps 5, b = c = 1 tout le temps")
