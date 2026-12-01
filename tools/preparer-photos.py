#!/usr/bin/env python3
"""Prépare les photos de la galerie pour le web.

Usage :
    python3 tools/preparer-photos.py [DOSSIER_ORIGINAUX] [DOSSIER_SORTIE]

Par défaut : lit `photos-originales/` et écrit dans `assets/photos/`.

Pour chaque photo (.jpg/.jpeg/.png), le script :
  - détecte si c'est une photo 360° (métadonnées XMP GPano ou ratio 2:1) ;
  - écrit une version web (2000 px pour une photo normale, 4096 px de large
    pour une 360°, la limite sûre des navigateurs mobiles) et une vignette ;
  - régénère `photos.js`, la liste lue par `evenement-photos.html`.

L'ordre de la galerie est celui de `photos.js` (modifiable à la main) ; les
nouvelles photos sont ajoutées à la fin, par ordre alphabétique. Pour retirer
une photo, supprimez son original et relancez le script. Pour forcer
le type d'une photo, ajoutez « -360 » ou « -plat » à la fin de son nom.
Les légendes déjà saisies dans `photos.js` sont conservées.
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

from PIL import Image, ImageOps

RACINE = Path(__file__).resolve().parent.parent
SOURCE = Path(sys.argv[1]) if len(sys.argv) > 1 else RACINE / "photos-originales"
SORTIE = Path(sys.argv[2]) if len(sys.argv) > 2 else RACINE / "assets" / "photos"

TAILLE_PLAT = 2000
LARGEUR_360 = 4096
TAILLE_VIGNETTE = 800
QUALITE = 80


def slug(nom):
    nom = unicodedata.normalize("NFKD", nom).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", nom.lower()).strip("-")


def est_360(chemin, image):
    base = chemin.stem.lower()
    if base.endswith("-360"):
        return True
    if base.endswith("-plat"):
        return False
    xmp = image.info.get("xmp") or b""
    if isinstance(xmp, str):
        xmp = xmp.encode()
    if b"equirectangular" in xmp.lower():
        return True
    w, h = image.size
    return h > 0 and abs(w / h - 2) < 0.05


def enregistrer(image, chemin, taille_max):
    copie = image.copy()
    copie.thumbnail((taille_max, taille_max), Image.LANCZOS)
    copie.save(chemin, "JPEG", quality=QUALITE, optimize=True, progressive=True)
    return copie.size


def main():
    if not SOURCE.is_dir():
        sys.exit(f"Dossier introuvable : {SOURCE}")
    SORTIE.mkdir(parents=True, exist_ok=True)

    legendes = {}
    manifeste = SORTIE / "photos.js"
    if manifeste.exists():
        texte = manifeste.read_text(encoding="utf-8")
        donnees = json.loads(texte[texte.index("["): texte.rindex("]") + 1])
        legendes = {p["id"]: p.get("legende", "") for p in donnees}
    ordre = {identifiant: i for i, identifiant in enumerate(legendes)}

    def identifiant_de(chemin):
        return slug(re.sub(r"-(360|plat)$", "", chemin.stem, flags=re.I))

    # Les photos déjà listées gardent leur place ; les nouvelles vont à la fin.
    fichiers = sorted(
        (p for p in SOURCE.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png"}),
        key=lambda p: (ordre.get(identifiant_de(p), len(ordre)), p.name.lower()),
    )
    photos = []
    for chemin in fichiers:
        with Image.open(chemin) as brute:
            xmp_present = brute.info.get("xmp")
            image = ImageOps.exif_transpose(brute).convert("RGB")
            if xmp_present:
                image.info["xmp"] = xmp_present
        identifiant = identifiant_de(chemin)
        panoramique = est_360(chemin, image)
        nom = f"{identifiant}.jpg"
        if panoramique:
            image_web = image.resize(
                (LARGEUR_360, LARGEUR_360 // 2), Image.LANCZOS
            ) if image.width > LARGEUR_360 else image
            image_web.save(SORTIE / nom, "JPEG", quality=QUALITE, optimize=True, progressive=True)
            largeur, hauteur = image_web.size
        else:
            largeur, hauteur = enregistrer(image, SORTIE / nom, TAILLE_PLAT)
        enregistrer(image, SORTIE / f"{identifiant}-vignette.jpg", TAILLE_VIGNETTE)
        photos.append({
            "id": identifiant,
            "fichier": nom,
            "vignette": f"{identifiant}-vignette.jpg",
            "largeur": largeur,
            "hauteur": hauteur,
            "type": "360" if panoramique else "plat",
            "legende": legendes.get(identifiant, ""),
        })
        print(f"{'360°' if panoramique else 'plat'}  {chemin.name} -> {nom} ({largeur}×{hauteur})")

    gardes = {p["id"] for p in photos}
    for vieux in ordre:
        if vieux not in gardes:
            for f in (SORTIE / f"{vieux}.jpg", SORTIE / f"{vieux}-vignette.jpg"):
                f.unlink(missing_ok=True)

    manifeste.write_text(
        "// Généré par tools/preparer-photos.py — les légendes peuvent être modifiées à la main.\n"
        "window.ECTO_PHOTOS = "
        + json.dumps(photos, ensure_ascii=False, indent=2)
        + ";\n",
        encoding="utf-8",
    )
    print(f"\n{len(photos)} photos, dont {sum(p['type'] == '360' for p in photos)} en 360°.")


if __name__ == "__main__":
    main()
