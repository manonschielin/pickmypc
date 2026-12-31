import re

from ..boutique import BoutiqueSpider


class AlternateSpider(BoutiqueSpider):

    name = "alternate"
    site = "Alternate"
    allowed_domains = ["www.alternate.fr"]

    categories = {
        "carte graphique": "https://www.alternate.fr/Cartes-graphiques",
    }

    selecteur_fiches = "div.listing-container a[href*='/html/product/']::attr(href)"

    def get_page_suivante(self, response):
        """On cherche le lien vers le numéro de page suivant."""

        page = re.search(r"page=(\d+)", response.url)
        suivante = int(page.group(1)) + 1 if page else 2

        return response.css(f"a[href$='?page={suivante}']::attr(href)").get()

    def get_json_produit(self, response):
        produit = super().get_json_produit(response)

        # Le nom n'a pas la marque : "GeForce RTX 5070 OC, Carte graphique"
        if produit:
            marque = self.get_marque(produit) or ""
            nom = produit["name"].split(", Carte graphique")[0]
            produit["name"] = nom if nom.lower().startswith(marque.lower()) else f"{marque} {nom}"

        return produit

    def get_caracteristiques(self, response):
        """Le tableau a un titre (GPU), un sous-titre (Fréquence) et une valeur."""

        caracteristiques = {}
        titre = ""

        for ligne in response.css(".details-www tr"):
            # Un titre vide reprend celui de la ligne précédente
            titre = ligne.css("td.c1::text").get() or titre
            sous_titre = ligne.css("td.c2::text").get() or ""
            valeur = " ".join(ligne.css("td.c4 ::text").getall())
            self.ajouter_caracteristique(caracteristiques, f"{titre} {sous_titre}", valeur)

        return caracteristiques

    def get_gtin(self, response, produit):
        # Le site range le code-barres à 13 chiffres dans "gtin8"
        return produit.get("gtin8")
