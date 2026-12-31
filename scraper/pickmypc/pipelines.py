import pymongo
from scrapy.exceptions import DropItem


class NettoyagePipeline:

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

        return item


class MongoPipeline:

    champs_produit = ["nom", "marque", "categorie", "caracteristiques", "image"]
    champs_prix = ["gtin", "site", "prix", "en_stock", "url", "date"]

    def open_spider(self, spider):
        self.client = pymongo.MongoClient(spider.settings.get("MONGO_URI"))
        self.db = self.client["pickmypc"]

    def close_spider(self, spider):
        self.client.close()

    def process_item(self, item, spider):

        produit = {champ: item.get(champ) for champ in self.champs_produit}

        # LDLC a les fiches les plus complètes : il sert de référence.
        # Les autres sites ajoutent seulement les produits absents.
        operation = "$set" if item["site"] == "LDLC" else "$setOnInsert"

        self.db["produits"].update_one(
            {"_id": item["gtin"]},
            {operation: produit},
            upsert=True,
        )

        # Un document par relevé, pour garder l'historique des prix
        self.db["prix"].insert_one({champ: item.get(champ) for champ in self.champs_prix})

        return item
