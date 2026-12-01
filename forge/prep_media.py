#!/usr/bin/env python3
"""FORGE série 1 : prépare les visuels de la banque (programme-forge/visuels) pour les reels.

Vidéo -> banque/forge/<clé>.mp4 : pixels carrés, recadrée 1080x1920 (couverture, décalage horizontal X), 30 i/s,
désaturée (FORGE : noir, crème, bronze ; aucune dominante orange), 12 s au plus à partir de SS, sans son.
Photo -> banque/forge/<clé>.jpg : désaturée, 2000 px au plus sur le grand côté.
Usage : python3 forge/prep_media.py [clé ...]   (toutes par défaut ; une sortie déjà faite n'est pas refaite)"""
import os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK = os.environ.get("FORGE_BANK", "/home/user/programme-forge/visuels")
VID, IMG = os.path.join(BANK, "banque image vidéo"), os.path.join(BANK, "banque image fixe")
OUT = os.path.join(ROOT, "banque", "forge")

# clé: (fichier, début en s, décalage horizontal 0..1, pré-filtre)   -- vidéos
V = {
    "aerien-rangees": ("Aerial-Birds-Eye-View-Of-Organized-Rows-Of-Parked", 2, .5, ""),
    "aerien-parking": ("Aerial-View-Of-A-Car-Parking-Lot", 4, .5, ""),
    "horloge": ("Animated-3D-Analog-Clock-With-Rapidly-Spinning-Han", 0, .5, ""),
    "calendrier": ("Animated-Calendar-Icon-With-Flipping-Dates", 0, .5, ""),
    "meca-cles": ("Auto-Mechanic-Hands-Keys-To-Customer-In-Shop", 0, .5, ""),
    "showroom": ("Automobiles-Displayed-In-Automobile-Showroom", 3, .5, ""),
    "coffre": ("Car-Back-Door-Being-Opened-And-Closed", 0, .5, ""),
    "cles-poignee": ("Car-Dealership-Keys-Exchanged-Handshake-Success", 0, .5, ""),
    "lavage": ("Car-Getting-Power-Washed-In-An-Indoor-Location", 0, .5, ""),
    "tableau-nuit": ("Car-Interior-Dashboard-Red-Light-Display-At-Night", 0, .5, ""),
    "bache": ("Car-Under-Silver-Tarp-In-Suburban-Setting", 0, .5, ""),
    "rue-garees": ("Cars-Parked-On-Urban-City-Street", 3, .5, ""),
    "phares-reveal": ("Cinematic-Silhouette-Car-Headlight-Reveal-In-Verti", 8, .5, "crop=iw:ih*0.78:0:0,"),
    "tel-bureau": ("Close-Up-Of-A-Black-Smartphone-On-A-White-Office-D", 0, .5, ""),
    "calculatrice": ("Close-Up-Of-A-Calculator-Being-Used", 2, .5, ""),
    "canne-peche": ("Close-Up-Of-A-Fishing-Rod-On-A-Sunny-Beach", 0, .5, ""),
    "triangle": ("Close-Up-Of-A-Red-Warning-Triangle-On-A-Rural-Road", 0, .5, ""),
    "clavier": ("Close-Up-Of-Fingers-Typing-On-A-Backlit-Laptop-Key", 4, .5, ""),
    "pages": ("Close-Up-Of-Hands-Flipping-Through-Pages-Of-An-Ope", 0, .5, ""),
    "cle-main": ("Close-Up-Of-Hands-With-A-Car-Key-Fob", 0, .5, ""),
    "fumee": ("Close-Up-Of-White-Smoke-Billowing-From-An-Overheat", 10, .5, ""),
    "appel-refuse": ("Declining-A-Scam-Call-On-Mobile-Phone", 0, .5, ""),
    "etoiles": ("Five-Star-Customer-Rating-Digital-Animation", 4, .5, ""),
    "jours": ("Flat-Design-Calendar-Animation-Counting-Days-From", 2, .5, ""),
    "marteau": ("Gavel-Being-Struck-In-A-Courtroom-Setting", 0, .5, ""),
    "surligneur": ("Hand-Highlights-Text-With-Yellow-Marker-Close-Up", 0, .5, ""),
    "tampon": ("Hand-Presses-Black-Office-Stamp-On-Desk-Surface", 0, .5, ""),
    "levier": ("Hand-Shifting-Gear-Stick-In-Car-Interior", 2, .5, ""),
    "signature": ("Hand-Signing-Documents-In-Office-Business-Agreeme", 0, .5, ""),
    "echange-cles": ("Hands-Exchanging-Car-Keys-Close-Up", 0, .5, ""),
    "parking-haut": ("High-Angle-View-Of-A-Busy-Urban-Parking-Lot-With-M", 0, .5, ""),
    "sablier": ("Hourglass-With-Black-Sand-Filling-Bottom-Chamber", 6, .5, ""),
    "remise-cles": ("Key-Handover-And-Firm-Handshake-After-A-Successful", 0, .5, ""),
    "achat-concession": ("Man-Buying-A-Car-At-A-Dealership", 2, .5, ""),
    "dessous": ("Man-Inspecting-Car-Undercarriage-With-Light-In-Gar", 2, .5, ""),
    "photo-tel": ("Man-Taking-Photo-Of-Red-Car-On-Smartphone-In-Showr", 0, .5, ""),
    "parc-marche": ("Man-With-Curly-Grey-Hair-Walking-Through-An-Outdoo", 0, .5, ""),
    "aile": ("Man-Working-On-Car-Fender-In-Auto-Shop", 0, .5, ""),
    "epaisseur": ("Measuring-Car-Paint-Thickness-In-Auto-Body-Shop", 2, .55, ""),
    "meca-discute": ("Mechanic-And-Man-Discuss-Car-Repairs-In-Auto-Shop", 0, .5, ""),
    "disque": ("Mechanic-Changing-Car-Brake-Disc-In-Garage", 0, .5, ""),
    "diagnostic": ("Mechanic-Using-Diagnostic-Computer-In-Car-Repair-S", 0, .5, ""),
    "paiement": ("Mobile-Payment-App-Transaction-Using-Pos-Terminal", 0, .5, ""),
    "facade-nuit": ("Modern-Building-Exterior-At-Night", 0, .5, ""),
    "train-autos": ("New-Cars-Transported-By-Rail-In-Winter", 0, .5, ""),
    "dossiers": ("Organized-Hanging-File-Folders-On-Office-Storage-S", 0, .5, ""),
    "pecheurs": ("People-Fishing-Silhouetted-On-Pier-At-Sunset", 2, .5, ""),
    "phares-muscle": ("Powerful-Dark-Muscle-Car-With-Flashing-Headlights", 2, .5, ""),
    "homme-tel": ("Professional-Businessman-In-A-Suit-Talking-On-A-Sm", 0, .5, ""),
    "route-nuit": ("Road-With-Illuminated-Street-Lights-At-Night", 0, .5, ""),
    "piston": ("Rotating-Used-Metallic-Car-Engine-Piston-On-White", 4, .5, ""),
    "contrat": ("Signing-A-Contract-On-A-Clipboard", 0, .5, ""),
    "photographe": ("Silhouette-Of-Photographer-Taking-Pictures-At-Suns", 0, .5, ""),
    "jante": ("Sleek-Modern-Car-Wheel-Rotating-Seamlessly", 0, .5, ""),
    "tunnel": ("Sports-Car-Speeding-Through-Dark-Illuminated-Tunne", 0, .5, ""),
    "demarrage": ("Starting-Car-Engine-With-Push-Button-Technology", 0, .5, ""),
    "poignee-mains": ("Two-Professional-Businessmen-Shaking-Hands-Outside", 2, .5, ""),
    "loupe": ("Vertical-Close-Up-Of-Vintage-Magnifying-Glass-And", 6, .5, ""),
    "graphique": ("Vertical-Financial-Bar-Chart-With-Descending-Marke", 0, .5, ""),
    "hesite": ("Woman-Looking-At-Blue-Car-In-Dealership", 6, .5, ""),
    "prend-cles": ("Woman-Picks-Up-Car-Keys-From-Table", 0, .5, ""),
    "photo-rouge": ("Woman-Taking-Photo-Of-Red-Car-At-Dealership", 0, .5, ""),
    "depanneuse": ("Wrecked-Car-Awaiting-Transport-On-Tow-Truck", 0, .5, ""),
    "annonces-tel": ("Young-Adult-Using-Smartphone-At-Car-Dealership", 0, .5, ""),
}
# clé: fichier   -- photos
P = {
    "jante-frein": "abstract-close-up-of-automotive-wheel-and-brake-di",
    "portiere": "automotive-elegance-sleek-car-door-in-shadowy-lig",
    "cuir": "black-leather-texture-with-white-stitching-close-u",
    "etrier": "black-wheel-and-yellow-brake-caliper-close-up",
    "etiquette": "blank-brown-tag-with-string-on-black-background",
    "pieces": "bolts-nuts-and-fasteners-in-a-metal-tray",
    "calc-voiture": "car-finance-concept-with-toy-car-and-calculator",
    "phare-sombre": "car-headlight-in-dark-automotive-setting",
    "console": "car-interior-console-with-shifter-and-controls",
    "cle-lunettes": "car-key-glasses-and-book-on-desk",
    "cle-gris": "car-key-in-hand-on-a-gray-background",
    "pont": "car-repair-lift-in-auto-garage-for-maintenance",
    "pont-nuit": "city-bridge-with-lights-and-car-trails-at-night",
    "boite-ouverte": "close-up-of-car-parts-on-work-surface",
    "phare-noir": "close-up-of-dark-car-headlight-design",
    "phare-led": "close-up-of-elegant-car-headlight-design",
    "deux-cles": "close-up-of-two-car-keys-on-wood-surface",
    "cadenas": "combination-padlock-on-dark-grey-stone-surface",
    "parking-sombre": "dimly-lit-indoor-parking-structure-with-vehicle",
    "reservoir": "empty-gas-tank-glowing-in-dashboard-light",
    "voiture-grise": "grey-car-inside-modern-architecture",
    "cle-main": "hand-holding-a-modern-car-key-fob",
    "cle-roue": "hands-holding-modern-car-key-near-vehicle-wheel",
    "postits": "ideas-and-planning-with-sticky-notes-on-wall",
    "compteurs": "illuminated-car-dashboard-close-up-in-the-dark",
    "compteur-nuit": "illuminated-car-dashboard-display-at-night",
    "habitacle": "interior-view-of-a-modern-car-from-the-back-seat",
    "portable-lampe": "laptop-and-desk-lamp-on-a-dark-wood-surface",
    "tampon-doc": "legal-agreement-stamped-by-hand-on-office-desk",
    "turbo": "mechanic-holding-shiny-new-turbocharger-in-white-g",
    "vendeur-feux": "meeting-with-car-salesman-before-buying-new-car",
    "start": "modern-car-engine-start-stop-button-detail",
    "cle-console": "modern-car-key-fob-on-center-console",
    "stylo": "pen-on-paper-at-bright-desk-in-office",
    "tel-noir": "phone-charging-on-a-dark-textured-surface",
    "calc-docs": "professional-accountant-working-on-tax-documents-a",
    "camera-toit": "professional-video-camera-mounted-on-car-roof",
    "carrosserie": "protective-film-installation-on-a-shiny-red-car",
    "jauge": "quality-control-inspection-using-digital-measuring",
    "volant": "shiny-car-interior-with-luxury-steering-wheel",
    "silhouette-garage": "silhouette-of-car-in-dark-parking-garage",
    "molette": "sleek-car-console-with-radio-controls",
    "compteur": "speedometer-close-up-automotive-technology-and-co",
    "balance": "vintage-bronze-justice-scales-on-a-dark-black-back",
    "volant-chrome": "vintage-car-steering-wheel-chrome-and-black-detail",
    "roue": "wheel-detail-close-up-automotive-engineering",
    "bureau-tel": "workspace-with-laptop-smartphone-and-notepad",
    "bache-showroom": "young-child-unveiling-car-in-bright-showroom",
    "moteur-rue": "young-man-inspecting-car-engine-on-the-street",
}


def find(folder, prefix):
    for f in sorted(os.listdir(folder)):
        if f.lower().startswith(prefix.lower()):
            return os.path.join(folder, f)
    raise SystemExit(f"prep_media: aucun fichier pour « {prefix} » dans {folder}")


def video(key):
    name, ss, x, pre = V[key]
    dst = os.path.join(OUT, key + ".mp4")
    if os.path.exists(dst):
        return
    vf = (f"{pre}scale=iw*sar:ih,setsar=1,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,"
          f"crop=1080:1920:(iw-1080)*{x}:(ih-1920)/2,eq=saturation=0.28:contrast=1.07:brightness=-0.02,fps=30,format=yuv420p")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(ss), "-i", find(VID, name), "-t", "12", "-an",
                    "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-movflags", "+faststart", dst], check=True)


def photo(key):
    dst = os.path.join(OUT, key + ".jpg")
    if os.path.exists(dst):
        return
    subprocess.run(["convert", find(IMG, P[key]) + "[0]", "-auto-orient", "-resize", "2000x2000>", "-modulate", "100,28",
                    "-strip", "-quality", "86", dst], check=True)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    keys = sys.argv[1:] or list(V) + list(P)
    for k in keys:
        (video if k in V else photo)(k)
        print("ok", k)
