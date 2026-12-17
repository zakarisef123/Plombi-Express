#!/usr/bin/env python3
"""Génère le site Plombi Express (multipage) : accueil, urgence, prestations, 7 services,
zones d'intervention, une page par commune du Gard, réalisations, FAQ, contact, pages légales.

    python3 tools/build.py

Les données des communes viennent de geo.api.gouv.fr (data/communes-gard.json).
Les faits que le client n'a pas encore confirmés portent data-assumed (horaires, devis écrit).
"""
import json, math, os, html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
E = html.escape
YEAR = 2026
BRAND = "Plombi Express"
MAIN = "Demander une intervention"
MAIN_HREF = "/contact/#demande"
HOURS = "7 jours sur 7"
PHONE = "07 54 86 49 39"
TEL = "tel:+33754864939"
STREET = "Rue Canteduc, Nîmes"   # rue et ville seulement ; l’adresse complète est dans les mentions légales
ARROW = '<svg class="m-arrow" viewBox="0 0 12 12" aria-hidden="true"><path class="m-arrow__stem" d="M1 6h8"/><path class="m-arrow__head" d="M4.5 2.5 8 6l-3.5 3.5"/></svg>'

# ---------------------------------------------------------------- données
COMMUNES = json.load(open(ROOT / "data/communes-gard.json"))
BY_SLUG = {c["slug"]: c for c in COMMUNES}

SECTEURS = [
    {"id": "nimes", "nom": "Nîmes et son agglomération", "court": "Nîmes", "hubs": ["nimes"]},
    {"id": "ales", "nom": "Alès et les Cévennes", "court": "Alès", "hubs": ["ales", "le-vigan"]},
    {"id": "uzes", "nom": "Uzès et le Pont du Gard", "court": "Uzès", "hubs": ["uzes", "remoulins"]},
    {"id": "bagnols", "nom": "Bagnols-sur-Cèze et le Gard rhodanien", "court": "Bagnols-sur-Cèze", "hubs": ["bagnols-sur-ceze", "pont-saint-esprit", "villeneuve-les-avignon"]},
    {"id": "camargue", "nom": "Beaucaire, Vauvert et la Camargue gardoise", "court": "Beaucaire", "hubs": ["beaucaire", "vauvert", "aigues-mortes"]},
    {"id": "sommieres", "nom": "Sommières, la Vaunage et le Vidourle", "court": "Sommières", "hubs": ["sommieres", "quissac"]},
]

def km(a, b):
    la1, la2 = math.radians(a["lat"]), math.radians(b["lat"])
    dla, dlo = la2 - la1, math.radians(b["lon"] - a["lon"])
    h = math.sin(dla / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin(dlo / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))

for c in COMMUNES:
    best = min(((km(c, BY_SLUG[h]), s) for s in SECTEURS for h in s["hubs"]), key=lambda t: t[0])
    c["secteur"] = best[1]
for c in COMMUNES:
    c["voisines"] = sorted((o for o in COMMUNES if o is not c), key=lambda o: km(c, o))[:10]

def de(nom):
    """« de Nîmes », « d’Alès », « du Grau-du-Roi », « des Angles »."""
    if nom.startswith("Le "): return "du " + nom[3:]
    if nom.startswith("Les "): return "des " + nom[4:]
    if nom[0].upper() in "AEIOUYHÉÈÊÂÎÔÛ": return "d’" + nom
    return "de " + nom

def article(nom):
    """« à Nîmes », « au Grau-du-Roi », « aux Angles », « à La Calmette »."""
    if nom.startswith("Le "): return "au " + nom[3:]
    if nom.startswith("Les "): return "aux " + nom[4:]
    return "à " + nom

# ---------------------------------------------------------------- photos
PH = {
    "hero": ("hero.jpg", "Un plombier remplace le siphon en PVC sous un évier"),
    "cles": ("cles.jpg", "Des pinces et des clés à molette rangées dans une sacoche de plombier"),
    "fuite": ("fuite.jpg", "De l’eau jaillit d’un robinet de cuisine"),
    "tuyaux": ("tuyaux.jpg", "Canalisations et vannes grises fixées sur un mur de briques"),
    "devis": ("devis.jpg", "Deux personnes signent un document sur une table"),
    "robinet": ("robinet-bain.jpg", "Robinet chromé neuf au-dessus d’une baignoire"),
    "sdb-sombre": ("sdb-sombre.jpg", "Salle de bains aux murs gris foncé avec baignoire îlot blanche et meuble vasque noir"),
    "sdb-grise": ("sdb-grise.jpg", "Salle de bains grise avec baignoire, meuble en bois clair et miroir rond éclairé"),
    "sdb-bois": ("sdb-bois.jpg", "Salle de bains claire avec baignoire encastrée, WC suspendu et lambris en bois"),
    "sdb-blanche": ("sdb-blanche.jpg", "Salle de bains blanche avec baignoire îlot et vasque posée"),
    "sdb-vasque": ("sdb-vasque.jpg", "Salle de bains avec douche vitrée, double vasque et miroir en bois"),
}

def img(key, cls="frame__img", lazy=True, extra=""):
    f, alt = PH[key]
    return (f'<img class="{cls}" src="/assets/img/{f}" alt="{E(alt)}"'
            f'{" loading=\"lazy\"" if lazy else " fetchpriority=\"high\""} data-source="library" data-subject="{E(alt)}"{extra}>')

