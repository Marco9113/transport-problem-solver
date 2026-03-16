# Solveur de Problèmes de Transport — Recherche Opérationnelle (SM502)

Implémentation en Python des algorithmes classiques de résolution du **problème de transport** (programmation linéaire), réalisée dans le cadre du cours SM502.

---

## Fonctionnalités

- **Méthode Nord-Ouest (NO)** — solution initiale par la règle du coin nord-ouest
- **Méthode Balas-Hammer (BH)** — solution initiale par la méthode des pénalités (généralement meilleure)
- **Algorithme de la Marche-Pied (Stepping Stone)** — optimisation de la solution initiale vers l'optimum
- **Générateur de problèmes** — génération aléatoire de matrices de transport équilibrées
- **Étude de complexité empirique** — mesure des temps d'exécution pour des tailles allant jusqu'à N=10 000

---

## Structure du projet

```
rechercheop/
│
├── main.py                    # Menu interactif principal
├── transport.py               # Classe TransportProblem (NO, BH, Marche-Pied)
├── generator.py               # Générateur de fichiers de problèmes
├── etude_complexite.py        # Étude de complexité (mesures de temps)
├── etude_complexite_nuage.py  # Visualisation nuage de points
│
├── probleme1.txt              # Jeux de tests (12 instances)
│   ...
├── probleme12.txt
│
├── resultats_bruts.json       # Résultats bruts des tests
├── resultats_finaux.json      # Résultats finaux (solutions optimales)
├── nuagedepoints.png          # Graphe de complexité empirique
│
└── NEW2-2-trace-all/          # Traces complètes pour chaque instance
    ├── NEW2-2-trace1-all.txt
    ...
```

---

## Format des fichiers de problème

```
n          ← nombre de sources (lignes)
m          ← nombre de destinations (colonnes)
c_11       ← coût (source 1, destination 1)
c_12
...
c_1m
s_1        ← offre de la source 1
c_21
...
s_n
d_1 d_2 ... d_m   ← demandes des destinations
```

---

## Utilisation

### Lancer le menu interactif

```bash
python main.py
```

Options disponibles :
1. Générer un problème aléatoire (n×n)
2. Charger un fichier `.txt`
3. Résoudre par Nord-Ouest
4. Résoudre par Balas-Hammer
5. Lancer la Marche-Pied (optimisation)
6. Sauvegarder la trace complète (NO + BH + Marche-Pied)
7. Générer plusieurs fichiers aléatoires
8. Quitter

### Étude de complexité

```bash
python etude_complexite.py
```

Génère un fichier `resultats_complexite.csv` avec les temps max mesurés sur 100 itérations pour chaque taille testée (N = 10, 40, 100, 400, 1000, 4000, 10 000).

---

## Résultats — Complexité empirique

Les mesures confirment les complexités théoriques suivantes :

| Algorithme              | Complexité    |
|-------------------------|---------------|
| Nord-Ouest              | O(n)          |
| Balas-Hammer            | O(n²)         |
| Marche-Pied (NO init)   | O(n³) ou plus |
| Marche-Pied (BH init)   | O(n³) ou plus |

> La méthode Balas-Hammer fournit une meilleure solution initiale que Nord-Ouest, réduisant ainsi le nombre d'itérations nécessaires à l'optimisation par Marche-Pied.

---

## Prérequis

- Python 3.x (aucune dépendance externe requise)
- `matplotlib` *(optionnel, pour la visualisation du nuage de points)*

---

## Auteur

Projet académique — cours SM502, Recherche Opérationnelle
