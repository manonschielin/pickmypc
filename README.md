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

Pour tout arrêter : `docker compose down`

## État du projet

- [x] Structure du projet, MongoDB et première page
- [ ] Spiders LDLC, TopAchat et Cybertek
- [ ] Recherche avec Elasticsearch
- [ ] Recommandation de PC portables
- [ ] Configuration de PC fixe

Pour l'instant, l'application affiche des produits d'exemple (`data/exemples.json`) : 20 cartes graphiques relevées le 30/12/2026.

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
| `site` | `LDLC`, `TopAchat` ou `Cybertek` |
| `prix` | nombre, en euros |
| `en_stock` | vrai ou faux |
| `url` | page du produit |
| `date` | date du relevé |

## Organisation

- Une branche par tâche, puis une pull request relue par l'autre
- `master` doit toujours fonctionner
