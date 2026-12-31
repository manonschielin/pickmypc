import json
from datetime import datetime

import scrapy

from .items import ProduitItem


class BoutiqueSpider(scrapy.Spider):
    """Code commun à toutes les boutiques.

    Chaque Spider hérite de cette classe et précise seulement
    ce qui change : le nom du site, les adresses et les sélecteurs.
    """

    # À définir dans chaque Spider
    site = None
    categories = {}
    selecteur_fiches = None

    # Nombre maximum de produits par catégorie
    # Modifiable au lancement : scrapy crawl ldlc -a limite=10
    limite = 50

    # Une seule catégorie si besoin : -a categorie="pc portable"
    categorie = None

    # Nombre de produits pris sur chaque page (None = tous)
    par_page = None

    def start_requests(self):
        for categorie, url in self.categories.items():
            if self.categorie and self.categorie != categorie:
                continue

            yield scrapy.Request(
                url,
                callback=self.parse_liste,
                cb_kwargs={"categorie": categorie, "nb_vus": 0},
            )

    def parse_liste(self, response, categorie, nb_vus):
        """Parcourt une page de résultats et ouvre chaque fiche."""

        liens = response.css(self.selecteur_fiches).getall()[:self.par_page]
        reste = int(self.limite) - nb_vus

        for lien in liens[:reste]:
            yield response.follow(
                lien,
                callback=self.parse_produit,
                cb_kwargs={"categorie": categorie},
            )

        nb_vus += len(liens)
        page_suivante = self.get_page_suivante(response)

        if liens and page_suivante and nb_vus < int(self.limite):
            yield response.follow(
                page_suivante,
                callback=self.parse_liste,
                cb_kwargs={"categorie": categorie, "nb_vus": nb_vus},
            )

    def get_page_suivante(self, response):
        """Renvoie None s'il n'y a pas d'autre page."""

        return response.css('link[rel="next"]::attr(href)').get()

    def parse_produit(self, response, categorie):
        """Récupère les informations d'une fiche produit."""

        produit = self.get_json_produit(response)

        if produit is None:
            self.logger.warning("Pas de données produit : %s", response.url)
            return

        offre = produit.get("offers") or {}
        if isinstance(offre, list):
            offre = offre[0]

        # On compare seulement des produits neufs
        etat = offre.get("itemCondition", "NewCondition")
        if "NewCondition" not in etat:
            return

        yield ProduitItem(
            gtin=self.get_gtin(response, produit),
            nom=produit.get("name"),
            marque=self.get_marque(produit),
            categorie=categorie,
            caracteristiques=self.get_caracteristiques(response),
            image=self.get_image(response, produit),
            site=self.site,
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

            # Certains sites mettent le produit dans une liste
            if isinstance(donnees, list) and donnees:
                donnees = donnees[0]

            if isinstance(donnees, dict) and donnees.get("@type") == "Product":
                return donnees

        return None

    def get_gtin(self, response, produit):
        return produit.get("gtin13") or produit.get("gtin")

    def get_marque(self, produit):
        marque = produit.get("brand")
        return marque.get("name") if isinstance(marque, dict) else marque

    def get_image(self, response, produit):
        image = produit.get("image")
        if isinstance(image, list):
            image = image[0] if image else None
        return response.urljoin(image) if image else None

    def get_caracteristiques(self, response):
        """Transforme le tableau de caractéristiques en dictionnaire."""

        caracteristiques = {}

        for ligne in response.css("table tr"):
            nom = ligne.css("th::text").get()
            valeur = " ".join(ligne.css("td ::text").getall())
            self.ajouter_caracteristique(caracteristiques, nom, valeur)

        return caracteristiques

    def ajouter_caracteristique(self, caracteristiques, nom, valeur):
        # MongoDB n'aime pas les points dans les noms de champs
        nom = " ".join((nom or "").split()).replace(".", "")
        valeur = " ".join((valeur or "").split())

        if not nom or not valeur:
            return

        if nom not in caracteristiques:
            caracteristiques[nom] = valeur
        elif valeur not in caracteristiques[nom]:
            caracteristiques[nom] += ", " + valeur
