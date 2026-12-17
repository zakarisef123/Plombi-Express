# Plombi Express

Site statique multipage de plomberie pour le Gard : accueil, urgence, prestations, 7 pages de services,
zones d'intervention, une page par commune (`/plombier/<commune>/`, 350 communes), réalisations, FAQ, contact.

Générer le site :

```bash
python3 tools/build.py
```

- `data/communes-gard.json` : les communes (geo.api.gouv.fr).
- `tools/build.py` : textes, prestations, secteurs et gabarits.
- `assets/` : système de design (design-taste-frontend) et photos.

À compléter par le client : téléphone, horaires réels, adresse, domaine (sitemap.xml, robots.txt, canonical),
adresse du formulaire, photos de vrais chantiers.
