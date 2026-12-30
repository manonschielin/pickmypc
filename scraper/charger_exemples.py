"""Charge les produits d'exemple dans MongoDB."""

import json
import os
from datetime import datetime

import pymongo

client = pymongo.MongoClient(os.environ.get("MONGO_URI", "mongodb://localhost:27017"))
db = client["pickmypc"]

with open("/data/exemples.json", encoding="utf-8") as fichier:
    exemples = json.load(fichier)

# replace_one + upsert : pas de doublon si on relance
for produit in exemples["produits"]:
    db["produits"].replace_one({"_id": produit["_id"]}, produit, upsert=True)

for prix in exemples["prix"]:
    prix["date"] = datetime.fromisoformat(prix["date"])
    cle = {"gtin": prix["gtin"], "site": prix["site"], "date": prix["date"]}
    db["prix"].replace_one(cle, prix, upsert=True)

print(db["produits"].count_documents({}), "produits,", db["prix"].count_documents({}), "prix")

client.close()