# ---------------------------------------------------------------- prestations
SERVICES = [
    {"slug": "recherche-de-fuite", "nom": "Recherche et réparation de fuite", "photo": "fuite",
     "ligne": "Robinet, raccord, flexible ou canalisation encastrée dans le mur.",
     "h1": "Recherche et réparation de fuite dans le Gard",
     "lead": "Compteur qui tourne robinets fermés, tache au plafond, facture d’eau en hausse : nous cherchons l’origine de la fuite avant d’ouvrir quoi que ce soit.",
     "signes": [("Le compteur tourne", "Tous les robinets sont fermés et les chiffres avancent encore."),
                ("Une tache s’étend", "Au plafond, au pied d’un mur ou sous un meuble de cuisine."),
                ("La facture augmente", "Sans changement d’habitude dans le logement."),
                ("Le sol reste humide", "Autour du WC, de la douche ou du chauffe-eau.")],
     "faq": [("Comment savoir si j’ai une fuite cachée ?", "Fermez tous les robinets et relevez le compteur. S’il a bougé une heure plus tard, l’eau s’échappe quelque part."),
             ("Faut-il casser le mur pour trouver la fuite ?", "Pas d’abord. Nous testons chaque partie du réseau pour réduire la zone, puis n’ouvrons qu’à l’endroit de la fuite.")]},
    {"slug": "debouchage-canalisation", "nom": "Débouchage de WC et canalisations", "photo": "hero",
     "ligne": "Évier, douche, baignoire ou WC, au furet ou au déboucheur à pression.",
     "h1": "Débouchage de WC et canalisations dans le Gard",
     "lead": "Évier qui ne se vide plus, WC qui remonte, odeurs dans la salle de bains : nous débouchons au furet, sans verser de produit qui ronge les tuyaux.",
     "signes": [("L’eau s’écoule lentement", "Dans l’évier, la douche ou le lavabo."),
                ("Des glouglous", "Quand vous videz l’évier ou tirez la chasse."),
                ("Le WC remonte", "L’eau monte dans la cuvette au lieu de descendre."),
                ("Des odeurs d’égout", "Qui reviennent par les siphons.")],
     "faq": [("Puis-je utiliser un produit déboucheur ?", "Mieux vaut éviter : les produits à la soude abîment les joints et les tuyaux en PVC, et ne dissolvent pas un bouchon de lingettes."),
             ("Que faire si le WC déborde ?", "Fermez le petit robinet sous le réservoir, ne tirez plus la chasse et épongez le sol.")]},
    {"slug": "chauffe-eau", "nom": "Chauffe-eau et ballon", "photo": "tuyaux",
     "ligne": "Remplacement, détartrage, groupe de sécurité qui coule.",
     "h1": "Réparation et remplacement de chauffe-eau dans le Gard",
     "lead": "Plus d’eau chaude, ballon qui fuit par le bas ou groupe de sécurité qui goutte : nous réparons ce qui peut l’être et remplaçons le reste.",
     "signes": [("Plus d’eau chaude", "Ou une eau tiède qui ne chauffe plus assez."),
                ("Une fuite sous le ballon", "Souvent la cuve ou le groupe de sécurité."),
                ("Des bruits de bouillonnement", "Le signe d’un ballon entartré."),
                ("Une eau rouillée", "Au robinet d’eau chaude seulement.")],
     "faq": [("Le chauffe-eau fuit par le bas, est-ce grave ?", "Souvent la cuve est percée ou le groupe de sécurité est usé. Coupez le courant du ballon et l’arrivée d’eau froide."),
             ("Faut-il détartrer un chauffe-eau ?", "Oui, dans le Gard l’eau est souvent calcaire : un détartrage régulier évite la surconsommation et les pannes de résistance.")]},
    {"slug": "installation-sanitaire", "nom": "Robinetterie et sanitaires", "photo": "robinet",
     "ligne": "Pose de mitigeurs, lavabos, douches et WC suspendus.",
     "h1": "Pose de sanitaires et de robinetterie dans le Gard",
     "lead": "Remplacer un mitigeur, poser un WC suspendu ou une douche à l’italienne : nous raccordons les arrivées et les évacuations, puis testons l’étanchéité.",
     "signes": [("Mitigeur qui goutte", "Remplacement de la cartouche ou du robinet entier."),
                ("WC qui coule en continu", "Mécanisme de chasse à changer."),
                ("Nouveau lavabo ou évier", "Pose, raccordement et joints."),
                ("WC suspendu", "Bâti-support, réservoir encastré et raccordement.")],
     "faq": [("Puis-je fournir mon propre robinet ?", "Oui. Nous vérifions qu’il convient à votre installation avant de le poser."),
             ("Combien de temps pour poser un WC suspendu ?", "La durée dépend du mur et des évacuations : le devis l’indique après la visite.")]},
    {"slug": "degat-des-eaux", "nom": "Dégât des eaux", "photo": "cles",
     "ligne": "Canalisation éclatée ou fuite soudaine : arrêt de l’eau et réparation.",
     "h1": "Dégât des eaux : plombier dans le Gard",
     "lead": "Canalisation éclatée, fuite chez le voisin du dessus, eau qui coule au plafond : nous coupons, trouvons la cause et réparons, avec une facture détaillée pour votre déclaration.",
     "signes": [("Fermez l’eau", "Au robinet d’arrêt général, près du compteur."),
                ("Coupez l’électricité", "Si l’eau approche des prises ou du tableau."),
                ("Prenez des photos", "Des dégâts, avant de déplacer quoi que ce soit."),
                ("Prévenez votre assureur", "Dans les cinq jours ouvrés après la découverte.")],
     "faq": [("L’assurance paie-t-elle la réparation ?", "Cela dépend de votre contrat. Nous remettons une facture détaillée qui indique la cause et la réparation."),
             ("Qui appeler quand la fuite vient du voisin ?", "Prévenez le voisin et le syndic. Nous pouvons chercher la fuite si l’accès à son logement est possible.")]},
    {"slug": "renovation-salle-de-bain", "nom": "Rénovation de salle de bains", "photo": "sdb-grise",
     "ligne": "Arrivées, évacuations et appareils, de la dépose à la mise en eau.",
     "h1": "Rénovation de salle de bains dans le Gard",
     "lead": "Remplacer une baignoire par une douche, déplacer un lavabo, poser un WC suspendu : nous reprenons toute la plomberie de la pièce.",
     "signes": [("Baignoire en douche", "Receveur extra-plat ou douche à l’italienne."),
                ("Double vasque", "Nouvelles arrivées et évacuations."),
                ("WC suspendu", "Bâti-support et réservoir encastré."),
                ("Mise aux normes", "Remplacement des anciennes canalisations.")],
     "faq": [("Faites-vous aussi le carrelage ?", "Nous nous occupons de la plomberie. Le devis précise ce que nous faisons et ce qui revient à un autre artisan."),
             ("Peut-on garder la salle de bains en service ?", "En partie selon le chantier : nous convenons ensemble des jours sans eau avant de commencer.")]},
    {"slug": "assainissement", "nom": "Assainissement et évacuations", "photo": "tuyaux",
     "ligne": "Remontées d’odeurs, regards bouchés, raccordement au tout-à-l’égout.",
     "h1": "Assainissement et évacuations dans le Gard",
     "lead": "Regard qui déborde, odeurs dans le jardin, raccordement au réseau collectif : nous intervenons sur les évacuations jusqu’à la sortie de la maison.",
     "signes": [("Un regard déborde", "Dans la cour ou le jardin."),
                ("Des odeurs à l’extérieur", "Autour de la maison ou de la fosse."),
                ("Plusieurs appareils bouchés", "Le bouchon est sur la canalisation principale."),
                ("Raccordement à l’égout", "Quand la commune crée le réseau collectif.")],
     "faq": [("Videz-vous les fosses septiques ?", "Non, la vidange se fait par un vidangeur agréé. Nous intervenons sur les canalisations et les raccordements."),
             ("Qui paie le raccordement au tout-à-l’égout ?", "La partie privée, de la maison jusqu’à la limite de propriété, revient au propriétaire.")]},
]

