from ..boutique import BoutiqueSpider


class TopbizSpider(BoutiqueSpider):

    name = "topbiz"
    site = "Topbiz"
    allowed_domains = ["www.topbiz.fr"]

    categories = {
        "carte graphique": "https://www.topbiz.fr/79-cartes-graphiques",
        "pc portable": "https://www.topbiz.fr/72-ordinateurs-portables",
    }

    selecteur_fiches = "a.product-miniature__title::attr(href)"

    def get_caracteristiques(self, response):
        """Topbiz utilise une liste au lieu d'un tableau."""

        caracteristiques = {}

        for ligne in response.css("li.details__item--feature"):
            nom = ligne.css(".details__title::text").get()
            valeur = " ".join(ligne.css(".details__right ::text").getall())
            self.ajouter_caracteristique(caracteristiques, nom, valeur)

        return caracteristiques
