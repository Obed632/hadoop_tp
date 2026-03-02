# Explication détaillée des codes (Hadoop MapReduce)

Ce document explique ligne par ligne le fonctionnement de **tous** les scripts Python du projet TP Hadoop.

---

## 1. Word Count classique : `mapper_wc.py`

Ce script est le mapper de base pour compter les mots (Word Count standard).

```python
#!/usr/bin/env python            # Indique au système d'utiliser Python
import sys                       # Module pour lire l'entrée standard (stdin)
import re                        # Module des expressions régulières

for line in sys.stdin:           # Pour chaque ligne du fichier texte
    words = re.findall(r"[a-zA-Z]+", line)  # Extrait uniquement les mots (lettres A-Z)
    for word in words:           # Pour chaque mot trouvé
        print "%s\t1" % word.lower()  # Émet le mot en minuscule + tabulation + 1
```

> **Pourquoi `.lower()` ?** Pour que "The" et "the" soient comptés comme le même mot.

---

## 2. Word Count classique : `reducer_wc.py`

Ce script additionne tous les "1" pour chaque mot.

```python
#!/usr/bin/env python
import sys

current_word = None              # Mémorise le mot en cours d'agrégation
current_count = 0                # Compteur cumulé pour ce mot

for line in sys.stdin:           # Lit les paires triées : "apple\t1", "apple\t1", "book\t1"...
    word, count = line.strip().split("\t")  # Sépare la ligne en mot et compteur
    count = int(count)           # Convertit "1" (texte) en 1 (entier)

    if current_word == word:     # Si c'est encore le même mot
        current_count += count   # On additionne
    else:                        # Si nouveau mot (les données arrivent triées)
        if current_word:         # Si ce n'est pas le tout premier mot
            print "%s\t%d" % (current_word, current_count)  # Affiche résultat du mot précédent
        current_word = word      # Mémorise le nouveau mot
        current_count = count    # Repart à 1

if current_word:                 # Affiche le tout dernier mot (sinon il serait perdu)
    print "%s\t%d" % (current_word, current_count)
```

---

## 3. Word Count (Par lettre initiale) : `mapper_letter.py`

Ce script extrait la première lettre de chaque mot pour préparer le comptage.

```python
#!/usr/bin/env python
# -*- coding: utf-8 -*-         # Permet les caractères accentués dans les commentaires
import sys
import re

for line in sys.stdin:           # Pour chaque ligne envoyée en entrée
    # Trouve tous les mots commençant par une lettre (ignore chiffres/ponctuation)
    words = re.findall(r'\b[a-zA-Z]\w*\b', line)

    for word in words:           # Pour chaque mot trouvé dans la ligne
        if word:                 # Si le mot n'est pas vide
            first_letter = word[0]  # Récupère la toute première lettre
            # Émet "Lettre[TAB]1" — le format Clé-Valeur attendu par Hadoop
            print "%s\t1" % first_letter
```

---

## 4. Word Count (Agrégation par lettre) : `reducer_letter.py`

Ce script additionne les "1" reçus pour chaque lettre.

```python
#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys

current_letter = None            # Mémorise la lettre en cours de traitement
current_count = 0                # Compteur cumulé pour la lettre actuelle

for line in sys.stdin:           # Lit les lignes triées : "A\t1", "A\t1", "B\t1"...
    line = line.strip()          # Supprime les espaces et retours à la ligne
    if not line: continue        # Passe à la ligne suivante si elle est vide

    try:
        letter, count = line.split('\t', 1)  # Sépare "A" et "1"
        count = int(count)       # Convertit "1" en entier
    except ValueError: continue  # Ignore les lignes mal formées

    if current_letter == letter: # Si même lettre qu'avant
        current_count += count   # On cumule
    else:                        # Si nouvelle lettre
        if current_letter:       # Affiche le résultat de la lettre précédente
            print "%s %d" % (current_letter, current_count)  # Format: "a 123"
        current_letter = letter  # Mémorise la nouvelle lettre
        current_count = count    # Réinitialise le compteur

if current_letter:               # Affiche la dernière lettre (sinon perdue)
    print "%s %d" % (current_letter, current_count)
```

---

## 5. Transcription SQL : `mapper_q1.py`

Ce mapper est **polyvalent** : il traite `Customer.txt` et `Order.txt` selon la requête passée en argument.