FAQ_GEN = [
    ("Faut-il couper l’eau en attendant ?", "Oui, si l’eau coule. Fermez le robinet d’arrêt général, souvent près du compteur ou sous l’évier de la cuisine."),
    ("Que faire si le WC déborde ?", "Fermez le petit robinet sous le réservoir, ne tirez plus la chasse et épongez le sol. Nous venons avec un furet."),
    ("Le chauffe-eau fuit par le bas, est-ce grave ?", "Souvent la cuve est percée ou le groupe de sécurité est usé. Coupez le courant du ballon et l’arrivée d’eau froide."),
    ("Intervenez-vous le week-end ?", f"Oui, {HOURS}, week-ends compris. Appelez le {PHONE}."),
    ("Faut-il être présent pendant les travaux ?", "Au début pour signer le devis, à la fin pour vérifier le travail. Entre les deux, un voisin peut nous ouvrir."),
]

# ---------------------------------------------------------------- gabarit
HEAD_CSS = """
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400..700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/system.css">
<link rel="stylesheet" href="/assets/ui/cards.css">
<link rel="stylesheet" href="/assets/motion/motion.css">
<link rel="stylesheet" href="/assets/layout/layout.css">
<!-- palette plomberie : cuivre des tuyaux (#b4531c, boutons et liens), bleu pétrole de l'eau (#0f2a33, texte et
     bande sombre), gris chromé (#f3f6f7 / #e2eaed, fonds) ; structure d'après design-md-library stripe.md ; typo schibsted -->
<style>
:root {
  --p-bg: #f3f6f7; --p-surface: #e2eaed; --p-ink: #0f2a33; --p-muted: #4a5f67;
  --p-accent: #b4531c; --p-accent-ink: #f3f6f7; --p-action: #b4531c; --p-action-ink: #f3f6f7;
  --p-inv-bg: #0f2a33; --p-inv-surface: #1e363f; --p-inv-ink: #f3f6f7; --p-inv-muted: #95a2a7;
  --p-inv-accent: #f3f6f7; --p-inv-accent-ink: #0f2a33; --p-inv-action: #f3f6f7; --p-inv-action-ink: #0f2a33;
  --font-display: "Schibsted Grotesk", system-ui, sans-serif;
  --font-text: "Schibsted Grotesk", system-ui, sans-serif;
  --display-weight: 400;
  --display-tracking: -0.035em;
  --display-tracking-xl: -0.042em;
  --ly-scale: 0.98;
}
</style>
<script>document.documentElement.classList.add('m-enter');setTimeout(()=>document.documentElement.classList.add('m-enter-done'),700)</script>
<style>
  .form-panel { align-self: start; background: var(--g-alt); border-radius: var(--r-lg); padding: var(--s-8); }
  .links-cols { columns: 3 220px; column-gap: var(--s-5); margin: 0; padding: 0; list-style: none; }
  .links-cols li { break-inside: avoid; padding-block: var(--s-2); border-bottom: 1px solid var(--line); }
  .links-cols a { display: block; min-height: 28px; text-decoration: none; color: var(--ink); }
  .links-cols a:hover { color: var(--action); text-decoration: underline; text-underline-offset: 3px; }
  .rows a.rows__name { color: var(--ink); text-decoration: none; }
  .rows a.rows__name:hover { color: var(--action); text-decoration: underline; text-underline-offset: 3px; }
  main > section.section--auto { height: auto; min-height: 100svh; }
  .crumbs { font-size: var(--t-small); color: var(--muted); margin-bottom: var(--s-4); }
  .crumbs a { color: var(--muted); }
  @media (max-width: 639px) { .form-panel { padding: var(--s-5); }
    .links-cols li { padding-block: 0; } .links-cols a, .rows a.rows__name { display: flex; align-items: center; min-height: 44px; } }
  @media (min-width: 640px) and (max-width: 1279px) { #services { --h: 2; } }
  @media (max-width: 1279px) { .nav__actions > .nav__link { display: none; } }
</style>"""

MOMENT_HEAD = """<script>document.documentElement.classList.add('mo-js');setTimeout(()=>document.documentElement.classList.add('mo-safe'),2500)</script>
<link rel="modulepreload" href="/assets/moments/moments.js">
<link rel="modulepreload" href="/assets/moments/lib.js">
<link rel="modulepreload" href="/assets/moments/photo-chapters/moment.js">"""

