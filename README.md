# PickMyPC

Comparateur de prix et conseiller PC selon l'usage (cours, gaming, IA, esthétique) et le budget.

Projet final de l'unité Data Engineering, E4 DSIA, ESIEE Paris.

**Auteurs :** Manon Schielin et Thomas Quéro

## Lancer le projet

Docker Desktop doit être démarré.

```
docker compose up --build
```

L'application est disponible sur http://localhost:8501.

Pour récupérer les produits et les prix de LDLC (10 par catégorie) :

```
docker compose run --rm scraper scrapy crawl ldlc -a limite=10
```

Pour tout arrêter : `docker compose down`

## État du projet

- [x] Structure du projet, MongoDB et première page
- [x] Spider LDLC (cartes graphiques et PC portables)
- [ ] Spider Cybertek
- [ ] Recherche avec Elasticsearch
- [ ] Recommandation de PC portables
- [ ] Configuration de PC fixe

Au lancement, l'application contient des produits d'exemple (`data/exemples.json`) : 20 cartes graphiques relevées le 30/12/2026.

## Architecture

| Dossier ou service | Rôle |
|---|---|
| `scraper/` | projet Scrapy, récupère les produits et les prix |
| `mongo` | stocke les données |
| `app/` | application web Streamlit |
| `data/` | produits d'exemple |

## Format des données

Base MongoDB `pickmypc`.

**Collection `produits`** : un document par produit

| Champ | Contenu |
|---|---|
| `_id` | code-barres du produit (13 chiffres), commun à tous les sites |
| `nom`, `marque`, `categorie` | texte |
| `caracteristiques` | dictionnaire, différent selon la catégorie |
| `image` | lien de l'image |

**Collection `prix`** : un document par produit, par site et par relevé

| Champ | Contenu |
|---|---|
| `gtin` | code-barres, correspond au `_id` du produit |
| `site` | `LDLC` ou `Cybertek` |
| `prix` | nombre, en euros |
| `en_stock` | vrai ou faux |
| `url` | page du produit |
| `date` | date du relevé |

## Sources des données

Nous respectons le `robots.txt` de chaque site, avec 1,5 seconde entre deux requêtes et un nombre limité de produits.

Nous avons lu les conditions des sites avant de les utiliser. TopAchat interdit l'extraction de ses données : nous l'avons donc écarté.

Ce projet est scolaire et non commercial.

## Organisation

- Une branche par tâche, puis une pull request relue par l'autre
- `master` doit toujours fonctionner
