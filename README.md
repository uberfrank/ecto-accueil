# ECTO — Guides et politiques

Site web statique (HTML + CSS, aucune dépendance de build) présentant les documents d'ECTO :

| Page | Source |
| --- | --- |
| `index.html` | Page de liens (style « linktree ») vers les outils d'ECTO |
| `documentation.html` | Accueil de la documentation |
| `guide-accueil.html` | Guide de l'accueil – v2.2 |
| `credits-benevolat.html` | Crédits bénévolat |
| `devenir-membre.html` | Devenir membre (ébauche) |
| `location-residents.html` | Politique de location pour les résidents (ébauche) |
| `evenements-communautaires.html` | Politique d'événements communautaires – Été 2026 |
| `evenement-photos.html` | Galerie photo, avec vues 360° interactives (Pannellum) |

Styles partagés : `assets/style.css`. Logo : `assets/logo-ecto.jpg`.

## Identité visuelle

Reprise de www.ecto.coop :

- Polices : **Sora** (Google Fonts) pour le texte, **Super Sunkissed** (`assets/fonts/`) pour les titres.
  Super Sunkissed est une police commerciale utilisée sous la licence d'ECTO.
- Couleurs (variables `--ecto-*` en haut de `assets/style.css`) :
  bleu `#0000a3`, bleu clair `#3185fc`, corail `#ff755c`, menthe `#cbf3d2`,
  sarcelle `#155b5a`, encre `#0f2424`, crème `#f7f2f2`.

## Voir le site

Ouvrir `index.html` dans un navigateur, ou servir le dossier localement :

```bash
python3 -m http.server 8000
```

## Publier

Le site fonctionne tel quel sur n'importe quel hébergement statique (GitHub Pages, Netlify, etc.).
Pour GitHub Pages : *Settings → Pages → Deploy from a branch*, choisir la branche et le dossier racine.

## Modifier le contenu

Chaque page est un fichier HTML autonome. Le menu de navigation est répété dans chaque page :
si vous ajoutez une page, ajoutez aussi son lien dans le `<nav>` de toutes les autres.


## Galerie photo

Les photos affichées sont dans `assets/photos/` (versions web + vignettes) et listées dans `assets/photos/photos.js`.

Pour ajouter ou remplacer des photos :

1. Mettre les originaux dans `photos-originales/` (ce dossier n'est pas versionné).
2. Lancer `python3 tools/preparer-photos.py` (nécessite Pillow).

Le script détecte les photos 360° (format 2:1 ou métadonnées panoramiques) ; ajouter `-360` ou `-plat` à la fin d'un nom de fichier force le type.
Les légendes se modifient dans `assets/photos/photos.js` (champ `legende`) et sont conservées lors d'un nouveau passage du script.