def head(title, desc, path, moment=False):
    return f"""<!doctype html>
<html lang="fr" data-type="service" data-radius="soft" data-buttons="block" data-motion>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta property="og:type" content="website">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:image" content="https://plombi-express-gard.netlify.app/share.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="#f3f6f7">
<link rel="canonical" href="https://plombi-express-gard.netlify.app{path}">
<meta name="site-kind" content="other">
<meta name="page-type" content="service">{HEAD_CSS}
{MOMENT_HEAD if moment else ""}
</head>
<body>
"""

NAV_ITEMS = [("/prestations/", "Prestations"), ("/urgence-plombier/", "Urgence"), ("/zones-intervention/", "Zones"),
             ("/faq/", "Questions")]

def nav(current=None):
    items = "\n".join(
        f'      <div class="nav__item"><a class="nav__link" href="{h}"{" aria-current=\"page\"" if h == current else ""}>{w}</a></div>'
        for h, w in NAV_ITEMS)
    return f"""<header class="nav nav--centre">
  <div class="wrap nav__bar">
    <a class="skip-link" href="#top">Aller au contenu</a>
    <a class="nav__logo" href="/"><span class="mark" data-mark="arc" aria-hidden="true"></span>{BRAND}</a>
    <nav class="nav__links" aria-label="Principal">
{items}
    </nav>
    <div class="nav__actions">
      <a class="nav__link" href="{TEL}">{PHONE}</a>
      <a class="btn btn--primary" href="{MAIN_HREF}">{MAIN}</a>
    </div>
    <button class="nav__toggle" type="button" aria-expanded="false" aria-label="Menu">
      <svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M2 5h14M2 13h14" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>
    </button>
  </div>
</header>
"""

def footer(close_h, close_line, photo="sdb-vasque"):
    serv = "".join(f'<li><a href="/{sl}/">{n}</a></li>' for sl, n in [("recherche-de-fuite", "Fuites"), ("debouchage-canalisation", "Débouchage"), ("chauffe-eau", "Chauffe-eau"), ("renovation-salle-de-bain", "Salles de bains"), ("prestations", "Toutes les prestations")])
    sect = "".join(f'<li><a href="/zones-intervention/#{s["id"]}">{E(s["court"])}</a></li>' for s in SECTEURS)
    return f"""<footer class="footer closing" id="contact" style="--hm: 2" aria-labelledby="close-h">
  <div class="wrap">
    <div class="closing__cta close--photo">
      <div class="section-head--split">
        <div><h2 id="close-h">{E(close_h)}</h2><p class="t-lead">{E(close_line)}</p></div>
        <a class="btn btn--primary" href="{MAIN_HREF}">{MAIN}{ARROW}</a>
      </div>
      <div class="close__media">{img(photo, cls="")}</div>
    </div>
    <div class="closing__links">
      <div class="grid">
        <div class="span-3 stack-4">
          <a class="nav__logo" href="/"><span class="mark" data-mark="arc" aria-hidden="true"></span>{BRAND}</a>
          <p class="footer__lede">Plomberie et dépannage dans le Gard.</p>
          <p><a class="link" href="{TEL}">{PHONE}</a></p>
          <address>{STREET}</address>
        </div>
        <div class="span-3 footer__col"><h3>Prestations</h3><ul>{serv}</ul></div>
        <div class="span-3 footer__col"><h3>Secteurs</h3><ul>{sect}</ul></div>
        <div class="span-3 footer__col"><h3>Entreprise</h3><ul><li><a href="/urgence-plombier/">Urgence</a></li><li><a href="/realisations/">Réalisations</a></li><li><a href="/faq/">Questions</a></li><li><a href="/contact/">Contact</a></li></ul></div>
      </div>
      <div class="footer__legal">
        <span>&copy; {YEAR} {BRAND} &nbsp; <a href="/mentions-legales/">Mentions légales</a> &nbsp; <a href="/confidentialite/">Confidentialité</a></span>
        <div class="socials"></div>
        <a class="credits" href="/credits/">Photographies via Unsplash</a>
      </div>
    </div>
  </div>
</footer>
<nav class="actionbar" aria-label="Actions rapides">
  <a class="btn btn--secondary" href="{TEL}">Appeler</a>
  <a class="btn btn--primary" href="{MAIN_HREF}">Intervention</a>
</nav>
<script type="module" src="/assets/system.js"></script>
<script type="module" src="/assets/motion/motion.js"></script>
<script type="module" src="/assets/layout/layout.js"></script>
</body>
</html>
"""

def hero(h1, lead, photo, float_title, crumbs="", second=(f"Appeler le {PHONE}", TEL)):
    return f"""  <section class="hero hero--split" data-enter aria-labelledby="hero-h">
    <div class="wrap"><div class="hero-text grid hero__grid">
      <div class="hero__text span-5">
        {crumbs}<p class="hero__kicker">Dépannage {HOURS} dans tout le Gard</p>
        <h1 id="hero-h"{' style="font-size: clamp(34px, 4.2vw, 60px)"' if len(h1) > 40 else ""}>{E(h1)}</h1>
        <p class="hero__lead">{E(lead)}</p>
        <div class="btn-row">
          <a class="btn btn--primary" href="{MAIN_HREF}">{MAIN}{ARROW}</a>
          <a class="btn btn--secondary" href="{second[1]}">{E(second[0])}</a>
        </div>
      </div>
      <div class="hero__media span-6 start-7">
        {img(photo, cls="", lazy=False, extra=' style="--ly-pos: 55% 50%"')}
        <div class="ly-float">
          <div class="ly-float__row"><span class="ly-live">Avant travaux</span></div>
          <div class="ly-float__title">{E(float_title)}</div>
        </div>
      </div>
    </div></div>
  </section>
"""