```python
import sys
QUERY = sys.argv[1]             # sys.argv[1] = le 1er argument en ligne de commande
                                 # Ex: "Q1", "Q2", "Q3" ou "Q4"

for line in sys.stdin:           # Lit les fichiers ligne par ligne
    parts = line.strip().split(",")  # Sépare les colonnes CSV (ex: "1,12/03/2020,Alice")

    if QUERY == "Q1":            # Requête : COUNT(*) GROUP BY MONTH
        if len(parts) == 3:      # Only Customer a 3 colonnes (id, date, nom)
            date = parts[1]      # Récupère la date : "12/03/2020"
            month = date.split("/")[1]  # Extrait le mois : "03"
            print "%s\t1" % month      # Émet (mois, 1)

    elif QUERY == "Q2":          # Requête : SELECT * ORDER BY nom
        if len(parts) == 3:
            name = parts[2]      # Récupère le nom du client
            # En mettant le NOM comme CLÉ, Hadoop va automatiquement trier par nom !
            print "%s\t%s" % (name, line.strip())  # Émet (nom, ligne complète)

    elif QUERY in ["Q3", "Q4"]:  # Requêtes avec Jointure (Reduce-side Join)
        if len(parts) == 3:      # Ligne de Customer (id, date, nom)
            # On "tague" la valeur avec 'C' pour identifier la source (Customer)
            print "%s\tC,%s" % (parts[0], parts[2])  # Émet (id, "C,nom")
        elif len(parts) == 2:    # Ligne de Order (#id, total)
            # On "tague" la valeur avec 'O' pour identifier la source (Order)
            print "%s\tO,%s" % (parts[0], parts[1])  # Émet (id, "O,montant")
```

---

## 6. Transcription SQL : `reducer_q1.py`

Ce reducer est aussi polyvalent et traite chaque requête différemment.

```python
QUERY = sys.argv[1]             # Même argument que le mapper

if QUERY == "Q1":                # GROUP BY MONTH -> on additionne les 1 par mois
    for line in sys.stdin:
        month, count = line.strip().split("\t")
        count = int(count)
        if current_month == month: current_count += count
        else:
            if current_month: print "%s\t%d" % (current_month, current_count)
            current_month, current_count = month, count

elif QUERY == "Q2":              # ORDER BY nom -> on affiche juste la valeur (déjà triée)
    for line in sys.stdin:
        print line.strip().split("\t")[1]  # Extrait la ligne complète après le tri

elif QUERY in ["Q3", "Q4"]:     # JOIN + AVG -> on associe clients et commandes par ID
    for line in sys.stdin:
        key, value = line.strip().split("\t")
        tag, data = value.split(",", 1)  # tag = "C" ou "O", data = nom ou montant

        if current_id != key:    # Changement d'ID -> traiter le groupe précédent
            # Afficher jointure (Q3) ou calculer moyenne (Q4)
            current_id = key
            name = None
            totals = []

        if tag == "C": name = data           # Mémorise le nom du client
        elif tag == "O": totals.append(data) # Accumule les montants
```

---

## 7. Statistiques Distribuées : `mapper_stats_dist.py`

Ce mapper fait des **pré-calculs locaux** pour minimiser les données envoyées sur le réseau.

```python
local_sum = 0.0                  # Cumul local de la somme
local_sum_sq = 0.0               # Cumul local de la somme des CARRÉS (pour l'écart-type)
local_count = 0                  # Nombre d'éléments lus par ce mapper
local_min = None                 # Minimum local
local_max = None                 # Maximum local

for line in sys.stdin:
    line = line.strip()
    if line:
        value = float(line)      # Convertit la chaîne en nombre décimal

        local_sum += value               # Ex: 3 + 7 = 10
        local_sum_sq += value * value    # Ex: 3² + 7² = 9 + 49 = 58
        local_count += 1                 # Compte les éléments

        if local_min is None or value < local_min: local_min = value  # Garde le plus petit
        if local_max is None or value > local_max: local_max = value  # Garde le plus grand

# À la fin, émet UNE SEULE ligne résumant tout le bloc (au lieu de millions de lignes)
if local_count > 0:
    print "stats\t%s,%s,%s,%s,%s" % (local_sum, local_sum_sq, local_count, local_min, local_max)
```

---

## 8. Statistiques (Calcul Final) : `reducer_stats_dist.py`

