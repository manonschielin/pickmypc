"""Lecture de la base MongoDB, commune à toutes les pages."""

import os

import pymongo
import streamlit as st


@st.cache_resource
def get_db():
    client = pymongo.MongoClient(os.environ.get("MONGO_URI", "mongodb://localhost:27017"))
    return client["pickmypc"]


def get_portables():
    """Renvoie les PC portables avec leur meilleur prix parmi les offres en stock."""

    db = get_db()

    # Dernier prix de chaque produit sur chaque site
    derniers = {}
    for prix in db["prix"].find().sort("date", 1):
        derniers[(prix["gtin"], prix["site"])] = prix

    # Offre la moins chère de chaque produit
    offres = {}
    for prix in derniers.values():
        gtin = prix["gtin"]
        if prix["en_stock"] and (gtin not in offres or prix["prix"] < offres[gtin]["prix"]):
            offres[gtin] = prix

    portables = []
    for produit in db["produits"].find({"categorie": "pc portable"}):
        offre = offres.get(produit["_id"])
        if offre and produit.get("specs"):
            portables.append({**produit, "prix": offre["prix"], "site": offre["site"], "url": offre["url"]})

    return portables