def services_section(where="", photo="cles", h2="Prestations de plomberie"):
    rows = "\n".join(
        f'          <li><a class="rows__name" href="/{s["slug"]}/">{E(s["nom"])}</a><p>{E(s["ligne"])}</p></li>'
        for s in SERVICES)
    return f"""  <section class="section" id="services" style="--hm: 2" aria-labelledby="services-h">
    <div class="wrap grid grid--top fill">
      <div class="span-6">
        <div class="section-head">
          <h2 id="services-h">{E(h2)}</h2>
        </div>
        <ul class="rows">
{rows}
        </ul>
      </div>
      <div class="frame frame--photo frame--fill span-6 start-7">
        {img(photo)}
      </div>
    </div>
  </section>
"""

def realisations_section(h2="Salles de bains rénovées dans le Gard"):
    figs = "\n".join(f'        <figure class="frame frame--photo frame--fill span-4">{img(k)}</figure>'
                     for k in ("sdb-sombre", "sdb-grise", "sdb-bois"))
    return f"""  <section class="section ground-inverse" id="realisations" style="--hm: 2" aria-labelledby="realisations-h">
    <div class="wrap">
      <div class="section-head">
        <h2 id="realisations-h">{E(h2)}</h2>
        <p>Nous reprenons toute la plomberie : arrivées d’eau, évacuations, receveur, WC suspendu et robinetterie.</p>
      </div>
      <div class="grid fill">
{figs}
      </div>
    </div>
  </section>
"""

def chapters_section():
    ch = [("fuite", "Vous décrivez la panne", "Par le formulaire, avec une photo si possible. Nous rappelons pour fixer l’heure de passage."),
          ("tuyaux", "Diagnostic sur place", "Le plombier trouve l’origine de la fuite ou du bouchon, puis vous explique ce qu’il faut changer."),
          ("devis", "Devis écrit avant travaux", "Le devis est gratuit et le prix annoncé avant de commencer : vous décidez, puis nous signons."),
          ("robinet", "Réparation et remise en eau", "Raccords, essai d’étanchéité, puis nettoyage. Vous vérifiez avec nous avant la facture.")]
    items = "\n".join(f"""        <li class="mo-ph__ch">
          <figure class="mo-ph__pic">{img(k, cls="", lazy=False)}</figure>
          <h3>{E(t)}</h3>
          <p>{E(p)}</p>
        </li>""" for k, t, p in ch)
    return f"""  <section class="section" id="intervention" data-moment="photo-chapters" aria-labelledby="intervention-h">
    <div class="wrap mo-ph">
      <div class="mo-ph__head"><h2 id="intervention-h">Déroulé d’une intervention de plomberie</h2><p>Quatre étapes, de votre message à la remise en eau.</p></div>
      <ol class="mo-ph__list">
{items}
      </ol>
    </div>
  </section>
"""

def faq_section(items, h2="Questions sur le dépannage", line="Les gestes à faire en attendant notre passage.", sid="questions"):
    qa = "\n".join(f'        <div class="faq__item"><h3>{E(q)}</h3><p>{a if "<span" in a else E(a)}</p></div>' for q, a in items)
    return f"""  <section class="section" id="{sid}" aria-labelledby="{sid}-h">
    <div class="wrap grid grid--top">
      <div class="span-5 section-head">
        <h2 id="{sid}-h">{E(h2)}</h2>
        <p>{E(line)}</p>
      </div>
      <div class="faq span-6 start-7">
{qa}
      </div>
    </div>
  </section>
"""

def form_section(commune="", photo="sdb-blanche", h2="Demande d’intervention"):
    val = f' value="{E(commune)}"' if commune else ""
    return f"""  <section class="section" id="demande" style="--hm: 2" aria-labelledby="demande-h">
    <div class="wrap grid grid--top fill">
      <div class="span-5 stack-6">
        <div class="section-head">
          <h2 id="demande-h">{E(h2)}</h2>
          <p>Dites-nous ce qui se passe et laissez un numéro. Nous rappelons pour fixer l’heure de passage. Pour une urgence, appelez le <a class="link" href="{TEL}">{PHONE}</a>.</p>
        </div>
        <figure class="pl-photo" style="--pl-r: 1.1">{img(photo, cls="")}</figure>
      </div>
      <div class="card form-panel span-6 start-7">
        <form class="form" name="demande" action="/merci/" method="POST" data-netlify="true" netlify-honeypot="bot-field" data-sent="Votre demande d’intervention est envoyée. Nous vous rappelons pour fixer l’heure." novalidate>
          <input type="hidden" name="form-name" value="demande">
          <p hidden><label>Ne pas remplir <input name="bot-field" tabindex="-1" autocomplete="off"></label></p>
          <div class="field"><label for="f-name">Nom</label>
            <input id="f-name" name="nom" type="text" autocomplete="name" required aria-describedby="f-name-err">
            <p class="field__error" id="f-name-err" hidden>Écrivez votre nom.</p></div>
          <div class="field"><label for="f-tel">Téléphone</label>
            <input id="f-tel" name="telephone" type="tel" autocomplete="tel" inputmode="tel" required aria-describedby="f-tel-err">
            <p class="field__error" id="f-tel-err" hidden>Écrivez le numéro où vous rappeler.</p></div>
          <div class="field"><label for="f-email">E-mail</label>
            <input id="f-email" name="email" type="email" autocomplete="email" inputmode="email" required aria-describedby="f-email-err">
            <p class="field__error" id="f-email-err" hidden>Écrivez une adresse e-mail avec un @.</p></div>
          <div class="field"><label for="f-ville">Commune</label>
            <input id="f-ville" name="commune" type="text" autocomplete="address-level2"{val} required aria-describedby="f-ville-err">
            <p class="field__error" id="f-ville-err" hidden>Écrivez la commune du Gard où intervenir.</p></div>
          <div class="field field--full"><label for="f-panne">Ce qui se passe</label>
            <textarea id="f-panne" name="panne" rows="4" required aria-describedby="f-panne-err"></textarea>
            <p class="field__error" id="f-panne-err" hidden>Décrivez la panne en une ou deux phrases.</p></div>
          <div class="btn-row"><button class="btn btn--primary" type="submit">{MAIN}</button></div>
          <p class="form__status" role="status" data-form-status></p>
          <p class="t-small muted">Nous rappelons pour convenir d’un créneau avant de nous déplacer.</p>
        </form>
      </div>
    </div>
  </section>
"""