```python
import math

# Variables pour accumuler les résultats de tous les mappers
total_sum = 0.0
total_sum_sq = 0.0
total_count = 0
global_min = None
global_max = None

for line in sys.stdin:
    key, values = line.strip().split("\t")           # Sépare "stats" et les valeurs
    s, s_sq, count, min_val, max_val = values.split(",")  # Récupère les 5 métriques

    total_sum += float(s)          # Additionne les sommes locales de chaque mapper
    total_sum_sq += float(s_sq)    # Additionne les sommes de carrés
    total_count += int(count)      # Additionne les comptes
    if global_min is None or float(min_val) < global_min: global_min = float(min_val)
    if global_max is None or float(max_val) > global_max: global_max = float(max_val)

# Calculs mathématiques finaux
mean = total_sum / float(total_count)               # Formule : Σx / n

# Formule de la variance : E[X²] - (E[X])²
# Cela évite de recalculer depuis le début, on utilise les sommes déjà accumulées
variance = (total_sum_sq / float(total_count)) - (mean * mean)
std_dev = math.sqrt(variance)                       # Ecart-type = racine(variance)

print "Moyenne: %.2f" % mean
print "Ecart-type: %.2f" % std_dev
print "Minimum: %.2f" % global_min
print "Maximum: %.2f" % global_max
```

---

## 9. Médiane : `mapper_median.py`

```python
#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys

for line in sys.stdin:
    value = line.strip()
    if value:
        try:
            float(value)              # Vérifie que c'est bien un nombre (sans le convertir)
            # ASTUCE : On envoie TOUS les nombres avec la même clé "key"
            # Cela force Hadoop à tout envoyer vers UN SEUL Reducer
            print "key\t%s" % value
        except ValueError:
            continue                  # Ignore le texte non numérique
```

> **Pourquoi la clé fixe `"key"` ?** En MapReduce, tous les enregistrements avec la même clé vont vers le même Reducer. En utilisant une clé fixe, on garantit qu'un Reducer unique reçoit toutes les données et peut calculer la médiane globale.

---

## 10. Médiane : `reducer_median.py`

```python
#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys

values = []                          # Liste pour stocker TOUS les nombres reçus

for line in sys.stdin:
    line = line.strip()
    if not line: continue
    try:
        _, val = line.split('\t', 1) # Sépare la clé "key" et le nombre
        values.append(float(val))    # Ajoute le nombre à la liste
    except ValueError:
        continue

if not values:                       # Si aucune valeur n'a été reçue
    print "Aucune valeur trouvee."
    sys.exit(0)

values.sort()                        # TRIE toute la liste (opération clé !)
n = len(values)                      # Nombre total d'éléments

if n % 2 == 1:                       # Si le nombre d'éléments est IMPAIR
    mediane = values[n // 2]         # L'élément central (ex: pour n=5, index 2)
else:                                # Si le nombre d'éléments est PAIR
    # Moyenne des deux éléments centraux (ex: pour n=6, indices 2 et 3)
    mediane = (values[n // 2 - 1] + values[n // 2]) / 2.0

print "Mediane: %.2f" % mediane
print "Nb elements: %d" % n
```

---

## Annexe : Commandes de lancement

| Script | Commande |
|:---|:---|
| Word Count | `cat 5000.txt \| python mapper_wc.py \| sort \| python reducer_wc.py` |
| Lettres initiales | `cat 5000.txt \| python mapper_letter.py \| sort \| python reducer_letter.py` |
| Q1 - Group by mois | `cat Customer.txt \| python mapper_q1.py Q1 \| sort \| python reducer_q1.py Q1` |
| Q2 - Order by nom | `cat Customer.txt \| python mapper_q1.py Q2 \| sort \| python reducer_q1.py Q2` |
| Q3 - Jointure | `cat Customer.txt Order.txt \| python mapper_q1.py Q3 \| sort \| python reducer_q1.py Q3` |
| Q4 - Moyenne par client | `cat Customer.txt Order.txt \| python mapper_q1.py Q4 \| sort \| python reducer_q1.py Q4` |
| Statistiques | `cat nombres.txt \| python mapper_stats_dist.py \| sort \| python reducer_stats_dist.py` |
| Médiane | `cat nombres.txt \| python mapper_median.py \| sort \| python reducer_median.py` |
