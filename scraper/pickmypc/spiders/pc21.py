from ..boutique import BoutiqueSpider


class Pc21Spider(BoutiqueSpider):

    name = "pc21"
    site = "PC21"
    allowed_domains = ["www.pc21.fr"]

    categories = {
        "carte graphique": "https://www.pc21.fr/composant-pc/cartes-graphiques-videos/g113/",
        "pc portable": "https://www.pc21.fr/pc-portable/u26/",
    }

    selecteur_fiches = "a.lien_produit_recherche::attr(href)"

    def get_json_produit(self, response):
        """PC21 n'a pas de bloc JSON : les données sont dans des balises itemprop."""

        nom = response.css('[itemprop="name"]::text').get()
        prix = response.css('meta[itemprop="price"]::attr(content)').get()

        if not nom or not prix:
            return None

        return {
            "name": nom,
            "brand": response.css('[itemprop="brand"] meta[itemprop="name"]::attr(content)').get(),
            "gtin": response.css('[itemprop="gtin13"]::text, [itemprop="gtin12"]::text').get(),
            "image": response.css('[itemprop="image"] img::attr(src)').get(),
            "offers": {
                "price": prix,
                "availability": response.css('[itemprop="availability"]::attr(href)').get(),
                "itemCondition": response.css('[itemprop="itemCondition"]::attr(href)').get() or "NewCondition",
            },
        }

    def get_caracteristiques(self, response):
        # La fiche technique n'est pas structurée sur ce site
        return {}
