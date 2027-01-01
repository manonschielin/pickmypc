"""Note les PC portables sur 100 selon l'usage.

1. On retire les PC trop chers ou qui ne respectent pas les critères.
2. Chaque critère (RAM, poids...) reçoit une note entre 0 et 1.
3. La note finale est la somme des notes multipliées par les poids de l'usage.
"""

import re

# Importance de chaque critère. Le total fait 100 pour chaque usage.
POIDS = {
    "Cours": {"poids": 25, "batterie": 20, "processeur": 20, "ram": 15, "prix": 15, "stockage": 5},
    "Gaming": {"carte graphique": 50, "processeur": 20, "fluidité": 15, "ram": 15},
    "IA": {"mémoire graphique": 45, "ram": 25, "processeur": 15, "stockage": 15},
    "Esthétique": {"couleur": 35, "poids": 25, "résolution": 25, "processeur": 15},
}

# Note des cartes graphiques, de la plus puissante à la moins puissante
CARTES = {
    "RTX 5090": 1.0,
    "RTX 5080": 0.9,
    "RTX 5070 TI": 0.8,
    "RTX 5070": 0.65,
    "RTX 4070": 0.6,
    "RTX 5060": 0.55,
    "RTX 4060": 0.5,
    "RTX 5050": 0.4,
    "RTX 4050": 0.3,
    "RTX 3050": 0.2,
}

# Le chiffre à la fin du nom donne la gamme : Core i5, Ryzen 7, Core Ultra 9...
GAMMES = {"3": 0.3, "5": 0.6, "7": 0.8, "9": 1.0}

# Processeurs dont le nom ne suit pas cette règle
AUTRES_PROCESSEURS = {
    "MAX+": 1.0,
    "RTX Spark": 0.9,
    "X2 Elite": 0.9,
    "X Elite": 0.8,
    "X2 Plus": 0.7,
    "Snapdragon X": 0.6,
    "Apple": 0.6,
    "Snapdragon C": 0.1,
    "Pentium": 0.1,
    "Intel N": 0.1,
}

# Ces puces partagent leur RAM avec la partie graphique, ce qui est utile pour l'IA
MEMOIRE_PARTAGEE = ("MAX+", "RTX Spark")

# Note donnée quand le site n'indique pas l'information : ni bonus, ni pénalité
NEUTRE = 0.5

# Pour le poids et la batterie, on reste prudent : un PC dont on ne sait rien
# ne doit pas passer devant un PC correct et bien renseigné
PRUDENT = 0.3


def echelle(valeur, pire, meilleur, inconnu=NEUTRE):
    """Place une valeur entre 0 (pire) et 1 (meilleur). Marche aussi à l'envers, pour le poids."""

    if valeur is None:
        return inconnu
    return max(0, min(1, (valeur - pire) / (meilleur - pire)))


def noter_processeur(processeur):
    for nom, note in AUTRES_PROCESSEURS.items():
        if nom in processeur:
            return note

    return GAMMES.get(processeur[-1], NEUTRE)


def noter_carte(specs):
    if not specs["gpu_dediee"]:
        return 0
    return CARTES.get(specs["gpu"].replace("NVIDIA GeForce ", "").upper(), NEUTRE)


def noter_memoire_graphique(specs):
    if any(puce in specs["processeur"] for puce in MEMOIRE_PARTAGEE):
        # On suppose que la moitié de la RAM peut servir à la partie graphique
        memoire = specs["ram_go"] / 2
    elif specs["gpu_dediee"]:
        memoire = specs["gpu_memoire_go"]
    else:
        return 0

    # Avoir une carte adaptée compte déjà pour 0.4, le reste dépend de sa mémoire
    return 0.4 + 0.6 * echelle(memoire, 0, 24)


def noter_couleur(couleur):
    """Choix simple : une couleur originale vaut plus que le noir ou le gris."""

    if not couleur:
        return NEUTRE
    if "Noir" in couleur:
        return 0.2
    if "Gris" in couleur:
        return 0.4
    return 1


def largeur(resolution):
    """'1920 x 1200 pixels' devient 1920"""

    nombre = re.match(r"\d+", resolution or "")
    return int(nombre.group()) if nombre else None


