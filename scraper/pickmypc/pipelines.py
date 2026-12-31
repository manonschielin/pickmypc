import re

import pymongo
from scrapy.exceptions import DropItem

from .specs import normaliser


class NettoyagePipeline:

    # Mots présents dans le nom de toutes les cartes graphiques
    mots_carte_graphique = re.compile(r"geforce|radeon|quadro|\b(rtx|gtx|gt|rx|arc)\b", re.I)

    def process_item(self, item, spider):

        # Sans code-barres ou sans prix, on ne peut pas comparer
        if not item.get("gtin"):
            raise DropItem(f"Pas de code-barres : {item.get('url')}")

        if not item.get("prix"):
            raise DropItem(f"Pas de prix : {item.get('url')}")

        # Même format partout : 13 chiffres
        item["gtin"] = str(item["gtin"]).strip().zfill(13)
        item["prix"] = float(item["prix"])
        item["nom"] = " ".join(item["nom"].split())

        # Certains sites mélangent d'autres composants dans la catégorie
        if item["categorie"] == "carte graphique":
            if not self.mots_carte_graphique.search(item["nom"]):
                raise DropItem(f"Pas une carte graphique : {item['nom']}")

        # On compare seulement des produits neufs ("Refursbished" existe vraiment)
        if re.search(r"refur|recondition", item["nom"], re.I):
            raise DropItem(f"Produit reconditionné : {item['nom']}")

        if item["categorie"] == "pc portable":
            item["specs"] = normaliser(item["nom"], item["caracteristiques"])

        # "Asus" et "ASUS" deviennent la même marque
        if item.get("marque"):
            item["marque"] = item["marque"].strip().upper()

        return item


class MongoPipeline:

    champs_produit = ["nom", "marque", "categorie", "caracteristiques", "specs", "image"]
    champs_prix = ["gtin", "site", "prix", "en_stock", "url", "date"]

    def open_spider(self, spider):
        self.client = pymongo.MongoClient(spider.settings.get("MONGO_URI"))
        self.db = self.client["pickmypc"]

    def close_spider(self, spider):
        self.client.close()

    def process_item(self, item, spider):

        produit = {champ: item.get(champ) for champ in self.champs_produit}

        # LDLC a les fiches les plus complètes : il sert de référence.
        # Les autres sites ajoutent les produits absents ou complètent
        # une fiche qui n'a pas encore de caractéristiques.
        ancien = self.db["produits"].find_one({"_id": item["gtin"]})
        a_completer = ancien and not ancien["caracteristiques"] and produit["caracteristiques"]

        if item["site"] == "LDLC" or not ancien or a_completer:
            self.db["produits"].update_one(
                {"_id": item["gtin"]},
                {"$set": produit},
                upsert=True,
            )

        # Un document par relevé, pour garder l'historique des prix
        self.db["prix"].insert_one({champ: item.get(champ) for champ in self.champs_prix})

        return item
