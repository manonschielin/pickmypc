import scrapy


class ProduitItem(scrapy.Item):
    """Format commun à toutes les Spiders."""

    # Informations du produit
    gtin = scrapy.Field()
    nom = scrapy.Field()
    marque = scrapy.Field()
    categorie = scrapy.Field()
    caracteristiques = scrapy.Field()
    specs = scrapy.Field()
    image = scrapy.Field()

    # Prix relevé sur le site
    site = scrapy.Field()
    prix = scrapy.Field()
    en_stock = scrapy.Field()
    url = scrapy.Field()
    date = scrapy.Field()
