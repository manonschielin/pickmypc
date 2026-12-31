import os

import pandas as pd
import pymongo
import streamlit as st

st.set_page_config(page_title="PickMyPC", page_icon="💻")


@st.cache_resource
def get_db():
    client = pymongo.MongoClient(os.environ.get("MONGO_URI", "mongodb://localhost:27017"))
    return client["pickmypc"]


db = get_db()

st.title("PickMyPC")
st.write("Trouve le PC qu'il te faut et les composants les moins chers.")

# On garde seulement les produits qui ont au moins un prix
codes_avec_prix = db["prix"].distinct("gtin")

produits = {}
for p in db["produits"].find({"_id": {"$in": codes_avec_prix}}).sort("nom", 1):
    # Deux produits peuvent avoir le même nom : on ajoute alors le code-barres
    nom = p["nom"] if p["nom"] not in produits else f"{p['nom']} ({p['_id']})"
    produits[nom] = p

if not produits:
    st.info("Aucun produit pour le moment. Recharge la page dans quelques secondes.")
    st.stop()

nom = st.selectbox("Choisis un composant", list(produits))
produit = produits[nom]

# Dernier prix connu sur chaque site
derniers_prix = {}
for prix in db["prix"].find({"gtin": produit["_id"]}).sort("date", 1):
    derniers_prix[prix["site"]] = prix

df = pd.DataFrame(derniers_prix.values()).sort_values("prix")

st.dataframe(
    df[["site", "prix", "en_stock", "date", "url"]],
    hide_index=True,
    column_config={
        "site": "Site",
        "prix": st.column_config.NumberColumn("Prix", format="%.2f €"),
        "en_stock": "En stock",
        "date": st.column_config.DatetimeColumn("Relevé le", format="DD/MM/YYYY HH:mm"),
        "url": st.column_config.LinkColumn("Lien", display_text="Voir"),
    },
)