def calculer_notes(pc, budget):
    """Note chaque critère entre 0 et 1."""

    s = pc["specs"]

    return {
        "poids": echelle(s["poids_kg"], 2.2, 1, PRUDENT),
        "batterie": echelle(s["batterie_wh"], 35, 80, PRUDENT),
        "processeur": noter_processeur(s["processeur"]),
        "ram": echelle(s["ram_go"], 4, 32),
        "stockage": echelle(s["stockage_go"], 128, 1000),
        "prix": 1 - pc["prix"] / budget,
        "carte graphique": noter_carte(s),
        "mémoire graphique": noter_memoire_graphique(s),
        "fluidité": echelle(s["ecran_hz"], 60, 165),
        "couleur": noter_couleur(s["couleur"]),
        "résolution": echelle(largeur(s["resolution"]), 1366, 2880),
    }


def expliquer(pc, notes, usage):
    """Donne les trois points forts qui comptent le plus pour cet usage."""

    s = pc["specs"]
    phrases = {
        "poids": f"léger ({s['poids_kg']} kg)",
        "batterie": f"grande batterie ({s['batterie_wh'] or 0:g} Wh)",
        "processeur": f"processeur {s['processeur']}",
        "ram": f"{s['ram_go']} Go de RAM",
        "stockage": f"{s['stockage_go']} Go de stockage",
        "prix": "prix bien en dessous du budget",
        "carte graphique": f"carte graphique {s['gpu']}",
        "mémoire graphique": (
            f"{s['gpu_memoire_go']} Go de mémoire graphique"
            if s["gpu_dediee"]
            else "RAM partagée avec la partie graphique"
        ),
        "fluidité": f"écran fluide ({s['ecran_hz'] or 0:g} Hz)",
        "couleur": f"couleur {(s['couleur'] or '').lower()}",
        "résolution": "écran très précis",
    }

    poids = POIDS[usage]
    forts = [critere for critere in poids if notes[critere] > NEUTRE]
    forts.sort(key=lambda critere: poids[critere] * notes[critere], reverse=True)
    return [phrases[critere] for critere in forts[:3]]


def signaler(pc, usage):
    """Prévient de ce qu'il faut vérifier avant d'acheter."""

    specs = pc["specs"]
    alertes = []
    if usage == "IA" and noter_memoire_graphique(specs) == 0:
        alertes.append("pas de carte graphique adaptée, convient seulement pour débuter en IA")
    if "Surface Pro" in pc["nom"]:
        alertes.append("tablette, le clavier peut être vendu à part")
    if specs["poids_kg"] is None:
        alertes.append("poids non indiqué")
    if specs["batterie_wh"] is None:
        alertes.append("batterie non indiquée")
    if specs["systeme"] is None:
        alertes.append("système non indiqué")
    elif "Windows" not in specs["systeme"] and "macOS" not in specs["systeme"]:
        alertes.append(f"livré sans Windows ({specs['systeme']})")
    return alertes


def respecte_criteres(pc, usage, budget, ram_min, stockage_min, poids_max):
    s = pc["specs"]

    if not (s["ram_go"] and s["stockage_go"] and s["processeur"]):
        return False
    if pc["prix"] > budget or s["ram_go"] < ram_min or s["stockage_go"] < stockage_min:
        return False
    if poids_max and (s["poids_kg"] is None or s["poids_kg"] > poids_max):
        return False

    # Sans carte graphique dédiée, on ne conseille pas un PC pour jouer
    return usage != "Gaming" or s["gpu_dediee"]


def recommander(portables, usage, budget, ram_min=0, stockage_min=0, poids_max=None, nombre=5):
    """Renvoie les meilleurs PC, du mieux noté au moins bien noté."""

    resultats = []

    for pc in portables:
        if not respecte_criteres(pc, usage, budget, ram_min, stockage_min, poids_max):
            continue

        notes = calculer_notes(pc, budget)
        total = sum(notes[critere] * poids for critere, poids in POIDS[usage].items())

        resultats.append({
            **pc,
            "note": round(total),
            "raisons": expliquer(pc, notes, usage),
            "alertes": signaler(pc, usage),
        })

    # À note égale, le moins cher passe devant
    resultats.sort(key=lambda pc: (-pc["note"], pc["prix"]))
    return resultats[:nombre]
