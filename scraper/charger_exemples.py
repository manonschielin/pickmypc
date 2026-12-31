"""Charge les produits d'exemple dans MongoDB."""

import json
import os
from datetime import datetime

import pymongo

from pickmypc.specs import normaliser

client = pymongo.MongoClient(os.environ.get("MONGO_URI", "mongodb://localhost:27017"))
db = client["pickmypc"]

with open("/data/exemples.json", encoding="utf-8") as fichier:
    exemples = json.load(fichier)

# $setOnInsert : ajoute les produits absents, sans écraser les vraies fiches
for produit in exemples["produits"]:
    db["produits"].update_one({"_id": produit["_id"]}, {"$setOnInsert": produit}, upsert=True)

for prix in exemples["prix"]:
    prix["date"] = datetime.fromisoformat(prix["date"])
    cle = {"gtin": prix["gtin"], "site": prix["site"], "date": prix["date"]}
    db["prix"].replace_one(cle, prix, upsert=True)

# Recalcule les caractéristiques communes de tous les PC portables
for produit in db["produits"].find({"categorie": "pc portable"}):
    specs = normaliser(produit["nom"], produit["caracteristiques"])
    db["produits"].update_one({"_id": produit["_id"]}, {"$set": {"specs": specs}})

print(db["produits"].count_documents({}), "produits,", db["prix"].count_documents({}), "prix")

client.close()
