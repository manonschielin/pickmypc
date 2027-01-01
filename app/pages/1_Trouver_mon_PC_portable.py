import streamlit as st

from base import get_portables
from recommandation import POIDS, recommander

st.set_page_config(page_title="PickMyPC", page_icon="💻")

st.title("Trouver mon PC portable")

usage = st.selectbox("Usage principal", list(POIDS))
budget = st.slider("Budget maximum (€)", 300, 5000, 1000, step=50)

colonnes = st.columns(3)
ram_min = colonnes[0].selectbox("RAM minimum (Go)", [0, 8, 16, 32, 64])
stockage_min = colonnes[1].selectbox("Stockage minimum (Go)", [0, 256, 512, 1000])
poids_max = colonnes[2].selectbox(
    "Poids maximum (kg)", [None, 1.3, 1.5, 1.8, 2.2], format_func=lambda p: p or "Peu importe"
)

resultats = recommander(get_portables(), usage, budget, ram_min, stockage_min, poids_max)

if not resultats:
    st.warning("Aucun PC ne correspond. Augmente le budget ou retire un critère.")

for pc in resultats:
    with st.container(border=True):
        st.subheader(pc["nom"])
        st.write(f"**{pc['note']}/100** · **{pc['prix']:.2f} €** chez [{pc['site']}]({pc['url']})")
        if pc["raisons"]:
            st.write("Points forts : " + ", ".join(pc["raisons"]))
        if pc["alertes"]:
            st.caption("À vérifier : " + ", ".join(pc["alertes"]))
