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

Pour récupérer les produits et les prix d'un site (10 par catégorie), avec `ldlc`, `topbiz`, `pc21` ou `alternate` :

```
docker compose run --rm scraper scrapy crawl ldlc -a limite=10
```

Options : `-a limite=50` (nombre de produits par catégorie) et `-a categorie="pc portable"` (une seule catégorie).

Pour tout arrêter : `docker compose down`

## État du projet

- [x] Structure du projet, MongoDB et première page
- [x] Spider LDLC (cartes graphiques et PC portables)
- [x] Spiders Topbiz, PC21 et Alternate (cartes graphiques seulement pour Alternate)
- [x] Caractéristiques des PC portables au même format
- [ ] Recherche avec Elasticsearch
- [ ] Recommandation de PC portables
- [ ] Configuration de PC fixe

Au lancement, l'application contient des produits d'exemple (`data/exemples.json`) : 22 cartes graphiques et 36 PC portables, relevés les 30 et 31/12/2026.

## Architecture

| Dossier ou service | Rôle |
|---|---|
| `scraper/` | projet Scrapy, récupère les produits et les prix |
| `mongo` | stocke les données |
| `app/` | application web Streamlit |
| `data/` | produits d'exemple |

## Les Spiders

`boutique.py` contient le code commun : parcourir les listes, ouvrir les fiches et lire les données.
Chaque Spider hérite de cette classe et précise seulement ce qui change sur son site.

Pour ajouter un site, il suffit de créer une nouvelle Spider avec son nom, ses adresses et ses sélecteurs.

## Format des données

Base MongoDB `pickmypc`.

**Collection `produits`** : un document par produit

| Champ | Contenu |
|---|---|
| `_id` | code-barres du produit (13 chiffres), commun à tous les sites |
| `nom`, `marque`, `categorie` | texte |
| `caracteristiques` | dictionnaire, différent selon la catégorie |
| `specs` | PC portables seulement : caractéristiques au même format (voir ci-dessous) |
| `image` | lien de l'image |

**Champ `specs`** : calculé par `specs.py`, identique pour tous les sites. Une information absente vaut `None`.

| Champ | Exemple |
|---|---|
| `ram_go`, `stockage_go` | 16, 512 |
| `processeur` | Intel Core Ultra 7 |
| `gpu`, `gpu_dediee`, `gpu_memoire_go` | NVIDIA GeForce RTX 5060, vrai, 8 |
| `ecran_pouces`, `ecran_hz`, `resolution` | 15.6, 144, 1920 x 1080 pixels |
| `poids_kg`, `batterie_wh` | 1.41, 70 (LDLC seulement) |
| `systeme`, `couleur` | Windows 11 Famille, Noir |

Un PC sans RAM, stockage ou processeur connu ne pourra pas être recommandé.

**Collection `prix`** : un document par produit, par site et par relevé

| Champ | Contenu |
|---|---|
| `gtin` | code-barres, correspond au `_id` du produit |
| `site` | `LDLC`, `Topbiz`, `PC21` ou `Alternate` |
| `prix` | nombre, en euros |
| `en_stock` | vrai ou faux |
| `url` | page du produit |
| `date` | date du relevé |

## Sources des données

Nous respectons le `robots.txt` de chaque site, avec 2 secondes entre deux requêtes et un nombre limité de produits.

Nous avons lu les conditions des sites avant de les utiliser. Sites écartés :

- **TopAchat** interdit l'extraction de ses données.
- **Cybertek, Grosbill et 1foDiscount** bloquent les robots (erreur 403). Nous n'avons pas cherché à contourner ce blocage.

Ce projet est scolaire et non commercial.

## Organisation

- Une branche par tâche, puis une pull request relue par l'autre
- `master` doit toujours fonctionner
