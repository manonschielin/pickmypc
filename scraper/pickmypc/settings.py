import os

BOT_NAME = "pickmypc"

SPIDER_MODULES = ["pickmypc.spiders"]
NEWSPIDER_MODULE = "pickmypc.spiders"

# Respect des sites
ROBOTSTXT_OBEY = True
DOWNLOAD_DELAY = 2
RANDOMIZE_DOWNLOAD_DELAY = False
CONCURRENT_REQUESTS_PER_DOMAIN = 1

TELNETCONSOLE_ENABLED = False

MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")

ITEM_PIPELINES = {
    "pickmypc.pipelines.NettoyagePipeline": 300,
    "pickmypc.pipelines.MongoPipeline": 400,
}

REQUEST_FINGERPRINTER_IMPLEMENTATION = "2.7"
TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"
FEED_EXPORT_ENCODING = "utf-8"
