# Plombi Express

Site statique multipage de plomberie pour le Gard (SOS RENOV, même entreprise que Teddy-ets).

Structure :

- `/` accueil : bandeau des assureurs, prestations, confiance, étapes, entreprise, chantiers, secteurs, questions, formulaire
- `/prestations/` et les 7 services (`/recherche-de-fuite/`, `/debouchage-canalisation/`, `/chauffe-eau/`,
  `/installation-sanitaire/`, `/degat-des-eaux/`, `/renovation-salle-de-bain/`, `/assainissement/`)
- `/urgence-plombier/`, `/notre-entreprise/`, `/realisations/`, `/faq/`, `/contact/`
- `/zones-intervention/` (recherche de commune, 6 secteurs) et `/plombier/<commune>/` (350 communes)
- pages légales, `sitemap.xml`, `robots.txt`, données structurées (Plumber, BreadcrumbList, FAQPage, Service)

Générer le site :

```bash
python3 tools/build.py
```

Reprendre les textes du site Teddy-ets (après une mise à jour là-bas) :

```bash
python3 tools/extract_teddy.py /chemin/vers/gardteddyets
python3 tools/build.py
```

- `data/communes-gard.json` : les communes (geo.api.gouv.fr).
- `data/services-teddy.json`, `data/pages-teddy.json` : textes des prestations, de l'accueil, de l'entreprise, de l'urgence et de la FAQ.
- `tools/build.py` : gabarits, secteurs, navigation.
- `assets/` : système de design (design-taste-frontend), photos, `img/assurances/` (logos), `img/chantiers/` (avant / après).
