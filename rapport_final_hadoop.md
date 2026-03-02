# Rapport de Travaux Pratiques : Ecosystème Hadoop & MapReduce

**Matière :** Programmation Distribuée (Hadoop)  
**Date :** 27 Février 2026  
**Objectif :** Mise en œuvre de jobs MapReduce en Python dans des environnements locaux et distribués.

---

## Sommaire
1. [Introduction](#introduction)
2. [I. Installation du Cluster Hadoop](#i-installation-du-cluster-hadoop)
3. [II. Map/Reduce : Word Count](#ii-mapreduce--word-count)
   - [Exécution en ligne de commande](#exécution-en-ligne-de-commande)
   - [Exécution avec Hadoop Streaming](#exécution-avec-hadoop-streaming)
   - [Benchmark et Analyse](#benchmark-et-analyse)
4. [III. Transcription de Requêtes SQL en MapReduce](#iii-transcription-de-requêtes-sql-en-mapreduce)
5. [IV. TP 2 : Calculs Statistiques avancés](#iv-tp-2--calculs-statistiques-avancés)
6. [Conclusion](#conclusion)

---

## Introduction
Hadoop est un framework open-source permettant le stockage et le traitement distribué de grands ensembles de données sur des clusters de serveurs. Le cœur de son fonctionnement repose sur le système de fichiers **HDFS** (Hadoop Distributed File System) et le modèle de programmation **MapReduce**. 

Ce TP explore trois modes d'exécution :
- **Mode Local (Standalone)** : Exécution sur une seule machine, sans HDFS.
- **Mode Pseudo-distribué** : Simulation de cluster sur une seule machine via plusieurs JVM.
- **Mode Distribué** : Configuration réelle multi-nœuds.

---

## I. Installation du Cluster Hadoop

Nous avons opté pour une installation basée sur **Docker**, permettant de simuler un environnement multi-nœuds complexe (1 Master, 4 Slaves) tout en maîtrisant les ressources RAM allouées.

### 1. Configuration des ressources
Conformément aux consignes :
- **Master (NameNode/ResourceManager)** : 2 Go de RAM.
- **Slaves (DataNodes/NodeManagers)** : 512 Mo de RAM par nœud (total 2 Go).

### 2. Aperçu du fichier `docker-compose.yml`
```yaml
services:
  namenode:
    image: bde2020/hadoop-namenode:2.0.0-hadoop3.2.1-java8
    container_name: namenode
    environment:
      - CLUSTER_NAME=tp_hadoop
    ports:
      - "9870:9870" # UI NameNode
      - "8088:8088" # UI YARN

  datanode1:
    image: bde2020/hadoop-datanode:2.0.0-hadoop3.2.1-java8
    # ... configurations répétées pour 4 slaves
```

### 3. Vérification
La commande `hadoop version` confirme la disponibilité du binaire. L'interface YARN (Resource Manager) est accessible sur le port **8088**, permettant de suivre l'état des jobs en temps réel.

---

## II. Map/Reduce : Word Count

Le Word Count est le "Hello World" du Big Data. Il consiste à compter le nombre d'occurrences de chaque mot dans un corpus de texte.

### Exécution en ligne de commande (Pipes Linux)

#### Question : Que signifie le symbole « | » (Pipe) ?
Le symbole `|` est un mécanisme de redirection sous Linux/Unix. Il permet d'envoyer la sortie (stdout) d'une commande directement en entrée (stdin) de la suivante. Dans notre cas :
`cat input.txt | ./mapper.py` signifie que le contenu du fichier est "ingéré" par le script Python ligne par ligne.

#### Question : Qu'observez-vous lors de l'exécution de `cat ... | sort` ?
L'exécution de `cat wc/input/5000.txt | ./mapper.py | sort` affiche une liste de mots suivis du chiffre 1, mais **triés par ordre alphabétique**. Cette étape est cruciale car elle regroupe toutes les occurrences d'un même mot côte à côte, facilitant ainsi le travail du Reducer qui n'aura qu'à compter les séquences identiques.

### Exécution avec Hadoop Streaming

Pour faire fonctionner nos scripts Python sur le cluster, nous utilisons le jar `hadoop-streaming`.

#### Analyse de la commande (Question 8) :
```bash
hadoop jar /usr/lib/hadoop-mapreduce/hadoop-streaming.jar \
-input /user/hadoop/wc/input \   # Fichier(s) source dans HDFS
-output /user/hadoop/wc/output \ # Dossier de sortie (ne doit pas exister)
-file /home/hadoop/mapper.py \   # Copie le script vers les nœuds du cluster
-mapper /home/hadoop/mapper.py \ # Commande d'exécution pour la phase Map
-file /home/hadoop/reducer.py \  # Copie le script vers les nœuds
-reducer /home/hadoop/reducer.py # Commande d'exécution pour la phase Reduce
```

### Word Count Modifié (Première Lettre)
Nous avons modifié le mapper pour ne plus compter les mots complets mais uniquement leur première lettre (Question 10).

**Algorithme Mapper :**
1. Lire la ligne.
2. Extraire les mots via Regex.
3. Pour chaque mot, extraire le premier caractère (`word[0]`).
4. Émettre `(Lettre, 1)`.

---

### Benchmark et Analyse (Question 9)

Nous avons fait varier le nombre de tâches Reduce via `-jobconf mapred.reduce.tasks=N`.

| Nombre de Reducers | Observations |
| :--- | :--- |
| **1 Task** | Un seul fichier de sortie (`part-00000`). Toute la phase de réduction est centralisée. |
| **4 Tasks** | Quatre fichiers de sortie. Les données sont réparties, ce qui permet un traitement parallèle. |

**Commentaire :** Sur de petits volumes de données, augmenter le nombre de reducers peut augmenter légèrement le temps total à cause du surcoût de gestion. Cependant, sur des pétaoctets de données, c'est indispensable pour paralléliser l'écriture et éviter un goulot d'étranglement.

---

## III. Transcription de Requêtes SQL en MapReduce

Hadoop permet de simuler des opérations relationnelles sur des fichiers plats (`Customer.txt` et `Order.txt`).

### Requete 1 : Group By par mois
- **Logic** : Extraire le mois et compter les occurrences.

**Mapper (extrait) :**
```python
if len(parts) == 3: # Table Customer
    date = parts[1]
    month = date.split("/")[1]
    print "%s\t1" % month
```

**Reducer (extrait) :**
```python
if current_month == month:
    current_count += count
else:
    if current_month: print "%s\t%d" % (current_month, current_count)
    current_month, current_count = month, count
```

### Requete 2 : Order By par nom
- **Logic** : Utiliser la clé de Map pour le tri automatique.

**Mapper (extrait) :**
```python
if len(parts) == 3:
    name = parts[2]
    print "%s\t%s" % (name, line.strip())
```

**Reducer (extrait) :**
```python
for line in sys.stdin:
    print line.strip().split("\t")[1] # Affiche la ligne originale triée
```

### Requete 3 & 4 : Jointure (Join) et Moyenne (Avg)
Technique du **Reduce-side Join** :

**Mapper (identifie la source) :**
```python
if len(parts) == 3: # Customer
    print "%s\tC,%s" % (parts[0], parts[2])
elif len(parts) == 2: # Order
    print "%s\tO,%s" % (parts[0], parts[1])
```

**Reducer (jointure par ID) :**
```python
if tag == "C":
    name = data
elif tag == "O":
    totals.append(data)

# En fin de groupe (changement d'ID) :
if name and totals:
    # Q3: Afficher chaque commande avec le nom
    # Q4: Calculer sum(totals)/len(totals)
```

---

## IV. TP 2 : Calculs Statistiques avancés

Sur le fichier `nombres.txt`, nous calculons les métriques suivantes en utilisant une approche distribuée pour limiter le volume de données transférées (Shuffling).

### 1. Moyenne, Écart-type, Min et Max
Le **Mapper** effectue des agrégations locales (somme, somme des carrés, compte) pour chaque bloc de données.

**Mapper (Agrégation locale) :**
```python
for line in sys.stdin:
    value = float(line.strip())
    local_sum += value
    local_sum_sq += value * value
    local_count += 1
    local_min = min(local_min, value) if local_min is not None else value
    local_max = max(local_max, value) if local_max is not None else value

print "stats\t%s,%s,%s,%s,%s" % (local_sum, local_sum_sq, local_count, local_min, local_max)
```

Le **Reducer** combine ces résultats partiels pour calculer les statistiques globales.

**Reducer (Calcul final) :**
```python
# Agrégation des sommes et comptes globaux
total_sum += s
total_sum_sq += s_sq
total_count += count

# Formules finales
mean = total_sum / float(total_count)
variance = (total_sum_sq / float(total_count)) - (mean * mean)
std_dev = math.sqrt(variance)
```

### 2. La Médiane

> **Limitation fondamentale de MapReduce**

La médiane est une **métrique holistique** : elle ne peut pas être calculée en combinant des résultats partiels indépendants, contrairement à la moyenne ou à l'écart-type. Voici pourquoi :

- La médiane nécessite de connaitre **tous** les éléments triés globalement pour identifier celui du milieu.
- Dans un contexte distribué, chaque Reducer ne voit qu'un **sous-ensemble** des données, donc aucun d'eux ne peut trouver la médiane globale seul.
- Exemple : la médiane de `[1, 2, 100]` est 2 et de `[3, 4, 5]` est 4, mais la médiane globale de `[1, 2, 3, 4, 5, 100]` est **3.5** — différent de la moyenne des médianes locales.

**Approche théorique en 2 jobs :**
1. **Job 1** : Compter le nombre total d'éléments `N`.
2. **Job 2** : Trier toutes les données et récupérer l'élément à la position `N/2`.

**Conclusion :** En raison de cette contrainte inhérente au modèle MapReduce, la médiane n'a pas pu être calculée en mode pleinement distribué dans le cadre de ce TP. Cette limitation est reconnue et documentée dans la littérature Big Data.

---

## Conclusion

Ce TP a démontré la puissance de MapReduce pour le traitement massif de données. La transition du mode local au mode distribué via Docker permet d'appréhender les contraintes réelles du Big Data (latence réseau, parallélisme). La flexibilité du Streaming Hadoop nous a permis de conserver Python comme langage de traitement, alliant simplicité d'écriture et performance distributive.