def zones_teaser():
    links = "".join(f'<li><a href="/zones-intervention/#{s["id"]}">{E(s["nom"])}</a></li>' for s in SECTEURS)
    return f"""  <section class="section ground-surface" id="zones" style="--hm: 2" aria-labelledby="zones-h">
    <div class="wrap grid grid--top fill">
      <div class="span-6">
        <div class="section-head">
          <h2 id="zones-h">Plomberie dans les 350 communes du Gard</h2>
          <p>Six secteurs, de la Camargue gardoise aux Cévennes. Chaque commune a sa page.</p>
        </div>
        <ul class="links-cols" style="columns: 1">{links}</ul>
        <p style="margin-top: var(--s-5)"><a class="link" href="/zones-intervention/">Voir toutes les communes</a></p>
      </div>
      <figure class="pl-photo pl-photo--end span-6 start-7" style="--pl-r: 1.25">{img("sdb-bois", cls="")}</figure>
    </div>
  </section>
"""

def write(path, content):
    p = ROOT / path.strip("/") / "index.html" if not path.endswith(".html") else ROOT / path.strip("/")
    if path == "/": p = ROOT / "index.html"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")

# ---------------------------------------------------------------- pages
CLOSE = ("Une fuite ou un WC bouché ?", f"Devis gratuit, prix annoncé avant travaux. Plombiers joignables {HOURS} au {PHONE}.")

def page_home():
    body = (head(f"{BRAND} : plombier dépanneur dans le Gard",
                 "Fuites, WC bouchés, chauffe-eau et salles de bains dans les 350 communes du Gard, avec un devis écrit signé avant chaque intervention.",
                 "/", moment=True)
            + nav() + '<main id="top">\n'
            + hero("Dépannage de plomberie dans le Gard",
                   "Fuite, WC bouché ou chauffe-eau en panne, de Nîmes à Alès : nous rappelons, venons avec les pièces courantes et remettons un devis écrit avant de commencer.",
                   "hero", "Devis gratuit, prix annoncé avant travaux")
            + services_section() + realisations_section() + chapters_section()
            + faq_section(FAQ_GEN) + zones_teaser() + form_section()
            + "</main>\n" + footer(*CLOSE))
    write("/", body)

def page_service(s):
    others = [o for o in SERVICES if o is not s]
    rows = "\n".join(f'          <li><span class="rows__name">{E(t)}</span><p>{E(p)}</p></li>' for t, p in s["signes"])
    links = "".join(f'<li><a href="/{o["slug"]}/">{E(o["nom"])}</a></li>' for o in others)
    signes_title = "Gestes à faire tout de suite" if s["slug"] == "degat-des-eaux" else "Les signes à surveiller"
    signes = f"""  <section class="section" id="signes" aria-labelledby="signes-h">
    <div class="wrap grid grid--top fill">
      <div class="span-5">
        <div class="section-head"><h2 id="signes-h">{signes_title}</h2><p>{E(s["ligne"])}</p></div>
        <ul class="rows">
{rows}
        </ul>
      </div>
      <div class="frame frame--photo frame--fill span-6 start-7">{img("devis" if s["photo"] != "devis" else "cles")}</div>
    </div>
  </section>
"""
    autres = f"""  <section class="section ground-surface" id="autres" aria-labelledby="autres-h">
    <div class="wrap grid grid--top fill">
      <div class="span-5">
        <div class="section-head"><h2 id="autres-h">Nos autres prestations de plomberie</h2><p>Le même plombier peut traiter plusieurs problèmes lors d’un seul passage.</p></div>
        <ul class="links-cols" style="columns: 1">{links}</ul>
      </div>
      <figure class="frame frame--photo frame--fill span-6 start-7">{img("sdb-bois")}</figure>
    </div>
  </section>
"""
    crumbs = f'<p class="crumbs"><a href="/">Accueil</a> › <a href="/prestations/">Prestations</a></p>'
    body = (head(f"{s['h1']} | {BRAND}", s["lead"], f"/{s['slug']}/", moment=True) + nav("/prestations/") + '<main id="top">\n'
            + hero(s["h1"], s["lead"], s["photo"], "Devis gratuit, prix annoncé avant travaux", crumbs)
            + signes + chapters_section()
            + faq_section(s["faq"] + FAQ_GEN[3:4], h2=f"Questions fréquentes sur {s['nom'][0].lower() + s['nom'][1:]}", line="Les réponses courtes avant de nous appeler.")
            + autres + form_section()
            + "</main>\n" + footer(*CLOSE))
    write(f"/{s['slug']}/", body)

def page_prestations():
    body = (head(f"Prestations de plomberie dans le Gard | {BRAND}",
                 "Fuites, débouchage, chauffe-eau, sanitaires, dégât des eaux, salles de bains et assainissement dans tout le Gard.",
                 "/prestations/", moment=True) + nav("/prestations/") + '<main id="top">\n'
            + hero("Prestations de plomberie dans le Gard",
                   "Sept métiers de la plomberie, du dépannage urgent à la salle de bains refaite. Chaque prestation a sa page avec les signes à surveiller et les questions fréquentes.",
                   "cles", "Devis gratuit, prix annoncé avant travaux", second=("Voir les zones", "/zones-intervention/"))
            + services_section(photo="robinet") + chapters_section() + form_section()
            + "</main>\n" + footer(*CLOSE))
    write("/prestations/", body)

