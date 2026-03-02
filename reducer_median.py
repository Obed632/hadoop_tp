#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys

values = []  # Liste qui va stocker tous les nombres

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    try:
        _, val = line.split('\t', 1)  # Separe la cle "key" et la valeur
        values.append(float(val))     # Convertit en float et ajoute a la liste
    except ValueError:
        continue

if not values:
    print "Aucune valeur trouvee."
    sys.exit(0)

values.sort()     # Trie toute la liste en ordre croissant
n = len(values)   # Nombre total d'elements

if n % 2 == 1:
    # Nombre impair : la mediane est l'element central
    mediane = values[n // 2]
else:
    # Nombre pair : la mediane est la moyenne des deux elements centraux
    mediane = (values[n // 2 - 1] + values[n // 2]) / 2.0

print "Mediane: %.2f" % mediane
print "Nb elements: %d" % n
