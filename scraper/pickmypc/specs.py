"""Met les caractéristiques des PC portables au même format.

Chaque site écrit les choses à sa façon : "Taille de la mémoire" chez LDLC,
"Mémoire interne" chez Topbiz, et seulement le nom du produit chez PC21.
"""

import re

# Mémoire habituelle des cartes graphiques de portables, en Go
# Sert seulement quand le site ne la donne pas
MEMOIRE_GPU = {
    "RTX 5090": 24,
    "RTX 5080": 16,
    "RTX 5070 TI": 12,
    "RTX 5070": 8,
    "RTX 5060": 8,
    "RTX 5050": 8,
    "RTX 4070": 8,
    "RTX 4060": 8,
    "RTX 4050": 6,
    "RTX 3050": 4,
}

# Abréviations utilisées dans les noms de PC21
PROCESSEURS_ABREGES = [
    (r"\bCore Ultra (\d)", "Intel Core Ultra "),
    (r"(?:\bU|CU)(\d)\b", "Intel Core Ultra "),
    (r"\bCore (i\d)", "Intel Core "),
    (r"\bCore (\d)\b", "Intel Core "),
    (r"\bC(\d)\b", "Intel Core "),
    (r"\bRyzen (\d)\b", "AMD Ryzen "),
    (r"\bR(\d)-", "AMD Ryzen "),
]


def lire_nombre(texte):
    """'1.41 kg' devient 1.41"""

    nombre = re.search(r"\d+(?:[.,]\d+)?", texte or "")
    return float(nombre.group().replace(",", ".")) if nombre else None


def lire_stockage(texte):
    """'SSD 1 To' devient 1000 et 'SSD 512 Go' devient 512"""

    nombre = lire_nombre(texte)
    if nombre is None:
        return None
    return int(nombre * 1000) if re.search(r"\d\s?T[oB]", texte) else int(nombre)


def lire_poids(texte):
    """'1.41 kg' devient 1.41 et '895 g' devient 0.895"""

    poids = lire_nombre(texte)
    return poids / 1000 if poids and poids > 20 else poids


def lire_memoires_du_nom(nom):
    """Cherche la RAM et le stockage dans un nom comme '16GB 512GB' ou '8/256'."""

    raccourci = re.search(r"\b(\d{1,2})(?:GB|Go)?/(\d{3})(?!\d)", nom)
    if raccourci:
        return int(raccourci.group(1)), int(raccourci.group(2))

    ram = stockage = None

    for nombre, unite in re.findall(r"(\d+)(?:\.0)?\s?(Go|GB|To|TB)\b", nom):
        nombre = int(nombre)
        if unite in ("To", "TB"):
            stockage = stockage or nombre * 1000
        elif nombre >= 128:
            stockage = stockage or nombre
        else:
            ram = ram or nombre

    return ram, stockage


def lire_processeur_du_nom(nom):
    for motif, marque in PROCESSEURS_ABREGES:
        resultat = re.search(motif, nom)
        if resultat:
            return marque + resultat.group(1)

    return "Intel N" if re.search(r"\bN\d{3}\b", nom) else None


def lire_ecran_du_nom(nom):
    """Reconnaît 15.6", 13.3p, 14IN et 14FHD."""

    taille = re.search(r'\b(1[0-8](?:\.\d)?)\s?(?:"|p\b|IN\b|FHD)', nom)
    return float(taille.group(1)) if taille else None


def normaliser(nom, caracteristiques):
    """Renvoie les mêmes champs pour tous les sites. None = information absente."""

    c = caracteristiques or {}

    # Les symboles ™ et ® (parfois mal encodés) gênent la lecture du nom
    nom = re.sub(r"[™®\x99]", "", nom)

    ram_nom, stockage_nom = lire_memoires_du_nom(nom)

    ram = lire_nombre(c.get("Taille de la mémoire") or c.get("Mémoire interne"))
    stockage = lire_stockage(c.get("Disque fourni") or c.get("Capacité totale de stockage"))

    processeur = c.get("Processeur") or c.get("Famille de processeur")
    if processeur:
        processeur = processeur.replace("Intel série N", "Intel N")

    # Topbiz arrondit la taille (15"), mais son nom de produit est précis (15.6")
    ecran = lire_ecran_du_nom(nom) or lire_nombre(c.get("Taille de l'écran"))

    # Carte graphique : seules les GeForce sont des cartes dédiées ici
    gpu = c.get("Chipset graphique") or c.get("Carte graphique")
    if gpu == "Indisponible":
        gpu = None
    gpu_dediee = "GeForce" in (gpu or "")

    memoire_gpu = lire_nombre(c.get("Taille mémoire vidéo"))
    if gpu_dediee:
        gpu = "NVIDIA GeForce " + gpu.split("GeForce ")[1]
        if memoire_gpu is None:
            memoire_gpu = MEMOIRE_GPU.get(gpu.replace("NVIDIA GeForce ", "").upper())

    return {
        "ram_go": int(ram) if ram else ram_nom,
        "stockage_go": stockage or stockage_nom,
        "processeur": processeur or lire_processeur_du_nom(nom),
        "gpu": gpu,
        "gpu_dediee": gpu_dediee,
        "gpu_memoire_go": int(memoire_gpu) if memoire_gpu else None,
        "ecran_pouces": ecran,
        "ecran_hz": lire_nombre(c.get("Taux de rafraîchissement") or c.get("Taux de d'actualisation maximal")),
        "resolution": c.get("Résolution Max") or c.get("Résolution de l'écran"),
        "poids_kg": lire_poids(c.get("Poids")),
        "batterie_wh": lire_nombre(c.get("Capacité de la batterie")),
        "systeme": c.get("Système d'exploitation") or c.get("Système d'exploitation installé"),
        "couleur": c.get("Couleur") or c.get("Couleur du produit"),
    }


def est_complet(specs):
    """Sans ces trois informations, on ne peut pas recommander le PC."""

    return all(specs[champ] for champ in ("ram_go", "stockage_go", "processeur"))