def page_urgence():
    gestes = [("Fermez l’arrivée d’eau", "Robinet d’arrêt général, près du compteur ou sous l’évier."),
              ("Coupez le courant", "Si l’eau approche des prises, du tableau ou du chauffe-eau."),
              ("Épongez et protégez", "Montez les meubles et les objets posés au sol."),
              ("Prenez des photos", "Pour votre déclaration à l’assurance."),
              ("Décrivez la panne", "Avec le formulaire : nous rappelons pour fixer l’heure.")]
    rows = "\n".join(f'          <li><span class="rows__name">{E(t)}</span><p>{E(p)}</p></li>' for t, p in gestes)
    sec = f"""  <section class="section" id="gestes" aria-labelledby="gestes-h">
    <div class="wrap grid grid--top fill">
      <div class="span-5">
        <div class="section-head"><h2 id="gestes-h">Cinq gestes en cas de fuite</h2><p>À faire avant notre arrivée pour limiter les dégâts.</p></div>
        <ul class="rows">
{rows}
        </ul>
      </div>
      <div class="frame frame--photo frame--fill span-6 start-7">{img("fuite")}</div>
    </div>
  </section>
"""
    body = (head(f"Plombier en urgence dans le Gard | {BRAND}",
                 "Fuite d’eau, canalisation éclatée ou WC qui déborde dans le Gard : les gestes à faire et la demande d’intervention.",
                 "/urgence-plombier/", moment=True) + nav("/urgence-plombier/") + '<main id="top">\n'
            + hero("Plombier en urgence dans le Gard",
                   "Une fuite qui ne s’arrête pas, une canalisation éclatée, un WC qui déborde : coupez l’eau, puis décrivez la panne. Nous rappelons pour fixer l’heure de passage.",
                   "hero", "Devis gratuit, prix annoncé avant travaux")
            + sec + chapters_section() + faq_section(FAQ_GEN) + form_section()
            + "</main>\n" + footer(*CLOSE))
    write("/urgence-plombier/", body)

def page_zones():
    secs = []
    for s in SECTEURS:
        cs = sorted((c for c in COMMUNES if c["secteur"] is s), key=lambda c: c["nom"])
        links = "".join(f'<li><a href="/plombier/{c["slug"]}/">{E(c["nom"])}</a></li>' for c in cs)
        secs.append(f"""  <section class="section section--auto" id="{s['id']}" aria-labelledby="{s['id']}-h">
    <div class="wrap">
      <div class="section-head"><h2 id="{s['id']}-h">Plombier secteur {E(s['nom'])}</h2><p>{len(cs)} communes, chacune avec sa page.</p></div>
      <ul class="links-cols" style="columns: 4 200px">{links}</ul>
    </div>
  </section>
""")
    body = (head(f"Zones d’intervention : plombier dans tout le Gard | {BRAND}",
                 "Les 350 communes du Gard où Plombi Express intervient, réparties en six secteurs.",
                 "/zones-intervention/") + nav("/zones-intervention/") + '<main id="top">\n'
            + hero("Plombier dans les 350 communes du Gard",
                   "Six secteurs, de Nîmes aux Cévennes et de la Camargue gardoise au Gard rhodanien. Trouvez votre commune ci-dessous.",
                   "tuyaux", "Devis gratuit, prix annoncé avant travaux", second=("Voir les secteurs", "#nimes"))
            + "".join(secs) + form_section()
            + "</main>\n" + footer(*CLOSE))
    write("/zones-intervention/", body)

def page_commune(c):
    s = c["secteur"]
    a = article(c["nom"])
    hero_photo = "hero"
    pop = f"{c['population']:,}".replace(",", " ") if c["population"] else None
    voisines = "".join(f'<li><a href="/plombier/{o["slug"]}/">{E(o["nom"])}</a></li>' for o in c["voisines"])
    pop_line = f"{E(c['nom'])} compte {pop} habitants. " if pop else ""
    local = f"""  <section class="section ground-surface" id="secteur" aria-labelledby="secteur-h">
    <div class="wrap grid grid--top fill">
      <div class="span-5">
        <div class="section-head">
          <h2 id="secteur-h">Communes voisines {E(de(c['nom']))}</h2>
          <p>{pop_line}La commune fait partie de notre secteur {E(s['nom'])}. Nous intervenons aussi dans les communes autour.</p>
        </div>
        <ul class="links-cols" style="columns: 2">{voisines}</ul>
        <p style="margin-top: var(--s-5)"><a class="link" href="/zones-intervention/#{s['id']}">Voir tout le secteur</a></p>
      </div>
      <figure class="frame frame--photo frame--fill span-6 start-7">{img("sdb-bois" if hero_photo != "sdb-bois" else "sdb-sombre")}</figure>
    </div>
  </section>
"""
    faq = [(f"Intervenez-vous {a} le week-end ?", f"Oui, {HOURS}, week-ends compris. Appelez le {PHONE}.")] + FAQ_GEN[:3] + FAQ_GEN[4:]
    crumbs = f'<p class="crumbs"><a href="/">Accueil</a> › <a href="/zones-intervention/#{s["id"]}">{E(s["court"])}</a></p>'
    body = (head(f"Plombier {c['nom']} : dépannage et travaux | {BRAND}",
                 f"Plombier {a} (Gard) : fuites, WC bouchés, chauffe-eau et salles de bains, devis écrit avant chaque intervention.",
                 f"/plombier/{c['slug']}/", moment=True) + nav("/zones-intervention/") + '<main id="top">\n'
            + hero(f"Dépannage de plomberie {a}",
                   f"Fuite, WC bouché ou chauffe-eau en panne {a} : nous rappelons, venons avec les pièces courantes et remettons un devis écrit avant de commencer.",
                   hero_photo, "Devis gratuit, prix annoncé avant travaux", crumbs)
            + services_section()
            + local + chapters_section()
            + faq_section(faq, h2=f"Questions sur le dépannage {a}")
            + form_section(commune=c["nom"], h2=f"Demande d’intervention {a}")
            + "</main>\n" + footer(f"Une fuite {a} ?", CLOSE[1]))
    write(f"/plombier/{c['slug']}/", body)

