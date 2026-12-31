import json
from datetime import datetime

import scrapy

from ..items import ProduitItem


class LdlcSpider(scrapy.Spider):

    name = "ldlc"
    allowed_domains = ["www.ldlc.com"]

    categories = {
        "carte graphique": "https://www.ldlc.com/informatique/pieces-informatique/carte-graphique-interne/c4684/",
        "pc portable": "https://www.ldlc.com/informatique/ordinateur-portable/pc-portable/c4265/",
    }

    # Nombre maximum de produits par catégorie
    # Modifiable au lancement : scrapy crawl ldlc -a limite=10
    limite = 50

    def start_requests(self):
        for categorie, url in self.categories.items():
            yield scrapy.Request(
                url,
                callback=self.parse_liste,
                cb_kwargs={"categorie": categorie, "page": 1, "nb_vus": 0},
            )

    def parse_liste(self, response, categorie, page, nb_vus):
        """Parcourt une page de résultats et ouvre chaque fiche."""

        liens = response.css("li.pdt-item h3 a::attr(href)").getall()
        reste = int(self.limite) - nb_vus

        for lien in liens[:reste]:
            yield response.follow(
                lien,
                callback=self.parse_produit,
                cb_kwargs={"categorie": categorie},
            )

        nb_vus += len(liens)

        if liens and nb_vus < int(self.limite):
            page += 1
            yield scrapy.Request(
                f"{self.categories[categorie]}page{page}/",
                callback=self.parse_liste,
                cb_kwargs={"categorie": categorie, "page": page, "nb_vus": nb_vus},
            )

    def parse_produit(self, response, categorie):
        """Récupère les informations d'une fiche produit."""

        produit = self.get_json_produit(response)

        if produit is None:
            self.logger.warning("Pas de données produit : %s", response.url)
            return

        offre = produit["offers"]
        if isinstance(offre, list):
            offre = offre[0]

        images = produit.get("image")

        yield ProduitItem(
            gtin=produit.get("gtin13"),
            nom=produit.get("name"),
            marque=produit.get("brand", {}).get("name"),
            categorie=categorie,
            caracteristiques=self.get_caracteristiques(response),
            image=images[0] if isinstance(images, list) and images else images,
            site="LDLC",
            prix=offre.get("price"),
            en_stock="InStock" in str(offre.get("availability")),
            url=response.url,
            date=datetime.now(),
        )

    def get_json_produit(self, response):
        """La page contient un bloc JSON qui décrit le produit."""

        for texte in response.css('script[type="application/ld+json"]::text').getall():
            try:
                donnees = json.loads(texte, strict=False)
            except json.JSONDecodeError:
                continue

            if isinstance(donnees, dict) and donnees.get("@type") == "Product":
                return donnees

        return None

    def get_caracteristiques(self, response):
        """Transforme le tableau de caractéristiques en dictionnaire."""

        caracteristiques = {}
        nom = None

        for ligne in response.css("#product-parameters tr"):
            # Une ligne sans nom complète la caractéristique précédente
            nom = ligne.css("td.label h3::text").get() or nom

            # La valeur est parfois dans un lien
            textes = ligne.css("td.checkbox a::text").getall()
            if not textes:
                textes = ligne.css("td.checkbox ::text").getall()

            valeur = " ".join(" ".join(textes).split())

            if not nom or not valeur:
                continue

            # MongoDB n'aime pas les points dans les noms de champs
            cle = " ".join(nom.split()).replace(".", "")

            if cle in caracteristiques:
                caracteristiques[cle] += ", " + valeur
            else:
                caracteristiques[cle] = valeur

        return caracteristiques
