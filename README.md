# Musée virtuel adaptatif (IEVA)

Prototype de musée virtuel 3D adaptatif basé sur une taxonomie sémantique à 5 niveaux, la co-construction asynchrone, l'amortissement synchrone et la sélection probabiliste des œuvres.

**Auteurs :** Samuel Amadeu Loureiro, Lucas de Paula Souza  
**Rapport :** [`rapport.pdf`](rapport.pdf) (source LaTeX : [`rapport.tex`](rapport.tex))

## Structure du dépôt

- `musee-base/serveur/` : serveur Flask (`serveur.py`), modèle adaptatif (`graphe.py`), évaluation simulée (`evaluation.py`), taxonomie (`concepts.csv`) et catalogue des 76 œuvres (`inventaire.json`).
- `musee-base/client/` : scène 3D Babylon.js (`index.html`, `js/`, `css/`, `dist/`, `assets/`).
- `requirements.txt` : dépendances Python nécessaires.
- `rapport.pdf` / `rapport.tex` : rapport complet du projet.

## Prérequis

- Python 3.10+ (testé avec Python 3.12)

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate      # Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

## Lancer le musée 3D

Le projet nécessite deux terminaux : un pour l'API Flask et un pour servir les fichiers statiques du client (les modules ES du navigateur nécessitent HTTP).

### 1. Démarrer le serveur Flask (port 5000)

Exécuter depuis `musee-base/serveur/` (les chemins vers `concepts.csv` et `inventaire.json` sont relatifs) :

```bash
cd musee-base/serveur
python serveur.py
```

Le serveur écoute sur `http://127.0.0.1:5000`.

### 2. Démarrer le client HTTP (port 8000)

Dans un second terminal, depuis `musee-base/client/` :

```bash
cd musee-base/client
python -m http.server 8000
```

Ouvrir ensuite `http://127.0.0.1:8000` dans un navigateur.

- **Déplacement :** touches `Z Q S D` ou flèches directionnelles (`↑ ↓ ← →`).
- **Interaction :** cliquer dans la scène pour verrouiller le pointeur, viser une œuvre et cliquer pour signaler un intérêt (mise à jour asynchrone dans `graphe.py`), puis changer de salle pour observer la génération adaptative.

## Lancer l'évaluation hors-ligne

Pour reproduire les expériences présentées dans le rapport :

```bash
python musee-base/serveur/evaluation.py
```