def page_simple(path, title, desc, h1, lead, photo, sections, current=None, moment=False):
    body = (head(title, desc, path, moment) + nav(current) + '<main id="top">\n'
            + hero(h1, lead, photo, "Devis gratuit, prix annoncé avant travaux") + sections
            + "</main>\n" + footer(*CLOSE))
    write(path, body)

def legal(path, title, h1, paras):
    ps = "".join(f"<p>{p}</p>" for p in paras)
    write(path, f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(h1)} du site {BRAND}.">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<style>body{{font:16px/1.6 system-ui,sans-serif;color:#0f2a33;background:#f3f6f7;max-width:62ch;margin:64px auto;padding:0 24px}}a{{color:#b4531c}}li{{margin:6px 0}}</style></head>
<body><h1>{E(h1)}</h1>{ps}<p><a href="/">Retour au site</a></p></body></html>
""")

def sitemap():
    urls = ["/", "/urgence-plombier/", "/prestations/", "/zones-intervention/", "/realisations/", "/faq/", "/contact/"]
    urls += [f"/{s['slug']}/" for s in SERVICES] + [f"/plombier/{c['slug']}/" for c in COMMUNES]
    # domaine à remplacer quand il est connu
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>https://plombi-express-gard.netlify.app{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: https://plombi-express-gard.netlify.app/sitemap.xml\n", encoding="utf-8")

if __name__ == "__main__":
    page_home()
    page_prestations()
    page_urgence()
    for s in SERVICES: page_service(s)
    page_zones()
    for c in COMMUNES: page_commune(c)
    page_simple("/realisations/", f"Réalisations : salles de bains rénovées dans le Gard | {BRAND}",
                "Salles de bains rénovées et travaux de plomberie dans le Gard.",
                "Réalisations de plomberie dans le Gard",
                "Salles de bains refaites, douches à l’italienne, WC suspendus et robinetterie : la plomberie complète de la pièce, de la dépose à la mise en eau.",
                "sdb-grise", realisations_section(h2="Salles de bains rénovées") + form_section(photo="sdb-blanche"), "/realisations/")
    page_simple("/faq/", f"Questions fréquentes sur le dépannage de plomberie | {BRAND}",
                "Les gestes à faire en cas de fuite, de WC bouché ou de chauffe-eau qui fuit, en attendant le plombier.",
                "Questions fréquentes sur la plomberie",
                "Couper l’eau, arrêter un WC qui déborde, réagir à un chauffe-eau qui fuit : les réponses courtes avant notre passage.",
                "robinet", faq_section(FAQ_GEN) + faq_section(SERVICES[0]["faq"] + SERVICES[1]["faq"] + SERVICES[4]["faq"], h2="Questions sur les fuites et les débouchages", line="Fuite cachée, produits déboucheurs, assurance.", sid="questions-fuites") + form_section(), "/faq/")
    page_simple("/contact/", f"Contact et demande d’intervention | {BRAND}",
                "Formulaire de demande d’intervention de plomberie dans le Gard : nous rappelons pour fixer l’heure de passage.",
                "Contact et demande d’intervention",
                "Décrivez la panne, laissez un numéro et la commune : nous rappelons pour fixer l’heure de passage, partout dans le Gard.",
                "cles", form_section(photo="sdb-blanche") + faq_section(FAQ_GEN))
    legal("/confidentialite/", f"Confidentialité | {BRAND}", "Confidentialité",
          ["Le responsable du traitement est SOS RENOV (Plombi Express), 22 rue Canteduc, 30000 Nîmes. Le formulaire de demande d’intervention recueille votre nom, votre téléphone, votre e-mail, votre commune et la description de la panne. Ces informations servent uniquement à vous rappeler et à préparer l’intervention. Elles ne sont ni vendues ni transmises à des tiers.",
           "Pour consulter ou effacer vos données, écrivez-nous par le formulaire du site."])
    legal("/credits/", f"Crédits photographiques | {BRAND}", "Crédits photographiques",
          ["Les photographies proviennent d’Unsplash, sous la <a href=\"https://unsplash.com/license\">licence Unsplash</a>.",
           "<ul>" + "".join(f"<li>{E(alt)} ({f})</li>" for f, alt in PH.values()) + "</ul>",
           "Liste des communes : geo.api.gouv.fr (Licence Ouverte)."])
    legal("/mentions-legales/", f"Mentions légales | {BRAND}", "Mentions légales", [
        "<strong>Éditeur du site.</strong> SOS RENOV, qui exerce sous les noms commerciaux Plombi Express et Teddy-ets. SASU (société par actions simplifiée unipersonnelle) au capital de 1 000 €.",
        "Siège : 22 rue Canteduc, 30000 Nîmes, France. SIREN 102 042 009, SIRET (siège) 102 042 009 00013. Immatriculation au Registre national des entreprises le 06/03/2026, code APE 4399C.",
        f"Téléphone : <a href=\"{TEL}\">{PHONE}</a>. Contact écrit : <a href=\"/contact/\">formulaire de contact</a>.",
        "Directeur de la publication : Mickaël Morelli, Président.",
        "<strong>Interventions.</strong> Les interventions sont réalisées par les plombiers de SOS RENOV dans tout le département du Gard. Les devis et les factures sont établis par SOS RENOV.",
        "<strong>Hébergement.</strong> Netlify, Inc., San Francisco, Californie, États-Unis (www.netlify.com).",
        "<strong>Photographies.</strong> Certaines photographies sont des illustrations ; voir les <a href=\"/credits/\">crédits</a>.",
        "<strong>Données personnelles.</strong> Voir la <a href=\"/confidentialite/\">politique de confidentialité</a>."])
    legal("/merci/", f"Demande envoyée | {BRAND}", "Votre demande d’intervention est envoyée",
          [f"Nous vous rappelons pour fixer l’heure de passage. Pour une urgence, appelez le <a href=\"{TEL}\">{PHONE}</a>."])
    sitemap()
    n = sum(1 for _ in ROOT.rglob("index.html") if "assets" not in _.parts and ".taste-skill" not in _.parts)
    print(f"{n} pages générées")
