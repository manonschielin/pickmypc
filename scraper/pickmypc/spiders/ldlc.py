from ..boutique import BoutiqueSpider


class LdlcSpider(BoutiqueSpider):

    name = "ldlc"
    site = "LDLC"
    allowed_domains = ["www.ldlc.com"]

    categories = {
        "carte graphique": "https://www.ldlc.com/informatique/pieces-informatique/carte-graphique-interne/c4684/",
        "pc portable": "https://www.ldlc.com/informatique/ordinateur-portable/pc-portable/c4265/",
    }

    # LDLC range les produits par marque : on en prend 15 par page pour varier
    par_page = 15

    selecteur_fiches = "li.pdt-item h3 a::attr(href)"

    def get_caracteristiques(self, response):
        """Le tableau de LDLC n'a pas la même forme que les autres."""

        caracteristiques = {}
        nom = None

        for ligne in response.css("#product-parameters tr"):
            # Une ligne sans nom complète la caractéristique précédente
            nom = ligne.css("td.label h3::text").get() or nom

            # La valeur est parfois dans un lien
            textes = ligne.css("td.checkbox a::text").getall()
            if not textes:
                textes = ligne.css("td.checkbox ::text").getall()

            self.ajouter_caracteristique(caracteristiques, nom, " ".join(textes))

        return caracteristiques
