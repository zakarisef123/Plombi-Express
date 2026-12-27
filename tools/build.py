#!/usr/bin/env python3
"""Génère le site Plombi Express (multipage) : accueil, urgence, prestations, 7 services,
zones d'intervention, une page par commune du Gard, réalisations, FAQ, contact, pages légales.

    python3 tools/build.py

Les données des communes viennent de geo.api.gouv.fr (data/communes-gard.json).
Les faits que le client n'a pas encore confirmés portent data-assumed (horaires, devis écrit).
"""
import json, math, os, html
from urllib.parse import quote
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

SVC_ALT = {"recherche-de-fuite": "Caméra thermique et humidimètre utilisés pour localiser une fuite sous une douche", "debouchage-canalisation": "Débouchage d’un WC avec une pompe manuelle",
           "chauffe-eau": "Chauffe-eau électrique installé dans un placard, avec groupe de sécurité", "installation-sanitaire": "Un plombier pose un lavabo à côté d’un WC neuf",
           "degat-des-eaux": "Sol inondé dans un couloir après une fuite", "renovation-salle-de-bain": "Salle de bain rénovée en marbre blanc avec douche vitrée, lavabo et WC suspendu",
           "assainissement": "Un technicien débouche une canalisation d’égout avec un furet motorisé"}
for _k, _a in SVC_ALT.items(): PH["svc-" + _k] = ("services/" + _k + "-v2.jpg", _a)
# Point d’intérêt de chaque photo de prestation (cadrage dans les tuiles larges et l’en-tête)
FOCUS = {"svc-chauffe-eau": "50% 28%", "svc-debouchage-canalisation": "50% 78%", "svc-degat-des-eaux": "50% 96%",
         "svc-installation-sanitaire": "50% 58%", "svc-renovation-salle-de-bain": "50% 62%", "svc-assainissement": "45% 55%"}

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
<!-- palette plomberie : bleu profond (#1559d6, boutons, liens, accents), noir (#0d0f12, texte et bandes
     sombres), gris clair (#f5f6f8 / #e8eaef, fonds) ; structure d'après design-md-library stripe.md ; typo schibsted -->
<style>
:root {
  --p-bg: #f5f6f8; --p-surface: #e8eaef; --p-ink: #0d0f12; --p-muted: #4b5260;
  --p-accent: #1559d6; --p-accent-ink: #ffffff; --p-action: #1559d6; --p-action-ink: #ffffff; --p-orange-text: #1559d6; --p-urgence: #e8000d;
  --p-inv-bg: #0d0f12; --p-inv-surface: #1c2027; --p-inv-ink: #f5f6f8; --p-inv-muted: #9aa1ad;
  --p-inv-accent: #f5f6f8; --p-inv-accent-ink: #0d0f12; --p-inv-action: #f5f6f8; --p-inv-action-ink: #0d0f12;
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
  .links-cols a:hover { color: var(--p-orange-text); text-decoration: underline; text-underline-offset: 3px; }
  .rows a.rows__name { color: var(--ink); text-decoration: none; }
  .rows a.rows__name:hover { color: var(--p-orange-text); text-decoration: underline; text-underline-offset: 3px; }
  main > section.section--auto { height: auto; min-height: 100svh; }
  .crumbs { font-size: var(--t-small); color: var(--muted); margin-bottom: var(--s-4); }
  .crumbs a { color: var(--muted); }
  @media (max-width: 639px) { .form-panel { padding: var(--s-5); }
    .links-cols li { padding-block: 0; } .links-cols a, .rows a.rows__name { display: flex; align-items: center; min-height: 44px; } }
  @media (min-width: 640px) and (max-width: 1279px) { #services { --h: 2; } }
  .btn--primary:hover { background: #0f47b3; }
  #realisations .cards-grid { row-gap: var(--s-6); }
  /* fluidité : transitions de page, apparition douce au défilement, survols souples */
  html { scroll-behavior: smooth; }
  @view-transition { navigation: auto; }
  ::view-transition-old(root), ::view-transition-new(root) { animation-duration: .35s; animation-timing-function: cubic-bezier(.2, .7, .2, 1); }
  .fx :is(.section-head, .assur__head, .reel__head, .bento > .tile, .cards-grid > *, .gar__grid > *, .faq-acc > .qa, .rows > li, .promesse__non, .promesse__id, .promesse__sign, .links-cols, .zones-teaser, form) { opacity: 0; translate: 0 22px; transition: opacity .8s cubic-bezier(.2, .7, .2, 1) var(--d, 0ms), translate .8s cubic-bezier(.2, .7, .2, 1) var(--d, 0ms); }
  .fx :is(.section-head, .assur__head, .reel__head, .bento > .tile, .cards-grid > *, .gar__grid > *, .faq-acc > .qa, .rows > li, .promesse__non, .promesse__id, .promesse__sign, .links-cols, .zones-teaser, form).in { opacity: 1; translate: none; }
  .btn, .btn-urg, .tile__call, .alert__chip { transition: background-color .25s, color .25s, translate .25s cubic-bezier(.2, .7, .2, 1), box-shadow .25s; }
  .btn:hover, .btn-urg:hover, .tile__call:hover { translate: 0 -2px; box-shadow: 0 12px 26px -14px rgb(13 15 18 / .55); }
  .tile__img { transition: transform 1s cubic-bezier(.2, .7, .2, 1); }
  .chantier img { transition: transform 1s cubic-bezier(.2, .7, .2, 1), filter .6s; } .chantier:hover img { transform: scale(1.02); }
  .nav { transition: box-shadow .3s, background-color .3s; } .nav.is-scrolled { box-shadow: 0 8px 24px -18px rgb(13 15 18 / .5); }
  @media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } @view-transition { navigation: none; } }
  .verif__link { display: inline-block; margin-top: 6px; font-weight: 600; color: var(--p-orange-text); text-decoration: underline; text-underline-offset: 3px; }
  /* bloc confiance unique */
  .trust__sub { margin-top: clamp(48px, 6vw, 80px); }
  .verif__cols { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: var(--s-4); }
  .verif__card { background: #fff; border: 1px solid var(--line); border-radius: var(--r-lg); padding: var(--s-5); display: grid; gap: var(--s-2); align-content: start; }
  .verif__card h4 { font-size: 17px; font-weight: 600; margin: 0; } .verif__card p { color: var(--muted); font-size: var(--t-small); margin: 0; }
  .verif__card .verif__link { margin-top: var(--s-2); }
  .douteux { margin-top: var(--s-6); } .douteux__list { grid-template-columns: repeat(2, minmax(0, 1fr)); column-gap: var(--s-6); }
  .douteux__list li:nth-child(2) { border-top: 0; padding-top: 4px; }
  .trust__assur { margin-top: clamp(48px, 6vw, 80px); padding-top: var(--s-6); border-top: 1px solid var(--line); }
  .trust__assur-label { font-size: var(--t-small); color: var(--muted); margin-bottom: var(--s-4); }
  @media (max-width: 1023px) { .verif__cols { grid-template-columns: 1fr; } }
  @media (max-width: 639px) { .verif__cols, .douteux__list { grid-template-columns: 1fr; } .douteux__list li:nth-child(2) { border-top: 1px solid var(--line); padding-top: 14px; } }
  /* preuves sous les boutons de l’en-tête */
  .hero__proof { list-style: none; margin: var(--s-6) 0 0; padding: 0; display: grid; grid-template-columns: repeat(2, max-content); gap: 10px 28px; font-size: 15px; font-weight: 500; color: var(--ink); }
  .hero__proof li { display: flex; align-items: center; gap: 8px; } .hero__proof svg { color: var(--p-accent); flex: none; }
  @media (max-width: 479px) { .hero__proof { grid-template-columns: 1fr 1fr; gap: 10px 14px; font-size: 14px; } }
  /* barre d’appel sur téléphone */
  .callbar { display: none; }
  @media (max-width: 1023px) { .nav:not(.is-open) .nav__actions { display: none !important; } .nav:not(.is-open) .nav__toggle { margin-left: 0; } }
  @media (max-width: 639px) {
    body { padding-bottom: calc(72px + env(safe-area-inset-bottom)); }
    .callbar { position: fixed; left: 0; right: 0; bottom: 0; z-index: 40; display: grid; grid-template-columns: 1fr 1.3fr; gap: 10px;
      padding: 10px var(--gut, 16px) calc(10px + env(safe-area-inset-bottom)); background: rgb(255 255 255 / .94); backdrop-filter: blur(10px);
      border-top: 1px solid var(--line); box-shadow: 0 -10px 30px -20px rgb(13 15 18 / .4); transform: translateY(110%); transition: transform .35s cubic-bezier(.2, .7, .2, 1); }
    .callbar.is-on { transform: none; }
    .callbar .btn { width: 100%; height: 50px; justify-content: center; }
    .actionbar__call { gap: 8px; animation: none !important; }
  }
  @media (max-width: 639px) and (prefers-reduced-motion: reduce) { .callbar { transition: none; } }
  :root:has(#demande) .closing__cta { display: none; }
  :root:has(#demande) footer.closing { padding-top: clamp(40px, 5vw, 64px) !important; border-top: 1px solid var(--line); }
  .nav__actions .btn-urg { justify-content: center; }
  /* bouton urgence dans le menu */
  .btn-urg { display: inline-flex; align-items: center; gap: 8px; height: var(--btn-h); padding-inline: 16px; border-radius: var(--r-sm, 4px);
    background: var(--p-urgence); color: #fff; font-weight: 700; animation: urg-glow 2.4s ease-out infinite, urg-beat 2.4s ease-in-out infinite; font-size: 15px; text-decoration: none; white-space: nowrap; flex: none; }
  .btn-urg:hover { background: #c4000b; } .btn-urg:focus-visible { outline: 2px solid var(--p-urgence); outline-offset: 3px; }
  @keyframes urg-glow { 0% { box-shadow: 0 0 0 0 rgb(232 0 13 / .35); } 60% { box-shadow: 0 0 0 7px rgb(232 0 13 / 0); } 100% { box-shadow: 0 0 0 0 rgb(232 0 13 / 0); } }
  @keyframes urg-beat { 0%, 100% { transform: scale(1); } 20% { transform: scale(1.025); } 40% { transform: scale(1); } }
  .btn-urg__dot { width: 8px; height: 8px; border-radius: 50%; background: #fff; animation: pulse 1.8s infinite; box-shadow: 0 0 0 0 rgb(255 255 255 / .7); }
  .btn-urg--m { display: none; }
  @media (max-width: 1023px) { .btn-urg--m { display: inline-flex; margin-left: auto; margin-right: 8px; height: 40px; padding-inline: 12px; font-size: 14px; } }
  @media (prefers-reduced-motion: reduce) { .btn-urg__dot, .btn-urg { animation: none; } }
  @media (max-width: 1279px) { .nav__actions > .nav__link { display: none; } }
  @media (min-width: 1024px) and (max-width: 1279px) { .nav__links > .nav__item:nth-child(5) { display: none; } }
  /* sections de contenu (textes repris de Teddy-ets) : hauteur libre */
  /* site de contenu (structure Teddy-ets) : chaque section prend la hauteur de son contenu, sauf le héros et le moment */
  main > section:not(.hero):not([data-moment]), footer.closing { height: auto !important; min-height: 0 !important;
    padding-block: clamp(64px, 8vw, 112px) !important; display: block !important; }
  main > section:not(.hero):not([data-moment]) > .wrap, footer.closing > .wrap { height: auto !important; }
  main > section:not(.hero):not([data-moment]) > .wrap > .fill { flex: none; }
  .svc { display: flex; flex-direction: column; padding: 0 0 var(--s-5); overflow: hidden; }
  .svc > :not(.svc__pic) { margin-inline: var(--s-5); }
  .svc__pic { display: block; margin-bottom: var(--s-4); }
  .svc__pic img { display: block; width: 100%; aspect-ratio: 4 / 3; object-fit: cover; transition: transform .4s var(--ease); }
  .svc:hover .svc__pic img { transform: scale(1.03); }
  .svc h3 { font-size: 19px; margin-bottom: var(--s-2); } .svc h3 a { color: var(--ink); text-decoration: none; }
  .svc h3 a:hover { color: var(--p-orange-text); }
  .svc p { color: var(--muted); font-size: var(--t-small); margin-bottom: var(--s-4); }
  .svc__btns { margin-top: auto; display: grid; grid-template-columns: 1fr auto; gap: var(--s-2); }
  .svc__btns .btn { height: 44px; padding-inline: var(--s-4); font-size: 15px; justify-content: center; }
  .svc__btns--stack { grid-template-columns: 1fr; }
  .svc--urgence { background: var(--p-inv-bg); color: var(--p-inv-ink); padding-top: var(--s-6); }
  .svc--urgence h3 { color: var(--p-inv-ink); font-size: 26px; } .svc--urgence p { color: var(--p-inv-muted); font-size: var(--t-body); }
  .svc--urgence .btn--secondary { color: var(--p-inv-ink); border-color: color-mix(in oklab, var(--p-inv-ink) 35%, transparent); }
  @media (min-width: 640px) and (max-width: 1023px) { #services .svc { grid-column: span 6; } }
  .prose h2 { margin-bottom: var(--s-4); } .prose p { max-width: 62ch; color: var(--muted); } .prose p + p { margin-top: var(--s-3); }
  .section--prose .section-head { margin-bottom: var(--s-7); }
  .rows--steps { counter-reset: st; } .rows--steps > li { counter-increment: st; padding-left: 48px; position: relative; }
  .rows--steps > li::before { content: counter(st); position: absolute; left: 0; top: var(--s-4); width: 32px; height: 32px; border-radius: 50%;
    display: grid; place-items: center; background: var(--action); color: var(--p-action-ink); font-weight: 600; font-size: 14px; }
  .rows--steps > li:first-child::before { top: 0; }
  .cards-grid { row-gap: var(--gut); } .cards-grid .card h3, .trust h3 { font-size: 19px; }
  .trust .ico { width: 28px; height: 28px; color: var(--action); margin-bottom: var(--s-4); }
  .chantier { margin: 0; } .chantier img { width: 100%; aspect-ratio: 4 / 3; object-fit: cover; border-radius: var(--r-lg); display: block; }
  .chantier figcaption { margin-top: var(--s-3); font-size: var(--t-small); color: var(--muted); }
  .ground-inverse .chantier figcaption { color: var(--p-inv-muted); }
  /* bandeau des assureurs */
  main > section.band-assur:not(.hero):not([data-moment]) { padding-block: clamp(56px, 7vw, 96px) !important; background: #fff; border-block: 1px solid var(--line); }
  .assur__head { display: grid; grid-template-columns: minmax(0, 5fr) minmax(0, 6fr); gap: var(--s-4) var(--gut); align-items: end; margin-bottom: var(--s-7); }
  .assur__head p { color: var(--muted); max-width: 56ch; }
  .assur__rows { display: grid; gap: 12px; overflow: hidden;
    -webkit-mask-image: linear-gradient(90deg, transparent, #000 6%, #000 94%, transparent); mask-image: linear-gradient(90deg, transparent, #000 6%, #000 94%, transparent); }
  .assur__row { overflow: hidden; }
  .assur__move { display: flex; width: max-content; animation: assur 70s linear infinite; }
  .assur__row--rev .assur__move { animation-direction: reverse; animation-duration: 78s; }
  .assur__row:hover .assur__move { animation-play-state: paused; }
  .assur__logo { flex: none; display: grid; place-items: center; width: 168px; height: 80px; margin-right: 12px; padding: 12px 20px;
    background: #fff; border: 1px solid var(--line); border-radius: var(--r-md); }
  .assur__logo img { max-width: 100%; max-height: 48px; width: auto; height: auto; object-fit: contain; }
  .assur__note { margin-top: var(--s-5); font-size: var(--t-small); color: var(--muted); }
  @keyframes assur { to { transform: translateX(-50%); } }
  @media (prefers-reduced-motion: reduce) { .assur__move { animation: none; flex-wrap: wrap; width: auto; justify-content: center; row-gap: 12px; }
    .assur__logo[aria-hidden="true"] { display: none; } }
  @media (max-width: 767px) { .assur__head { grid-template-columns: 1fr; } .assur__logo { width: 132px; height: 64px; } .assur__logo img { max-height: 38px; } }
  .menu-col a { min-height: 44px; }
  /* bandeau urgence : fond cuivre, puces vers les pages, appel en bleu pétrole */
  main > section.alert-strip:not(.hero):not([data-moment]) { padding-block: var(--s-6) !important; background: var(--p-urgence); color: #fff; --p-accent-ink: #fff; }
  .alert__layout { display: flex !important; flex-direction: row !important; align-items: center; justify-content: space-between; gap: var(--s-5) var(--s-7); flex-wrap: wrap; }
  .alert__title { display: flex; align-items: center; gap: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: .02em; margin: 0 0 var(--s-3); color: var(--p-accent-ink); }
  .alert__pulse { width: 10px; height: 10px; border-radius: 50%; background: var(--p-accent-ink); box-shadow: 0 0 0 0 rgb(255 255 255 / .7); animation: pulse 1.8s infinite; }
  @keyframes pulse { 70% { box-shadow: 0 0 0 10px rgb(255 255 255 / 0); } 100% { box-shadow: 0 0 0 0 rgb(255 255 255 / 0); } }
  @keyframes pulse-ink { 70% { box-shadow: 0 0 0 10px rgb(13 15 18 / 0); } 100% { box-shadow: 0 0 0 0 rgb(13 15 18 / 0); } }
  .alert__chips { display: flex; flex-wrap: wrap; gap: 8px; }
  .alert__chip { display: inline-flex; align-items: center; min-height: 40px; padding: 0 16px; border-radius: 999px; border: 1px solid rgb(255 255 255 / .45);
    background: rgb(255 255 255 / .12); color: var(--p-accent-ink); text-decoration: none; font-weight: 500; font-size: 15px; transition: background .2s; }
  .alert__chip:hover { background: rgb(255 255 255 / .26); }
  .alert__actions { display: flex; align-items: center; gap: var(--s-5); flex-wrap: wrap; }
  .alert__link { color: var(--p-accent-ink); font-weight: 600; text-decoration: none; display: inline-flex; align-items: center; gap: 6px; }
  .alert__link:hover { text-decoration: underline; text-underline-offset: 4px; }
  .alert__call { background: var(--p-ink) !important; color: #fff !important; gap: 10px; padding-inline: var(--s-6) !important; height: 52px !important; font-size: 17px !important; }
  .alert__call:hover { background: #1c2027 !important; }
  /* garanties : 8 engagements, icônes cuivre, filets pointillés */
  main > section.gar-strip:not(.hero):not([data-moment]) { padding-block: var(--s-4) !important; background: #fff; border-bottom: 1px solid var(--line); }
  .gar__grid { display: grid !important; grid-template-columns: repeat(4, minmax(0, 1fr)); }
  .gar__pt { display: flex; align-items: center; gap: 14px; padding: var(--s-4) var(--s-5); font-weight: 500; color: var(--ink); line-height: 1.4; }
  .gar__pt svg { flex: none; color: var(--p-accent); }
  .gar__pt:not(:nth-child(4n + 1)) { border-left: 1px dashed var(--line-strong, var(--line)); }
  @media (max-width: 1023px) { .gar__grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .gar__pt:not(:nth-child(4n + 1)) { border-left: 0; } .gar__pt:nth-child(2n) { border-left: 1px dashed var(--line); } }
  @media (max-width: 639px) { .gar__pt { padding: var(--s-3) var(--s-2); gap: 10px; font-size: 14px; } .alert__actions { width: 100%; justify-content: space-between; } .alert__call { flex: 1 0 100%; justify-content: center; } }
  @media (prefers-reduced-motion: reduce) { .alert__pulse { animation: none; } }
  main > section.band-assur { border-bottom: 0; }
  /* engagements écrits */
  .promesse__head { max-width: 760px; } .promesse__head p { font-size: var(--t-lead, 19px); }
  .promesse__label { font-size: 13px; text-transform: uppercase; letter-spacing: .08em; color: var(--p-orange-text); margin-bottom: var(--s-4); font-weight: 600; }
  .promesse__oui .rows__name { font-size: 18px; }
  .promesse__non-box { position: relative; background: #fff; color: var(--ink); border: 1px solid var(--line); border-radius: var(--r-lg); overflow: hidden;
    padding: var(--s-6) var(--s-6) var(--s-5); box-shadow: 0 18px 40px -28px rgb(13 15 18 / .35); }
  .promesse__non-box::before { content: ""; position: absolute; inset: 0 0 auto; height: 4px; background: var(--p-urgence); }
  .promesse__non-box .promesse__label { color: var(--ink); text-transform: none; letter-spacing: -.01em; font-size: 20px; font-weight: 600; margin-bottom: var(--s-4); }
  .promesse__non { list-style: none; margin: 0; padding: 0; display: grid; }
  .promesse__non li { display: grid; grid-template-columns: 32px 1fr; gap: 14px; align-items: center; line-height: 1.45; padding: 14px 0; border-top: 1px solid var(--line); }
  .promesse__non li:first-child { border-top: 0; padding-top: 4px; }
  .promesse__non svg { box-sizing: content-box; width: 14px; height: 14px; padding: 9px; border-radius: 50%; color: var(--p-urgence); background: rgb(232 0 13 / .08); }
  .promesse__sign { margin-top: var(--s-4); padding: var(--s-4) var(--s-5); border-radius: var(--r-md); background: var(--p-bg); color: var(--ink); font-size: var(--t-small); font-weight: 500; }
  .promesse__id { margin-top: var(--s-7); display: flex; gap: var(--s-4); align-items: flex-start; padding: var(--s-5) var(--s-6);
    border: 1px solid var(--line); border-radius: var(--r-lg); background: #fff; }
  .promesse__id svg { flex: none; color: var(--p-accent); margin-top: 2px; } .promesse__id p { color: var(--muted); max-width: none; }
  .promesse__id strong { color: var(--ink); }
  @media (max-width: 1023px) { .promesse__grid > * { grid-column: 1 / -1; } .promesse__non-box { margin-top: var(--s-6); padding: var(--s-6) var(--s-5); } }
  /* sommaire de page */
  .page-index { position: sticky; top: var(--nav, 72px); z-index: 20; background: color-mix(in oklab, var(--p-bg) 92%, transparent);
    backdrop-filter: blur(8px); border-block: 1px solid var(--line); }
  .page-index .wrap { display: flex; align-items: center; gap: var(--s-5); min-height: 56px; }
  .page-index span { font-size: 13px; color: var(--muted); white-space: nowrap; text-transform: uppercase; letter-spacing: .06em; }
  .page-index__links { display: flex; gap: 6px; overflow-x: auto; scrollbar-width: none; padding-block: 8px; }
  .page-index__links a { flex: none; display: inline-flex; align-items: center; min-height: 40px; padding: 0 14px; border-radius: 999px;
    color: var(--ink); text-decoration: none; font-size: 15px; border: 1px solid var(--line); background: #fff; }
  .page-index__links a:hover { border-color: var(--p-orange-text); color: var(--p-orange-text); }
  @media (max-width: 639px) { .page-index span { display: none; } }
  html { scroll-padding-top: 140px; }
  /* étapes : bandeau vidéo large */
  main > section.band-reel:not(.hero):not([data-moment]) { padding: 0 !important; }
  .reel { position: relative; isolation: isolate; overflow: hidden; min-height: clamp(520px, 46vw, 680px); display: grid; color: #fff; background: var(--p-ink, #0d0f12); }
  .reel__video { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; z-index: -2; }
  .reel__shade { position: absolute; inset: 0; z-index: -1; background:
    linear-gradient(90deg, rgb(13 15 18 / .82) 0%, rgb(13 15 18 / .55) 38%, rgb(13 15 18 / 0) 70%),
    linear-gradient(0deg, rgb(13 15 18 / .75) 0%, rgb(13 15 18 / 0) 40%); }
  .reel__in { display: grid; grid-template-rows: auto 1fr auto; gap: var(--s-6); padding-block: clamp(48px, 6vw, 88px) clamp(28px, 3vw, 40px); }
  .reel__head h2 { color: #fff; } .reel__head p { color: rgb(255 255 255 / .8); max-width: 44ch; margin-top: var(--s-3); }
  .reel__caps { display: grid; align-self: end; max-width: 520px; }
  .reel__cap { grid-area: 1 / 1; opacity: 0; transform: translateY(10px); transition: opacity .5s, transform .5s; }
  .reel__cap.is-on { opacity: 1; transform: none; }
  .reel__k { font-size: var(--t-small); font-weight: 600; color: #8db8ff; letter-spacing: .02em; margin-bottom: var(--s-2); }
  .reel__cap h3 { color: #fff; font-size: clamp(26px, 3vw, 40px); line-height: 1.1; margin-bottom: var(--s-3); }
  .reel__cap p:last-child { color: rgb(255 255 255 / .86); font-size: 18px; }
  .reel__tabs { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(4, 1fr); gap: var(--s-4); }
  .reel__tab { all: unset; cursor: pointer; display: grid; gap: var(--s-3); width: 100%; color: rgb(255 255 255 / .6); font-size: var(--t-small); }
  .reel__tab:focus-visible { outline: 2px solid #fff; outline-offset: 4px; border-radius: 4px; }
  .reel__tab.is-on, .reel__tab:hover { color: #fff; }
  .reel__bar { height: 3px; border-radius: 3px; background: rgb(255 255 255 / .25); overflow: hidden; }
  .reel__bar i { display: block; height: 100%; width: 100%; background: var(--p-accent); transform-origin: left; transform: scaleX(var(--p, 0)); }
  .reel__lab b { color: #8db8ff; margin-right: 4px; }
  .reel.is-still .reel__cap { opacity: 1; transform: none; position: static; grid-area: auto; }
  .reel.is-still .reel__caps { max-width: none; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: var(--s-5); }
  .reel.is-still .reel__tabs { display: none; }
  @media (max-width: 767px) { .reel { min-height: 620px; } .reel__video { object-position: 72% 50%; } .reel__tabs { grid-template-columns: repeat(4, 1fr); gap: 8px; } .reel__lab { display: none; }
    .reel__shade { background: linear-gradient(0deg, rgb(13 15 18 / .9) 0%, rgb(13 15 18 / .6) 50%, rgb(13 15 18 / .35) 100%); } }
  /* étapes */
  .steps { list-style: none; padding: 0; margin: 0; counter-reset: none; }
  .step { padding: 0 0 var(--s-5); overflow: hidden; position: relative; } .step > :not(.step__pic) { margin-inline: var(--s-5); }
  .step__pic { margin: 0 0 var(--s-5); } .step__pic img { display: block; width: 100%; aspect-ratio: 3 / 2; object-fit: cover; }
  .step__n { position: absolute; top: var(--s-4); left: 0; width: 36px; height: 36px; border-radius: 50%; display: grid; place-items: center;
    background: var(--p-accent); color: var(--p-ink); font-weight: 700; }
  .step h3 { font-size: 19px; margin-bottom: var(--s-2); } .step p { color: var(--muted); font-size: var(--t-small); }
  @media (min-width: 640px) and (max-width: 1023px) { .steps .step { grid-column: span 6; } }
  /* prix */
  .svc .svc__prix { color: var(--ink); font-size: 15px; margin-bottom: var(--s-2); } .svc__prix strong { color: var(--p-orange-text); font-size: 18px; }
  .prix-note { margin-top: var(--s-5); font-size: var(--t-small); color: var(--muted); }
  .rows--prix .rows__value { font-weight: 700; color: var(--p-orange-text); white-space: nowrap; }
  /* questions en accordéon */
  .qa { border-bottom: 1px solid var(--line); } .qa:first-child summary { padding-top: 0; }
  .qa summary { list-style: none; cursor: pointer; display: flex; justify-content: space-between; align-items: center; gap: var(--s-4); padding-block: var(--s-4); min-height: 56px; }
  .qa summary::-webkit-details-marker { display: none; }
  .qa summary h3 { font-size: 18px; margin: 0; } .qa summary:hover h3 { color: var(--p-orange-text); }
  .qa__ico { flex: none; width: 28px; height: 28px; border-radius: 50%; border: 1px solid var(--line); position: relative; }
  .qa__ico::before, .qa__ico::after { content: ""; position: absolute; left: 8px; right: 8px; top: 13px; height: 1.6px; background: currentColor; transition: transform .2s; }
  .qa__ico::after { transform: rotate(90deg); } .qa[open] .qa__ico::after { transform: rotate(0); }
  .qa p { padding-bottom: var(--s-5); color: var(--muted); max-width: 62ch; }
  /* vidéo de goutte d’eau en fond de l’en-tête, sous un voile clair pour garder le texte lisible */
  .hero--video { position: relative; isolation: isolate; }
  .hero__bg { position: absolute; inset: 0; z-index: -1; overflow: hidden; }
  /* photo réduite, à cheval entre l’en-tête et la section suivante (ordinateur) */
  @media (min-width: 1024px) {
    main > section.hero--straddle { overflow: visible !important; z-index: 2; }
    .hero--straddle .hero__media { height: auto !important; aspect-ratio: 4 / 3; align-self: end !important; margin-bottom: calc(-1 * var(--overlap)); grid-column: 8 / span 5;
      box-shadow: 0 24px 60px -24px rgb(13 15 18 / .45); }
    .hero--straddle { --overlap: clamp(110px, 11vw, 170px); }
    .hero--straddle .ly-float { width: min(270px, 62%); padding: var(--s-3) var(--s-4); right: var(--s-4); bottom: var(--s-4); } .hero--straddle .ly-float__title { font-size: 15px; line-height: 1.35; }
    .hero--straddle + section:not(.hero):not([data-moment]) { padding-top: calc(var(--overlap) + clamp(48px, 5vw, 72px)) !important; }
  }
  .hero__bg video { width: 100%; height: 100%; object-fit: cover; object-position: 50% 60%; display: block; }
  .hero__bg::after { content: ""; position: absolute; inset: 0;
    background: linear-gradient(90deg, rgb(245 246 248 / .9) 0%, rgb(245 246 248 / .72) 42%, rgb(245 246 248 / .25) 100%); }
  @media (max-width: 1023px) { .hero__bg::after { background: linear-gradient(180deg, rgb(245 246 248 / .88) 0%, rgb(245 246 248 / .7) 55%, rgb(245 246 248 / .35) 100%); } }
  /* mosaïque des prestations */
  .bento { display: grid; grid-template-columns: repeat(12, minmax(0, 1fr)); grid-auto-rows: 260px; gap: 16px; }
  .tile { position: relative; overflow: hidden; border-radius: var(--r-lg); color: #fff; isolation: isolate; background: var(--p-ink); }
  .tile.t-big { grid-column: span 6; grid-row: span 2; } .tile.t-sm { grid-column: span 3; } .tile.t-wide { grid-column: span 6; }
  .tile.t-third { grid-column: span 4; grid-row: span 1; }
  .tile__img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; z-index: -2; transition: transform .6s var(--ease); }
  .tile::after { content: ""; position: absolute; inset: 0; z-index: -1;
    background: linear-gradient(180deg, rgb(13 15 18 / .1) 0%, rgb(13 15 18 / .25) 30%, rgb(13 15 18 / .78) 62%, rgb(13 15 18 / .95) 100%); }
  .tile h3, .tile p { text-shadow: 0 1px 12px rgb(13 15 18 / .5); }
  .tile:hover .tile__img { transform: scale(1.05); }
  .tile__top { position: absolute; top: 16px; left: 16px; right: 16px; display: flex; justify-content: space-between; align-items: center; gap: 8px; }
  .tile__cat { font-size: 12px; font-weight: 600; letter-spacing: .08em; text-transform: uppercase; padding: 6px 10px; border-radius: 999px;
    background: rgb(13 15 18 / .55); backdrop-filter: blur(6px); }
  .tile__prix { font-size: 14px; padding: 6px 12px; border-radius: 999px; background: #fff; color: var(--p-ink); white-space: nowrap; }
  .tile__prix strong { color: var(--p-orange-text); font-size: 16px; }
  .tile__body { position: absolute; left: 0; right: 0; bottom: 0; padding: 20px; }
  .tile h3 { font-size: 22px; line-height: 1.2; margin: 0 0 4px; color: #fff; } .t-big h3 { font-size: clamp(26px, 2.4vw, 34px); }
  .tile__link { color: inherit; text-decoration: none; }
  .tile__link::before { content: ""; position: absolute; inset: 0; z-index: 0; }   /* toute la tuile mène à la prestation */
  .tile p { color: rgb(255 255 255 / .82); font-size: 15px; margin: 0 0 14px; }
  .tile__acts { position: relative; z-index: 1; display: flex; align-items: center; gap: 8px; }
  .tile__acts .btn { height: 44px; padding-inline: 18px; font-size: 15px; }
  .tile__call { display: grid; place-items: center; width: 44px; height: 44px; border-radius: var(--r-btn); color: #fff;
    background: rgb(255 255 255 / .16); border: 1px solid rgb(255 255 255 / .35); backdrop-filter: blur(6px); }
  .tile__call:hover { background: #fff; color: var(--p-ink); }
  .tile__more { margin-left: auto; font-size: 14px; color: rgb(255 255 255 / .85); display: inline-flex; align-items: center; gap: 6px; opacity: 0; transform: translateX(-6px); transition: .3s var(--ease); }
  .tile:hover .tile__more { opacity: 1; transform: none; }
  .t-sm .tile__more, .t-third .tile__more { display: none; }
  @media (max-width: 1023px) { .bento { grid-auto-rows: 240px; } .tile.t-big { grid-column: span 12; grid-row: span 2; }
    .tile.t-sm, .tile.t-wide, .tile.t-third { grid-column: span 6; } }
  @media (max-width: 639px) { .bento { grid-auto-rows: 250px; gap: 12px; } .tile.t-big { grid-row: span 1; grid-column: span 12; }
    .tile.t-sm, .tile.t-wide, .tile.t-third { grid-column: span 12; } .tile__more { display: none; } .tile h3 { font-size: 21px; } }
  @media (prefers-reduced-motion: reduce) { .tile__img, .tile__more { transition: none; } }
</style>"""

MOMENT_HEAD = """<script>document.documentElement.classList.add('mo-js');setTimeout(()=>document.documentElement.classList.add('mo-safe'),2500)</script>
<link rel="modulepreload" href="/assets/moments/moments.js">
<link rel="modulepreload" href="/assets/moments/lib.js">
<link rel="modulepreload" href="/assets/moments/photo-chapters/moment.js">"""

def head(title, desc, path, moment=False, ld=None):
    LAST["ground"] = ""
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
<meta name="theme-color" content="#f5f6f8">
<link rel="canonical" href="https://plombi-express-gard.netlify.app{path}">
<meta name="site-kind" content="other">
<meta name="page-type" content="service">{HEAD_CSS}
{jsonld(path, title, ld)}
{MOMENT_HEAD if moment else ""}
</head>
<body>
"""

ORG = {"@type": "Plumber", "@id": "https://plombi-express-gard.netlify.app/#entreprise", "name": BRAND,
       "legalName": "SOS RENOV", "telephone": "+33754864939", "url": "https://plombi-express-gard.netlify.app/",
       "image": "https://plombi-express-gard.netlify.app/share.jpg", "priceRange": "Devis gratuit",
       "address": {"@type": "PostalAddress", "streetAddress": "22 rue Canteduc", "postalCode": "30000", "addressLocality": "Nîmes", "addressCountry": "FR"},
       "areaServed": {"@type": "AdministrativeArea", "name": "Gard (30)"},
       "openingHoursSpecification": {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"], "opens": "00:00", "closes": "23:59"}}

def jsonld(path, title, ld):
    """Données structurées : l'entreprise, le fil d'Ariane, et les questions de la page."""
    g = [dict(ORG, **{"@context": "https://schema.org"})] if path == "/" else []
    if ld and ld.get("crumbs"):
        items = [("Accueil", "/")] + ld["crumbs"]
        g.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": f"https://plombi-express-gard.netlify.app{u}"} for i, (n, u) in enumerate(items)]})
    if ld and ld.get("faq"):
        g.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in ld["faq"]]})
    if ld and ld.get("service"):
        g.append({"@context": "https://schema.org", "@type": "Service", "name": ld["service"], "provider": {"@id": ORG["@id"]},
                  "areaServed": ld.get("area", "Gard (30)")})
    return "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in g)

def crumbs_html(items):
    """Fil d'Ariane visible : [(nom, url), ...] sans l'accueil ; le dernier est la page courante."""
    parts = ['<a href="/">Accueil</a>'] + [f'<a href="{u}">{E(n)}</a>' for n, u in items[:-1]] + [f'<span aria-current="page">{E(items[-1][0])}</span>']
    return f'<nav class="crumbs" aria-label="Fil d’Ariane">{" › ".join(parts)}</nav>'

NAV_ITEMS = [("/prestations/", "Prestations"), ("/urgence-plombier/", "Urgence"), ("/zones-intervention/", "Zones"),
             ("/notre-entreprise/", "Entreprise"), ("/faq/", "Questions")]
CHEV = '<svg class="chev" viewBox="0 0 12 12" aria-hidden="true"><path d="M3 4.5l3 3 3-3" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>'

MENU_LINE = {"recherche-de-fuite": "Fuite cachée, compteur qui tourne", "debouchage-canalisation": "WC, évier, douche bouchés",
             "chauffe-eau": "Plus d’eau chaude, ballon qui fuit", "degat-des-eaux": "Fuite soudaine, plafond qui coule",
             "installation-sanitaire": "WC, douche, lavabo, robinetterie", "renovation-salle-de-bain": "Salle de bain refaite de A à Z",
             "assainissement": "Fosse septique, curage, raccordement"}

def menu_prestations():
    def col(title, slugs):
        by = {s["slug"]: s for s in SERVICES}
        links = "".join(f'<a href="/{sl}/">{E(by[sl]["nom"])}<span>{E(MENU_LINE[sl])}</span></a>' for sl in slugs)
        return f'<div class="menu-col span-4"><p class="t-label">{title}</p>{links}</div>'
    return (f'<div class="nav__menu"><div class="wrap grid">'
            + col("Dépannage", ["recherche-de-fuite", "debouchage-canalisation", "chauffe-eau", "degat-des-eaux"])
            + col("Travaux", ["installation-sanitaire", "renovation-salle-de-bain", "assainissement"])
            + '<div class="menu-col span-4"><p class="t-label">Plombi Express</p>'
              '<a href="/urgence-plombier/">Urgence plomberie<span>Les gestes en attendant le plombier</span></a>'
              '<a href="/realisations/">Nos chantiers<span>Avant / après dans le Gard</span></a>'
              '<a href="/prestations/">Toutes les prestations<span>Les sept métiers en une page</span></a></div>'
            + '</div></div>')

def nav(current=None):
    items = "\n".join(
        f'      <div class="nav__item"><a class="nav__link" href="{h}"{" aria-current=\"page\"" if h == current else ""}>{w}{CHEV if h == "/prestations/" else ""}</a>{menu_prestations() if h == "/prestations/" else ""}</div>'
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
      <a class="btn-urg" href="{TEL}" aria-label="Urgence plomberie : appeler le {PHONE}"><span class="btn-urg__dot" aria-hidden="true"></span>Urgence</a>
      <a class="btn btn--primary" href="{MAIN_HREF}">Devis gratuit</a>
    </div>
    <a class="btn-urg btn-urg--m" href="{TEL}" aria-label="Urgence plomberie : appeler le {PHONE}"><span class="btn-urg__dot" aria-hidden="true"></span>Urgence</a>
    <button class="nav__toggle" type="button" aria-expanded="false" aria-label="Menu">
      <svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M2 5h14M2 13h14" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>
    </button>
  </div>
</header>
"""

def footer(close_h, close_line, photo="sdb-vasque"):
    serv = "".join(f'<li><a href="/{sl}/">{n}</a></li>' for sl, n in [("recherche-de-fuite", "Fuites"), ("debouchage-canalisation", "Débouchage"), ("chauffe-eau", "Chauffe-eau"), ("degat-des-eaux", "Dégât des eaux"), ("installation-sanitaire", "Sanitaires"), ("renovation-salle-de-bain", "Salles de bain"), ("assainissement", "Assainissement")])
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
        <div class="span-3 footer__col"><h3>Entreprise</h3><ul><li><a href="/notre-entreprise/">Notre entreprise</a></li><li><a href="/urgence-plombier/">Urgence</a></li><li><a href="/realisations/">Réalisations</a></li><li><a href="/faq/">Questions</a></li><li><a href="/contact/">Contact</a></li></ul></div>
      </div>
      <div class="footer__legal">
        <span>&copy; {YEAR} {BRAND} &nbsp; <a href="/mentions-legales/">Mentions légales</a> &nbsp; <a href="/confidentialite/">Confidentialité</a></span>
        <div class="socials"></div>
        <a class="credits" href="/credits/">Crédits photographiques</a>
      </div>
    </div>
  </div>
</footer>
<nav class="callbar" aria-label="Contact rapide">
  <a class="btn btn-urg actionbar__call" href="{TEL}">{PHONE_ICO} Appeler</a>
  <a class="btn btn--primary" href="{MAIN_HREF}">Devis en 1 minute</a>
</nav>
<script type="module" src="/assets/system.js"></script>
<script>(() => {{
  const nav = document.querySelector('header.nav');
  const bar = document.querySelector('.callbar'), hero = document.querySelector('main > .hero'), form = document.getElementById('demande');
  let formOn = false;
  if (bar && form && 'IntersectionObserver' in window) new IntersectionObserver(es => {{ formOn = es[0].isIntersecting; onScroll(); }}).observe(form);
  const onScroll = () => {{ nav && nav.classList.toggle('is-scrolled', scrollY > 8);
    if (bar) bar.classList.toggle('is-on', scrollY > (hero ? hero.offsetHeight * 0.6 : 300) && !formOn); }};
  addEventListener('scroll', onScroll, {{ passive: true }}); onScroll();
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window)) return;
  const SEL = '.section-head, .assur__head, .reel__head, .bento > .tile, .cards-grid > *, .gar__grid > *, .faq-acc > .qa, .rows > li, .promesse__non, .promesse__id, .promesse__sign, .links-cols, .zones-teaser, form';
  const run = () => {{
    const els = [...document.querySelectorAll('main > section:not(.hero) :is(' + SEL + ')')];
    if (!els.length) return;
    document.documentElement.classList.add('fx');
    const io = new IntersectionObserver(es => {{ for (const e of es) if (e.isIntersecting) {{ e.target.classList.add('in'); io.unobserve(e.target); }} }}, {{ rootMargin: '0px 0px -6% 0px', threshold: 0.05 }});
    els.forEach(el => {{ const sib = [...el.parentElement.children].filter(c => els.includes(c)); el.style.setProperty('--d', Math.min(sib.indexOf(el), 6) * 80 + 'ms'); io.observe(el); }});
  }};
  document.readyState === 'loading' ? addEventListener('DOMContentLoaded', run) : run();
}})();</script>

<script type="module" src="/assets/motion/motion.js"></script>
<script type="module" src="/assets/layout/layout.js"></script>
</body>
</html>
"""

def VIDEO(v="goutte"): return f"""<video class="hero__video" autoplay muted loop playsinline preload="auto" poster="/assets/video/{v}.jpg" aria-hidden="true" tabindex="-1">
          <source src="/assets/video/{v}.webm" type="video/webm"><source src="/assets/video/{v}.mp4" type="video/mp4"></video>
        <script>matchMedia('(prefers-reduced-motion: reduce)').matches && document.currentScript.previousElementSibling.removeAttribute('autoplay')</script>"""

# Vidéo de fond du header, choisie selon le sujet de la page
VID_SVC = {"recherche-de-fuite": "fuite", "debouchage-canalisation": "debouchage", "chauffe-eau": "chauffe-eau",
           "installation-sanitaire": "sanitaire", "degat-des-eaux": "degat", "renovation-salle-de-bain": "douche",
           "assainissement": "chasse"}
def hero(h1, lead, photo, float_title, crumbs="", second=(f"Appeler le {PHONE}", TEL), main=(MAIN, MAIN_HREF), video="goutte", proof=False):
    bg = f'<div class="hero__bg">{VIDEO(video)}</div>\n    '
    return f"""  <section class="hero hero--split hero--video{" hero--straddle" if proof else ""}" data-enter aria-labelledby="hero-h">
    {bg}<div class="wrap"><div class="hero-text grid hero__grid">
      <div class="hero__text span-5">
        {crumbs}<p class="hero__kicker">Dépannage {HOURS} dans tout le Gard</p>
        <h1 id="hero-h"{' style="font-size: clamp(34px, 4.2vw, 60px)"' if len(h1) > 40 else ""}>{E(h1)}</h1>
        <p class="hero__lead">{E(lead)}</p>
        <div class="btn-row">
          <a class="btn btn--primary" href="{main[1]}">{E(main[0])}{ARROW}</a>
          <a class="btn btn--secondary" href="{second[1]}">{E(second[0])}</a>
        </div>
        {hero_proof() if proof else ""}
      </div>
      <div class="hero__media span-6 start-7">
        {img(photo, cls="", lazy=False, extra=f' style="--ly-pos: {FOCUS.get(photo, "55% 50%")}"')}
        <div class="ly-float ly-float--br">
          <div class="ly-float__row"><span class="ly-live">Avant travaux</span></div>
          <div class="ly-float__title">{E(float_title)}</div>
        </div>
      </div>
    </div></div>
  </section>
"""

# Tarifs indicatifs TTC (main-d’œuvre, hors pièces), milieu de marché dans le Gard : à valider par l’entreprise.
PRIX = {"recherche-de-fuite": (149, "la recherche de fuite"), "debouchage-canalisation": (89, "le débouchage"),
        "chauffe-eau": (99, "le dépannage"), "installation-sanitaire": (149, "la pose d’un WC ou d’un lavabo"),
        "degat-des-eaux": (119, "la mise en sécurité"), "renovation-salle-de-bain": (None, "une rénovation complète"),
        "assainissement": (249, "la vidange ou le curage")}
PRIX_NOTE = "Tarifs indicatifs TTC, main-d’œuvre, hors pièces. Le prix exact est annoncé après le diagnostic, avant les travaux."
def euros(n): return f"{n:,}".replace(",", "\u202f") + "\u00a0€"
def prix_txt(slug): return f"Dès {euros(PRIX[slug][0])}" if PRIX[slug][0] else "Sur devis"
def prix_ttc(slug): return prix_txt(slug) + (" TTC" if PRIX[slug][0] else "")

def devis_href(slug="", commune=""):
    q = "&".join(x for x in (f"prestation={slug}" if slug else "", f"commune={quote(commune)}" if commune else "") if x)
    return f"/contact/{'?' + q if q else ''}#demande"

BENTO = [("recherche-de-fuite", "t-big", "Dépannage"), ("debouchage-canalisation", "t-sm", "Dépannage"), ("chauffe-eau", "t-sm", "Dépannage"),
         ("degat-des-eaux", "t-wide", "Urgence"), ("installation-sanitaire", "t-third", "Travaux"),
         ("renovation-salle-de-bain", "t-third", "Travaux"), ("assainissement", "t-third", "Travaux")]

def services_section(where="", photo="cles", h2="Prestations de plomberie", commune="", all_link=True):
    """Prestations en mosaïque : photo plein cadre, prix en pastille, devis et appel directs."""
    by = {x["slug"]: x for x in SERVICES}
    tiles = "\n".join(f"""        <article class="tile {cls}">
          {img("svc-" + sl, cls="tile__img", extra=f' style="object-position: {FOCUS.get("svc-" + sl, "50% 50%")}"')}
          <div class="tile__top"><span class="tile__cat">{cat}</span><span class="tile__prix" data-assumed>{f"dès <strong>{euros(PRIX[sl][0])}</strong>" if PRIX[sl][0] else "<strong>Sur devis</strong>"}</span></div>
          <div class="tile__body">
            <h3><a class="tile__link" href="/{sl}/">{E(by[sl]["nom"])}</a></h3>
            <p>{E(MENU_LINE[sl])}</p>
            <div class="tile__acts">
              <a class="btn btn--primary" href="{devis_href(sl, commune)}">Devis gratuit</a>
              <a class="tile__call" href="{TEL}" aria-label="Appeler le {PHONE} pour {E(by[sl]['nom'].lower())}">{PHONE_ICO}</a>
              <span class="tile__more" aria-hidden="true">Voir la prestation{ARROW}</span>
            </div>
          </div>
        </article>""" for sl, cls, cat in BENTO)
    return f"""  <section class="section section--prose" id="services" aria-labelledby="services-h">
    <div class="wrap">
      <div class="section-head section-head--split">
        <div><h2 id="services-h">{E(h2)}</h2><p>Choisissez votre problème. Devis gratuit en une minute, ou appel direct au {PHONE.replace(' ', '\u00a0')}.</p></div>
        {'<a class="btn btn--secondary" href="/prestations/">Toutes les prestations</a>' if all_link else ''}
      </div>
      <div class="bento">
{tiles}
      </div>
      <p class="prix-note">{PRIX_NOTE}</p>
    </div>
  </section>
"""

def realisations_section(h2="Nos chantiers en images", ks=(0, 1, 2, 3, 4, 5), line="Avant / après : quelques interventions réalisées par nos plombiers dans le Gard."):
    figs = "\n".join(f'        <figure class="chantier span-{12 // min(3, len(ks))}"><img src="/assets/img/chantiers/{CHANTIERS[k][0]}" alt="{E(CHANTIERS[k][1])}" loading="lazy"><figcaption>{E(CHANTIERS[k][1])}</figcaption></figure>'
                     for k in ks)
    return f"""  <section class="section section--prose ground-inverse" id="realisations" aria-labelledby="realisations-h">
    <div class="wrap">
      <div class="section-head section-head--split">
        <div><h2 id="realisations-h">{E(h2)}</h2><p>{E(line)}</p></div>
        <a class="btn btn--secondary" href="/realisations/">Voir tous nos chantiers</a>
      </div>
      <div class="grid cards-grid">
{figs}
      </div>
    </div>
  </section>
"""

STEP_T = (0, 3.375, 7.125, 10.875)   # début de chaque étape dans la vidéo montée (15 s en boucle)
def chapters_section():
    """Les 4 étapes en bandeau large : une vidéo montée (un plan par étape), le texte suit la vidéo."""
    src = tp("home", "Du premier appel")
    steps = src["h3"]
    tabs = "".join(f"""<li><button type="button" class="reel__tab{' is-on' if i == 0 else ''}" data-t="{STEP_T[i]}" aria-label="Étape {i + 1} : {E(t)}"><span class="reel__bar"><i></i></span><span class="reel__lab"><b>{i + 1}</b> {E(t)}</span></button></li>""" for i, (t, p) in enumerate(steps))
    caps = "".join(f"""<div class="reel__cap{' is-on' if i == 0 else ''}" data-i="{i}"><p class="reel__k">Étape {i + 1} sur 4</p><h3>{E(t)}</h3><p>{E(p)}</p></div>""" for i, (t, p) in enumerate(steps))
    return f"""  <section class="band-reel" id="intervention" aria-labelledby="intervention-h">
    <div class="reel">
      <video class="reel__video" autoplay muted loop playsinline preload="metadata" poster="/assets/video/etapes-v2.jpg" aria-hidden="true" tabindex="-1">
        <source src="/assets/video/etapes-v2.webm" type="video/webm"><source src="/assets/video/etapes-v2.mp4" type="video/mp4"></video>
      <div class="reel__shade" aria-hidden="true"></div>
      <div class="wrap reel__in">
        <div class="reel__head"><h2 id="intervention-h">Comment ça se passe</h2><p>{E(src["p"][0])}</p></div>
        <div class="reel__caps">{caps}</div>
        <ol class="reel__tabs">{tabs}</ol>
      </div>
    </div>
    <script>(() => {{
      const r = document.currentScript.previousElementSibling, v = r.querySelector('video'), T = {list(STEP_T)}, D = 15;
      const tabs = [...r.querySelectorAll('.reel__tab')], caps = [...r.querySelectorAll('.reel__cap')];
      let cur = 0;
      const show = i => {{ if (i === cur) return; cur = i; tabs.forEach((b, k) => b.classList.toggle('is-on', k === i)); caps.forEach((c, k) => c.classList.toggle('is-on', k === i)); }};
      const tick = () => {{ const t = v.currentTime; let i = 0; T.forEach((s, k) => {{ if (t >= s) i = k; }}); show(i);
        const end = T[i + 1] ?? D; tabs.forEach((b, k) => b.style.setProperty('--p', k < i ? 1 : k > i ? 0 : (t - T[i]) / (end - T[i]))); requestAnimationFrame(tick); }};
      tabs.forEach((b, k) => b.addEventListener('click', () => {{ v.currentTime = T[k] + 0.05; v.play().catch(() => {{}}); }}));
      if (matchMedia('(prefers-reduced-motion: reduce)').matches) {{ v.removeAttribute('autoplay'); v.pause(); r.classList.add('is-still'); }}
      else requestAnimationFrame(tick);
    }})();</script>
  </section>
"""

def faq_section(items, h2="Questions sur le dépannage", line="Les gestes à faire en attendant notre passage.", sid="questions", more=False):
    qa = "\n".join(f'        <details class="qa"{" open" if k == 0 else ""}><summary><h3>{E(q)}</h3><span class="qa__ico" aria-hidden="true"></span></summary><p>{a if "<span" in a else E(a)}</p></details>' for k, (q, a) in enumerate(items))
    return f"""  <section class="section" id="{sid}" aria-labelledby="{sid}-h">
    <div class="wrap grid grid--top">
      <div class="span-5 section-head">
        <h2 id="{sid}-h">{E(h2)}</h2>
        <p>{E(line)}</p>
        {'<p style="margin-top: var(--s-5)"><a class="link" href="/faq/">Toutes les questions fréquentes</a></p>' if more else ''}
      </div>
      <div class="faq-acc span-6 start-7">
{qa}
      </div>
    </div>
  </section>
"""

# Les demandes de devis sont envoyées par FormSubmit à la boîte de l’entreprise
FORM_EMAIL = "expressplombi@gmail.com"
SITE = "https://plombi-express-gard.netlify.app"
def form_section(commune="", photo="sdb-blanche", h2="Demande d’intervention", service=""):
    val = f' value="{E(commune)}"' if commune else ""
    opts = "".join(f'<option value="{E(x["nom"])}" data-slug="{x["slug"]}"{" selected" if x["slug"] == service else ""}>{E(x["nom"])}</option>' for x in SERVICES)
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
        <form class="form" name="demande" action="https://formsubmit.co/{FORM_EMAIL}" method="POST" data-sent="Votre demande d’intervention est envoyée. Nous vous rappelons pour fixer l’heure." novalidate>
          <input type="hidden" name="_subject" value="Nouvelle demande de devis {E(BRAND)}{(" – " + E(commune)) if commune else ""}">
          <input type="hidden" name="_next" value="{SITE}/merci/">
          <input type="hidden" name="_template" value="table">
          <input type="hidden" name="_captcha" value="false">
          <input type="hidden" name="source" value="{E(commune) or "Site Plombi Express"}">
          <p hidden><label>Ne pas remplir <input type="text" name="_honey" tabindex="-1" autocomplete="off"></label></p>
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
          <div class="field"><label for="f-presta">Prestation</label>
            <select id="f-presta" name="prestation"><option value="">Je ne sais pas encore</option>{opts}<option value="Autre">Autre demande</option></select></div>
          <div class="field"><label for="f-delai">Délai souhaité</label>
            <select id="f-delai" name="delai"><option>Urgent, aujourd’hui</option><option>Dans la semaine</option><option selected>Simple devis, pas pressé</option></select></div>
          <div class="field field--full"><label for="f-panne">Ce qui se passe</label>
            <textarea id="f-panne" name="panne" rows="4" required aria-describedby="f-panne-err"></textarea>
            <p class="field__error" id="f-panne-err" hidden>Décrivez la panne en une ou deux phrases.</p></div>
          <div class="btn-row"><button class="btn btn--primary" type="submit">{MAIN}</button></div>
          <p class="form__status" role="status" data-form-status></p>
          <p class="t-small muted">Devis gratuit et sans engagement. Nous rappelons pour convenir d’un créneau avant de nous déplacer.</p>
        </form>
        <script>(() => {{ const q = new URLSearchParams(location.search), f = document.currentScript.previousElementSibling;
          const sl = q.get('prestation'), c = q.get('commune');
          if (sl) {{ const o = f.querySelector('#f-presta option[data-slug="' + CSS.escape(sl) + '"]'); if (o) o.selected = true; }}
          if (c && !f.querySelector('#f-ville').value) f.querySelector('#f-ville').value = c; }})();</script>
      </div>
    </div>
  </section>
"""

def zones_teaser():
    src = tp("home", "Plombier à Nîmes")
    cards = "\n".join(f'        <a class="card zone-card span-4" href="/zones-intervention/#{s["id"]}"><h3>{E(t)}</h3><p>{E(p)}</p></a>'
                      for s, (t, p) in zip(SECTEURS, src["h3"]))
    return f"""  <section class="section section--prose ground-surface" id="zones" aria-labelledby="zones-h">
    <div class="wrap">
      <div class="section-head section-head--split">
        <div><h2 id="zones-h">Plombier dans les 350 communes du Gard</h2><p>{E(src["p"][0])}</p></div>
        <a class="btn btn--secondary" href="/zones-intervention/">Trouver ma commune</a>
      </div>
      <div class="grid cards-grid">
{cards}
      </div>
    </div>
  </section>
"""

def entreprise_teaser():
    src = tp("home", "Une entreprise de plomberie")
    rows = "\n".join("          " + li_row(t) for t in src["li"])
    return f"""  <section class="section section--prose" id="entreprise" aria-labelledby="entreprise-h">
    <div class="wrap grid grid--top">
      <div class="span-6 prose">
        <h2 id="entreprise-h">{E(src["h2"])}</h2>
        {"".join(f"<p>{E(p)}</p>" for p in src["p"])}
        <p><a class="link" href="/notre-entreprise/">Découvrir notre entreprise</a></p>
      </div>
      <div class="span-5 start-8">
        <h3 class="t-label" style="margin-bottom: var(--s-4)">Nos engagements</h3>
        <ul class="rows">
{rows}
        </ul>
      </div>
    </div>
  </section>
"""

def write(path, content):
    p = ROOT / path.strip("/") / "index.html" if not path.endswith(".html") else ROOT / path.strip("/")
    if path == "/": p = ROOT / "index.html"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")

# ---------------------------------------------------------------- contenu Teddy-ets (même entreprise : SOS RENOV)
def _typo(x):
    """Apostrophes typographiques dans les textes repris."""
    if isinstance(x, str): return x.replace("'", "’")
    if isinstance(x, list): return [_typo(v) for v in x]
    if isinstance(x, dict): return {k: _typo(v) for k, v in x.items()}
    return x
TS = _typo(json.load(open(ROOT / "data/services-teddy.json")))
TP = _typo(json.load(open(ROOT / "data/pages-teddy.json")))
LAST = {"ground": ""}
LINKS = {"notre page dégât des eaux": "/degat-des-eaux/", "comment fonctionne notre entreprise": "/notre-entreprise/",
         "toutes nos prestations": "/prestations/", "voyez toutes nos prestations": "/prestations/"}
def P(t):
    h = E(t)
    for k, u in LINKS.items():
        if k in h: h = h.replace(k, f'<a class="link" href="{u}">{k}</a>', 1)
    return h
def tp(page, h2start):
    return next(s for s in TP[page] if s["h2"].startswith(h2start))

# noms et lignes de la page d'accueil de Teddy
for s, (nom, ligne) in zip(SERVICES, tp("home", "Nos interventions")["h3"]):
    s["nom"], s["ligne"] = nom, ligne
    s["h1"], s["lead"] = TS[s["slug"]]["h1"], TS[s["slug"]]["lead"]

CHANTIERS = [
    ("douche-italienne-avant-apres.jpg", "Douche à l’italienne : avant / après"),
    ("salle-de-bain-renovation-complete.jpg", "Salle de bain rénovée de A à Z : avant / après"),
    ("wc-avant-apres.jpg", "WC et lave-mains : avant / après"),
    ("chauffe-eau-avant-apres.jpg", "Remplacement d’un chauffe-eau : avant / après"),
    ("douche-panneaux-avant-apres.jpg", "Douche modernisée : avant / après"),
    ("salle-de-bain-double-vasque.jpg", "Salle de bain avec double vasque"),
]
CHANTIERS_PAR_SERVICE = {"chauffe-eau": [3], "installation-sanitaire": [2, 4], "renovation-salle-de-bain": [0, 1, 5]}

ASSUREURS = [
    [("euro-assurance", "Euro Assurance"), ("mgen", "MGEN"), ("allianz", "Allianz"), ("sogessur", "Sogessur"), ("assu-2000", "Assu 2000"),
     ("april", "April"), ("hiscox-assurances", "Hiscox Assurances"), ("lolivier-assurance", "L’olivier Assurance"), ("acheel", "Acheel"),
     ("lovys", "Lovys"), ("luko", "Luko"), ("leocare", "Leocare"), ("amaguiz", "Amaguiz"), ("direct-assurance", "Direct Assurance"), ("gan-assurances", "Gan Assurances")],
    [("macsf", "MACSF"), ("la-mae", "La MAE"), ("thelem-assurances", "Thélem assurances"), ("ag2r-la-mondiale", "AG2R La Mondiale"), ("swiss-life", "Swiss Life"),
     ("abeille-assurances", "Abeille Assurances"), ("covea", "Covéa"), ("banque-populaire", "Banque Populaire"), ("caisse-epargne", "Caisse d’Épargne"),
     ("la-banque-postale-assurances", "La Banque Postale Assurances"), ("cic-assurances", "CIC Assurances"), ("credit-mutuel", "Crédit Mutuel"),
     ("lcl", "LCL"), ("societe-generale-assurances", "Société Générale Assurances"), ("bnp-paribas", "BNP Paribas")],
]

def assurances_band():
    """Bandeau des assureurs : deux rangées de logos qui défilent en sens contraire (arrêt au survol, figées si mouvement réduit)."""
    def row(items, rev):
        logos = "".join(f'<span class="assur__logo"{" aria-hidden=\"true\"" if dup else ""}><img src="/assets/img/assurances/{f}.png" alt="{"" if dup else E(n)}" loading="lazy" width="156" height="56"></span>'
                        for dup in (False, True) for f, n in items)
        return f'<div class="assur__row{" assur__row--rev" if rev else ""}"><div class="assur__move">{logos}</div></div>'
    intro = tp("home", "Une facture reconnue")["p"]
    return f"""  <section class="band-assur" id="assurances" aria-labelledby="assurances-h">
    <div class="wrap"><div class="assur__head">
      <h2 id="assurances-h">Une facture reconnue par votre assureur</h2>
      <p>{E(intro[0])}</p>
    </div></div>
    <div class="assur__rows">
      {row(ASSUREURS[0], False)}
      {row(ASSUREURS[1], True)}
    </div>
    <div class="wrap"><p class="assur__note">{E(intro[1])}</p></div>
  </section>
"""


GARANTIES = [('10 ans d’expérience en plomberie', '<circle cx="12" cy="8" r="6"></circle><path d="M15.48 12.89 17 22l-5-3-5 3 1.52-9.11"></path>'), ('Assurance décennale & RC professionnelle', '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"></path>'), ('Devis annoncé avant toute intervention', '<path d="M9 11l3 3L22 4"></path><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"></path>'), ('Disponible 7j/7, y compris le week-end', '<circle cx="12" cy="12" r="10"></circle><polyline points="12 6 12 12 16 14"></polyline>'), ('Entreprise assurée, plombiers expérimentés', '<rect x="3" y="11" width="18" height="10" rx="2"></rect><path d="M7 11V7a5 5 0 0 1 10 0v4"></path>'), ('Devis gratuit, sans engagement', '<path d="M12.586 2.586A2 2 0 0 0 11.172 2H4a2 2 0 0 0-2 2v7.172a2 2 0 0 0 .586 1.414l8.704 8.704a2.426 2.426 0 0 0 3.42 0l6.58-6.58a2.426 2.426 0 0 0 0-3.42z"></path><circle cx="7.5" cy="7.5" r=".5" fill="currentColor"></circle>'), ('Intervention à Nîmes et dans tout le Gard (30)', '<path d="M13 2 3 14h9l-1 8 10-12h-9l1-8Z"></path>'), ('Facture détaillée pour votre assurance', '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><path d="M14 2v6h6M8 13h8M8 17h5"></path>')]
PHONE_ICO = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M13.832 16.568a1 1 0 0 0 1.213-.303l.355-.465A2 2 0 0 1 17 15h3a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2A18 18 0 0 1 2 4a2 2 0 0 1 2-2h3a2 2 0 0 1 2 2v3a2 2 0 0 1-.8 1.6l-.468.351a1 1 0 0 0-.292 1.233 14 14 0 0 0 6.392 6.384"/></svg>'

def urgence_strip():
    """Bandeau urgence (comme sur Teddy-ets) : les urgences courantes, que faire, appeler."""
    chips = "".join(f'<a class="alert__chip" href="{u}">{E(t)}</a>' for t, u in [("Fuite d’eau", "/urgence-plombier/"), ("Dégât des eaux", "/degat-des-eaux/"),
                                                                              ("WC bouché", "/debouchage-canalisation/"), ("Chauffe-eau qui fuit", "/chauffe-eau/")])
    return f"""  <section class="alert-strip" aria-label="Urgence plomberie">
    <div class="wrap alert__layout">
      <div class="alert__text">
        <p class="alert__title"><span class="alert__pulse" aria-hidden="true"></span>Une urgence plomberie ?</p>
        <div class="alert__chips">{chips}</div>
      </div>
      <div class="alert__actions">
        <a class="alert__link" href="/urgence-plombier/">Que faire maintenant{ARROW}</a>
        <a class="btn alert__call" href="{TEL}">{PHONE_ICO} Appeler</a>
      </div>
    </div>
  </section>
"""

def garanties_strip():
    items = "".join(f'<div class="gar__pt"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{i}</svg><span>{E(t)}</span></div>'
                    for t, i in GARANTIES)
    return f"""  <section class="gar-strip" aria-label="Garanties et engagements">
    <div class="wrap gar__grid">{items}</div>
  </section>
"""

def confiance_strip(urgence=True):
    return assurances_band() + (urgence_strip() if urgence else "") + garanties_strip()

ICONS = {
    "exp": '<path d="M12 2l2.9 6.1 6.6.8-4.9 4.5 1.3 6.6L12 16.8 6.1 20l1.3-6.6L2.5 8.9l6.6-.8z"/>',
    "une": '<path d="M20 13c0 5-3.5 7.5-7.7 9a1 1 0 0 1-.6 0C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.2-2.7a1.2 1.2 0 0 1 1.6 0C14.5 3.8 17 5 19 5a1 1 0 0 1 1 1z"/>',
    "prix": '<path d="M9 11l3 3L22 4"/><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/>',
    "facture": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h5"/>',
}
def icon(k):
    return f'<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[k]}</svg>'


PROMESSE_OUI = [
    ("Le prix avant les travaux", "Le plombier fait le diagnostic, vous explique ce qu’il a trouvé et vous donne le prix. Rien ne commence sans votre accord."),
    ("Un devis écrit au-delà de 150 €", "Comme le prévoit la réglementation du dépannage à domicile, vous le recevez avant le début des travaux, et vous avez le temps de le lire."),
    ("La réparation qui suffit", "Si un joint ou un raccord règle le problème, on change le joint. Si un remplacement s’impose, on vous montre pourquoi."),
    ("Un logement respecté", "Sols et meubles protégés, ouvertures limitées au strict nécessaire, pièce nettoyée avant de partir."),
    ("Une facture détaillée", "Pièces, main-d’œuvre, origine de la panne : tout y est écrit, pour vous et pour votre assureur."),
    ("Le même numéro après", "Une question, un souci dans les jours qui suivent : vous rappelez le 07\u00a054\u00a086\u00a049\u00a039 et c’est la même entreprise qui répond."),
]
PROMESSE_NON = [
    "Vous faire payer avant que le travail soit fait.",
    "Vous pousser à signer dans l’urgence, sur le pas de la porte.",
    "Casser un mur ou un carrelage sans vous avoir montré pourquoi.",
    "Changer un appareil qui se répare.",
    "Envoyer un sous-traitant que vous ne connaissez pas.",
]

def promesse_section(sid="promesse"):
    """Engagements écrits : ce que nous faisons, ce que nous ne ferons jamais, et l’identité vérifiable de l’entreprise."""
    oui = "\n".join(f'          <li><span class="rows__name">{E(t)}</span><p>{E(p)}</p></li>' for t, p in PROMESSE_OUI)
    non = "\n".join(f'          <li><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"/></svg><span>{E(t)}</span></li>' for t in PROMESSE_NON)
    LAST["ground"] = ""
    return f"""  <section class="section section--prose" id="{sid}" aria-labelledby="{sid}-h">
    <div class="wrap">
      <div class="section-head promesse__head">
        <h2 id="{sid}-h">Nos engagements, noir sur blanc</h2>
        <p>Le dépannage à domicile a mauvaise réputation, et souvent à raison : prix gonflés, travaux inutiles, paiement exigé d’avance. Voici, par écrit, ce que vous pouvez attendre de nous à chaque intervention, et ce que nous ne ferons jamais.</p>
      </div>
      <div class="grid grid--top promesse__grid">
        <div class="span-7">
          <h3 class="promesse__label">Ce que nous faisons, à chaque fois</h3>
          <ul class="rows promesse__oui">
{oui}
          </ul>
        </div>
        <div class="span-5 promesse__non-box">
          <h3 class="promesse__label">Ce que nous ne ferons jamais</h3>
          <ul class="promesse__non">
{non}
          </ul>
          <p class="promesse__sign">Si l’une de ces règles n’est pas respectée chez vous, appelez-nous : la direction reprend le dossier.</p>
        </div>
      </div>
      <div class="promesse__id">
        <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/></svg>
        <p><strong>Une entreprise que vous pouvez vérifier.</strong> {BRAND} est le nom commercial de SOS RENOV, SASU immatriculée au Registre national des entreprises, SIRET 102 042 009 00013, siège 22 rue Canteduc à Nîmes. Assurance décennale et responsabilité civile professionnelle. <a class="link" href="/mentions-legales/">Mentions légales</a></p>
      </div>
    </div>
  </section>
"""

VERIF = [
    ("Notre immatriculation", "SOS RENOV, SIREN 102\u00a0042\u00a0009 : notre fiche est publique sur l’Annuaire des entreprises de l’État, avec notre date de création et notre activité.",
     ("Voir la fiche officielle", "https://annuaire-entreprises.data.gouv.fr/entreprise/102042009")),
    ("Notre adresse", "22 rue Canteduc, 30000 Nîmes. Une vraie adresse dans le Gard, pas une boîte postale ni un standard à l’autre bout de la France.", None),
    ("Notre assurance", "Décennale et responsabilité civile professionnelle. Les références figurent sur nos devis et nos factures, comme la loi le demande. Demandez l’attestation, nous vous l’envoyons.", None),
    ("Le prix, par écrit", "Au téléphone, une fourchette honnête. Sur place, le devis écrit avant les travaux : vous pouvez le comparer, le refuser ou prendre le temps d’y réfléchir.", None),
    ("Vos garanties", "Selon les travaux, vous êtes couvert par les garanties prévues par la loi : parfait achèvement, biennale, décennale. Gardez la facture, c’est votre preuve.", None),
]
DOUTEUX = [
    "Un prospectus « numéros d’urgence » dans la boîte aux lettres, aux couleurs de la mairie ou d’un service public.",
    "Aucun prix au téléphone, seulement un « on verra sur place ».",
    "Pas de devis écrit, ou un devis à signer tout de suite « pour bloquer le créneau ».",
    "Un paiement demandé avant les travaux, souvent en espèces.",
    "Une pièce « introuvable » qui oblige à tout remplacer, aujourd’hui même.",
    "Ni adresse, ni numéro SIRET sur le devis ou la facture.",
]
WARN_ICO = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><path d="M12 9v4M12 17h.01"/></svg>'

def verifier_section(sid="verifier"):
    """Écrit de confiance : ce que le client peut vérifier lui-même, et les signes d’un dépanneur douteux."""
    rows = "\n".join(f'''          <li><span class="rows__name">{E(t)}</span><p>{E(p)}{f' <a class="verif__link" href="{l[1]}" rel="noopener">{E(l[0])}</a>' if l else ""}</p></li>''' for t, p, l in VERIF)
    bad = "\n".join(f'          <li>{WARN_ICO}<span>{E(x)}</span></li>' for x in DOUTEUX)
    LAST["ground"] = ""
    return f"""  <section class="section section--prose" id="{sid}" aria-labelledby="{sid}-h">
    <div class="wrap">
      <div class="section-head promesse__head">
        <h2 id="{sid}-h">Ne nous croyez pas sur parole : vérifiez</h2>
        <p>Un plombier sérieux n’a rien à cacher. Avant même d’appeler, vous pouvez contrôler qui nous sommes. Et si un autre dépanneur sonne chez vous, voici comment repérer ceux qu’il vaut mieux laisser à la porte.</p>
      </div>
      <div class="grid grid--top promesse__grid">
        <div class="span-7">
          <h3 class="promesse__label">Ce que vous pouvez vérifier vous-même</h3>
          <ul class="rows promesse__oui">
{rows}
          </ul>
        </div>
        <div class="span-5 promesse__non-box">
          <h3 class="promesse__label">Les signes d’un dépanneur douteux</h3>
          <ul class="promesse__non verif__bad">
{bad}
          </ul>
          <p class="promesse__sign">Le bon réflexe : ne rien signer sur le pas de la porte. Un vrai professionnel accepte que vous preniez le temps de comparer.</p>
        </div>
      </div>
    </div>
  </section>
"""

def assur_logos():
    """Une rangée de logos d’assureurs qui défile (arrêt au survol)."""
    items = ASSUREURS[0] + ASSUREURS[1]
    logos = "".join(f'<span class="assur__logo"{" aria-hidden=\"true\"" if dup else ""}><img src="/assets/img/assurances/{f}.png" alt="{"" if dup else E(n)}" loading="lazy" width="156" height="56"></span>'
                    for dup in (False, True) for f, n in items)
    return f'<div class="assur__rows"><div class="assur__row"><div class="assur__move">{logos}</div></div></div>'

def confiance_block(sid="confiance", douteux=False, assur=True):
    """Bloc confiance unique : engagements, ce qu’on ne fait jamais, ce que vous pouvez vérifier, assureurs (et, au besoin, les signes d’un dépanneur douteux)."""
    oui = "\n".join(f'          <li><span class="rows__name">{E(t)}</span><p>{E(p)}</p></li>' for t, p in PROMESSE_OUI)
    x = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>'
    non = "\n".join(f'          <li>{x}<span>{E(t)}</span></li>' for t in PROMESSE_NON)
    verif = "\n".join(f"""          <div class="verif__card"><h4>{E(t)}</h4><p>{E(p)}</p>{f'<a class="verif__link" href="{l[1]}" rel="noopener">{E(l[0])}</a>' if l else ""}</div>"""
                      for t, p, l in (VERIF[1], VERIF[2], VERIF[4]))
    bad = ""
    if douteux:
        items = "\n".join(f'            <li>{WARN_ICO}<span>{E(t)}</span></li>' for t in DOUTEUX)
        bad = f"""
      <div class="promesse__non-box douteux">
        <h3 class="promesse__label">Les signes d’un dépanneur douteux</h3>
        <ul class="promesse__non douteux__list">
{items}
        </ul>
        <p class="promesse__sign">Le bon réflexe : ne rien signer sur le pas de la porte. Un vrai professionnel accepte que vous preniez le temps de comparer.</p>
      </div>"""
    LAST["ground"] = ""
    return f"""  <section class="section section--prose band-trust" id="{sid}" aria-labelledby="{sid}-h">
    <div class="wrap">
      <div class="section-head promesse__head">
        <h2 id="{sid}-h">Pourquoi nous faire confiance</h2>
        <p>Le dépannage à domicile a mauvaise réputation, et souvent à raison : prix gonflés, travaux inutiles, paiement exigé d’avance. Voici, par écrit, ce que vous pouvez attendre de nous, et comment le vérifier.</p>
      </div>
      <div class="grid grid--top promesse__grid">
        <div class="span-7">
          <h3 class="promesse__label">Ce que nous faisons, à chaque fois</h3>
          <ul class="rows promesse__oui">
{oui}
          </ul>
        </div>
        <div class="span-5 promesse__non-box">
          <h3 class="promesse__label">Ce que nous ne ferons jamais</h3>
          <ul class="promesse__non">
{non}
          </ul>
          <p class="promesse__sign">Si l’une de ces règles n’est pas respectée chez vous, appelez-nous : la direction reprend le dossier.</p>
        </div>
      </div>
      <h3 class="promesse__label trust__sub">Ne nous croyez pas sur parole : vérifiez</h3>
      <div class="verif__cols">
{verif}
      </div>{bad}
    </div>
    {f'''<div class="trust__assur">
      <p class="wrap trust__assur-label">Nos factures ont déjà été prises en charge par ces assureurs</p>
      {assur_logos()}
    </div>''' if assur else ""}
  </section>
"""

GARANTIES_HERO = [("Devis gratuit", 2), ("7j/7, week-end compris", 3), ("Assurance décennale", 1), ("Facture pour l’assurance", 7)]
def hero_proof():
    items = "".join(f'<li><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{GARANTIES[k][1]}</svg>{E(t)}</li>' for t, k in GARANTIES_HERO)
    return f'<ul class="hero__proof">{items}</ul>'

def confiance_section(sid="confiance", ground=None, h2="Pourquoi nous faire confiance"):
    if ground is None:
        ground = "" if LAST["ground"] == "ground-surface" else "ground-surface"
    LAST["ground"] = ""
    src = tp("entreprise", "Pourquoi nous faire confiance")
    cards = "\n".join(f'        <div class="card trust span-3">{icon(k)}<h3>{E(t)}</h3><p>{E(p)}</p></div>'
                      for k, (t, p) in zip(("exp", "une", "prix", "facture"), src["h3"]))
    return f"""  <section class="section section--prose {ground}" id="{sid}" aria-labelledby="{sid}-h">
    <div class="wrap">
      <div class="section-head"><h2 id="{sid}-h">{E(h2)}</h2><p>{E(src["p"][0])}</p></div>
      <div class="grid">
{cards}
      </div>
    </div>
  </section>
"""

def li_row(t):
    if " : " in t:
        a, b = t.split(" : ", 1)
        if len(a) < 70:
            return f'<li><span class="rows__name">{E(a[0].upper() + a[1:])}</span><p>{E(b[0].upper() + b[1:])}</p></li>'
    if ". " in t[:80] and t.index(". ") < 70:
        a, b = t.split(". ", 1)
        return f'<li><span class="rows__name">{E(a)}</span><p>{E(b)}</p></li>'
    return f'<li><p>{E(t[0].upper() + t[1:])}</p></li>'

SKIP = ("Pourquoi nous faire confiance", "Même en urgence", "Vos questions", "Questions fréquentes", "Nous pouvons aussi", "Une fuite, une panne",
        "Une facture reconnue", "Une urgence plomberie", "Vous avez une autre question")
CTA_LINES = ("Un seul numéro pour Nîmes", "7j/7 · Devis", "Voir tous nos chantiers", "Découvrez aussi", "Appelez-nous : conseils immédiats")

TOC = []
def page_index(items):
    """Barre « Sur cette page » : accès direct aux parties d’une page longue (collante sous le menu)."""
    links = "".join(f'<a href="#{i}">{E(t)}</a>' for i, t in items)
    return f"""  <nav class="page-index" aria-label="Sur cette page"><div class="wrap"><span>Sur cette page</span><div class="page-index__links">{links}</div></div></nav>
"""

def short(h2):
    for a, b in [("Les signes", "Signes"), ("Comment", "Intervention"), ("Combien", "Prix"), ("Pourquoi", "Confiance"), ("Les bons réflexes, tout de suite", "Bons réflexes"),
                 ("Les pannes", "Pannes"), ("Réparer ou remplacer", "Réparer ou remplacer"), ("Ce que nous installons", "Ce que nous installons"),
                 ("Vos projets", "Projets"), ("Nos interventions en", "Interventions"), ("Exemples de chantiers", "Chantiers"), ("Quelle est votre urgence", "Votre urgence")]:
        if h2.startswith(a): return b
    return None

def prose_sections(secs, photos, prefix):
    """Sections de contenu reprises de Teddy : liste à droite, texte seul en deux colonnes, cartes h3, photos de chantiers."""
    secs = [s for s in secs if not s["h2"].startswith(SKIP)]
    out, i, n, ph = [], 0, 0, 0
    while i < len(secs):
        s = secs[i]
        ground = " ground-surface" if n % 2 else ""
        sid = f"{prefix}-{n + 1}"
        if short(s["h2"]): TOC.append((sid, short(s["h2"])))
        ps = [p for p in s["p"] if not p.startswith(CTA_LINES)]
        if s.get("h3"):
            body_ps = [p for p in ps if p not in [b for _, b in s["h3"]] and not p.startswith("En attendant")]
            extra = [p[len("En attendant"):] for p in ps if p.startswith("En attendant")]
            cards = "\n".join(f'        <div class="card span-{4 if len(s["h3"]) % 3 == 0 else 3}"><h3>{E(t)}</h3><p>{E(p)}</p>'
                              + (f'<p class="t-small muted"><strong>En attendant :</strong> {E(extra[k])}</p>' if k < len(extra) else "") + '</div>'
                              for k, (t, p) in enumerate(s["h3"]))
            out.append(f"""  <section class="section section--prose{ground}" id="{sid}" aria-labelledby="{sid}-h">
    <div class="wrap">
      <div class="section-head"><h2 id="{sid}-h">{E(s["h2"])}</h2>{"".join(f"<p>{E(p)}</p>" for p in body_ps[:1])}</div>
      <div class="grid cards-grid">
{cards}
      </div>
    </div>
  </section>
""")
        elif "chantiers" in s["h2"].lower():
            figs = "".join(f'<figure class="chantier span-{12 // max(2, len(photos.get("chantiers", [])))}"><img src="/assets/img/chantiers/{CHANTIERS[k][0]}" alt="{E(CHANTIERS[k][1])}" loading="lazy"><figcaption>{E(CHANTIERS[k][1])}</figcaption></figure>'
                           for k in photos.get("chantiers", []))
            out.append(f"""  <section class="section section--prose{ground}" id="{sid}" aria-labelledby="{sid}-h">
    <div class="wrap">
      <div class="section-head"><h2 id="{sid}-h">{E(s["h2"])}</h2><p>Des interventions de ce type réalisées par nos plombiers. <a class="link" href="/realisations/">Voir tous nos chantiers</a></p></div>
      <div class="grid">{figs}</div>
    </div>
  </section>
""")
        elif s["li"]:
            tag = "ol" if s["h2"].startswith(("Comment", "Le déroulé")) or "déroule" in s["h2"] else "ul"
            rows = "\n".join("          " + li_row(t) for t in s["li"])
            out.append(f"""  <section class="section section--prose{ground}" id="{sid}" aria-labelledby="{sid}-h">
    <div class="wrap grid grid--top">
      <div class="span-5 section-head prose">
        <h2 id="{sid}-h">{E(s["h2"])}</h2>
        {"".join(f"<p>{P(p)}</p>" for p in ps)}
      </div>
      <{tag} class="rows{" rows--steps" if tag == "ol" else ""} span-6 start-7">
{rows}
      </{tag}>
    </div>
  </section>
""")
        else:
            if s["h2"].startswith("Combien") and photos.get("slug") in PRIX:
                ps = [f"{prix_txt(photos['slug'])} TTC pour {PRIX[photos['slug']][1]} (main-d’œuvre, hors pièces)." if PRIX[photos['slug']][0] else f"Sur devis pour {PRIX[photos['slug']][1]} : chaque projet est chiffré après une visite gratuite, prix ferme avant travaux."] + ps
            nxt = secs[i + 1] if i + 1 < len(secs) else None
            if nxt and not (nxt["li"] or nxt.get("h3") or "chantiers" in nxt["h2"].lower()):
                ps2 = [p for p in nxt["p"] if not p.startswith(CTA_LINES)]
                out.append(f"""  <section class="section section--prose{ground}" id="{sid}" aria-labelledby="{sid}-h">
    <div class="wrap grid grid--top">
      <div class="span-6 prose"><h2 id="{sid}-h">{E(s["h2"])}</h2>{"".join(f"<p>{P(p)}</p>" for p in ps)}</div>
      <div class="span-6 prose"><h2>{E(nxt["h2"])}</h2>{"".join(f"<p>{P(p)}</p>" for p in ps2)}</div>
    </div>
  </section>
""")
                i += 1
            else:
                k = photos["cycle"][ph % len(photos["cycle"])]; ph += 1
                out.append(f"""  <section class="section section--prose{ground}" id="{sid}" aria-labelledby="{sid}-h">
    <div class="wrap grid grid--top">
      <div class="span-6 prose"><h2 id="{sid}-h">{E(s["h2"])}</h2>{"".join(f"<p>{P(p)}</p>" for p in ps)}</div>
      <figure class="pl-photo span-5 start-8" style="--pl-r: 0.8">{img(k, cls="")}</figure>
    </div>
  </section>
""")
        LAST["ground"] = ground.strip()
        i += 1; n += 1
    return "".join(out)

def faq_of(secs):
    return [tuple(q) for s in secs for q in s["faq"]]

# ---------------------------------------------------------------- pages
CLOSE = ("Une fuite ou un WC bouché ?", f"Devis gratuit, prix annoncé avant travaux. Plombiers joignables {HOURS} au {PHONE}.")

HOME_FAQ = [tuple(q) for q in tp("home", "Avant d")["faq"]]
SVC_PHOTOS = {"recherche-de-fuite": ["fuite", "tuyaux", "devis"], "debouchage-canalisation": ["hero", "tuyaux", "cles"],
              "chauffe-eau": ["robinet", "devis", "tuyaux"], "installation-sanitaire": ["sdb-vasque", "robinet", "cles"],
              "degat-des-eaux": ["fuite", "devis", "tuyaux"], "renovation-salle-de-bain": ["sdb-grise", "sdb-bois", "devis"],
              "assainissement": ["tuyaux", "cles", "devis"]}

def page_home():
    body = (head(f"{BRAND} : plombier à Nîmes et dans tout le Gard, 7j/7",
                 "Plombier à Nîmes et dans les 350 communes du Gard : fuite, débouchage, chauffe-eau, dégât des eaux, salle de bain, assainissement. Prix annoncé avant travaux, facture pour l’assurance.",
                 "/", moment=False, ld={"faq": HOME_FAQ[:6]})
            + nav() + '<main id="top">\n'
            + hero("Plombier à Nîmes et dans tout le Gard, 7 jours sur 7",
                   "Fuite d’eau, canalisation bouchée, chauffe-eau en panne : un seul numéro, et c’est le plombier de notre équipe le plus proche de chez vous qui intervient. Prix annoncé avant travaux.",
                   "hero", "Devis gratuit, prix annoncé avant travaux", proof=True)
            + assurances_band()
            + services_section(h2="De quoi avez-vous besoin ?")
            + urgence_strip()
            + chapters_section()
            + confiance_block(assur=False)
            + realisations_section()
            + faq_section(HOME_FAQ[:6], h2="Avant d’appeler", line="Les questions qu’on nous pose le plus souvent.", more=True)
            + form_section()
            + "</main>\n" + footer(*CLOSE))
    write("/", body)

def page_service(s):
    t = TS[s["slug"]]
    others = [o for o in SERVICES if o is not s]
    links = "".join(f'<li><a href="/{o["slug"]}/">{E(o["nom"])}</a></li>' for o in others)
    autres = f"""  <section class="section section--prose" id="autres" aria-labelledby="autres-h">
    <div class="wrap grid grid--top">
      <div class="span-5 section-head"><h2 id="autres-h">Nous pouvons aussi vous aider pour</h2><p>Le même plombier peut traiter plusieurs problèmes lors d’un seul passage.</p></div>
      <ul class="links-cols span-6 start-7" style="columns: 2 220px">{links}</ul>
    </div>
  </section>
"""
    faq = faq_of(t["sections"])
    crumbs = [("Prestations", "/prestations/"), (s["nom"], f"/{s['slug']}/")]
    photos = {"slug": s["slug"], "cycle": SVC_PHOTOS[s["slug"]], "chantiers": CHANTIERS_PAR_SERVICE.get(s["slug"], [])}
    TOC.clear()
    prose = prose_sections(t["sections"], photos, "s")
    toc = TOC + [("questions", "Questions"), ("demande", "Devis gratuit"), ("autres", "Autres prestations")]
    body = (head(f"{s['nom']} à Nîmes et dans le Gard | {BRAND}", t["lead"], f"/{s['slug']}/", moment=False,
                 ld={"crumbs": crumbs, "faq": faq, "service": s["nom"]})
            + nav("/prestations/") + '<main id="top">\n'
            + hero(t["h1"], t["lead"], "svc-" + s["slug"], f"{prix_ttc(s['slug'])}, prix exact annoncé avant travaux" if PRIX[s['slug']][0] else "Sur devis, visite et chiffrage gratuits", crumbs_html(crumbs), video=VID_SVC[s["slug"]], main=("Demander un devis gratuit", "#demande"))
            + page_index(toc)
            + urgence_strip()
            + prose
            + confiance_block()
            + faq_section(faq, h2="Vos questions fréquentes", line=f"{s['nom']} : les réponses courtes avant de nous appeler.")
            + form_section(service=s["slug"], h2="Demande de devis gratuit") + autres
            + "</main>\n" + footer(*CLOSE))
    write(f"/{s['slug']}/", body)

def tarifs_section():
    rows = "\n".join(f'          <li><a class="rows__name" href="/{x["slug"]}/">{E(x["nom"])}</a><p>{E(PRIX[x["slug"]][1][0].upper() + PRIX[x["slug"]][1][1:])}</p><span class="rows__value">{prix_ttc(x["slug"])}</span></li>' for x in SERVICES)
    return f"""  <section class="section section--prose ground-surface" id="tarifs" aria-labelledby="tarifs-h">
    <div class="wrap grid grid--top">
      <div class="span-5 section-head">
        <h2 id="tarifs-h">Nos tarifs indicatifs</h2>
        <p>Pour vous donner un ordre d’idée avant d’appeler. {PRIX_NOTE} Le devis est gratuit.</p>
        <p style="margin-top: var(--s-5)"><a class="btn btn--primary" href="{devis_href()}">Demander un devis gratuit</a></p>
      </div>
      <ul class="rows rows--prix span-6 start-7" data-assumed>
{rows}
      </ul>
    </div>
  </section>
"""

def page_prestations():
    crumbs = [("Prestations", "/prestations/")]
    body = (head(f"Prestations de plomberie à Nîmes et dans le Gard | {BRAND}",
                 "Recherche de fuite, débouchage, chauffe-eau, installation sanitaire, dégât des eaux, rénovation de salle de bain et assainissement dans tout le Gard.",
                 "/prestations/", moment=False, ld={"crumbs": crumbs}) + nav("/prestations/") + '<main id="top">\n'
            + hero("Prestations de plomberie dans le Gard",
                   "Sept métiers de la plomberie, du dépannage urgent à la salle de bain refaite. Chaque prestation a sa page : les signes à surveiller, comment intervient le plombier, le prix et l’assurance.",
                   "cles", "Devis gratuit, prix annoncé avant travaux", crumbs_html(crumbs), second=("Voir les zones", "/zones-intervention/"), video="plombier")
            + urgence_strip()
            + services_section(photo="robinet", h2="Nos sept prestations", all_link=False) + tarifs_section() + chapters_section() + confiance_block() + form_section()
            + "</main>\n" + footer(*CLOSE))
    write("/prestations/", body)

def page_urgence():
    secs = TP["urgence"]
    faq = faq_of(secs)
    crumbs = [("Urgence plomberie", "/urgence-plombier/")]
    TOC.clear()
    prose = prose_sections(secs, {"cycle": ["svc-debouchage-canalisation", "tuyaux"]}, "u")
    body = (head(f"Plombier en urgence à Nîmes et dans le Gard, 7j/7 | {BRAND}",
                 "Fuite, canalisation éclatée, WC qui déborde, dégât des eaux : les gestes à faire tout de suite et un plombier de votre secteur, 7 jours sur 7 dans le Gard.",
                 "/urgence-plombier/", moment=False, ld={"crumbs": crumbs, "faq": faq}) + nav("/urgence-plombier/") + '<main id="top">\n'
            + hero("Plombier en urgence dans le Gard, 7 jours sur 7",
                   "Une fuite qui ne s’arrête pas, une canalisation éclatée, un WC qui déborde : coupez l’eau, puis appelez. Nous vous guidons au téléphone et envoyons le plombier le plus proche.",
                   "svc-degat-des-eaux", "Prix annoncé, même en urgence", crumbs_html(crumbs), video="urgence")
            + page_index([("u-1", "4 gestes"), ("u-2", "Votre urgence"), ("u-3", "Intervention"), ("u-4", "Prix"), ("questions", "Questions"), ("demande", "Demande")])
            + prose
            + confiance_block(douteux=True)
            + faq_section(faq, h2="Questions fréquentes sur les urgences", line="Délai, prix le week-end, robinet d’arrêt, assurance.")
            + form_section()
            + "</main>\n" + footer("Une urgence plomberie ?", f"Conseils immédiats au {PHONE}, puis le plombier le plus proche, partout dans le Gard."))
    write("/urgence-plombier/", body)

def page_entreprise():
    secs = TP["entreprise"]
    faq = faq_of(secs)
    crumbs = [("Notre entreprise", "/notre-entreprise/")]
    body = (head(f"Notre entreprise de plomberie à Nîmes et dans le Gard | {BRAND}",
                 "Plombi Express (SOS RENOV) : une seule entreprise de plomberie à Nîmes, ses propres plombiers dans tout le Gard, 10 ans d’expérience, prix annoncé avant travaux.",
                 "/notre-entreprise/", ld={"crumbs": crumbs, "faq": faq}) + nav("/notre-entreprise/") + '<main id="top">\n'
            + hero("Une entreprise de plomberie à Nîmes et dans tout le Gard",
                   "Un seul numéro, et c’est le plombier de notre équipe le plus proche de chez vous qui intervient. 10 ans d’expérience, une entreprise assurée, les mêmes engagements partout dans le Gard.",
                   "hero", "Une seule entreprise, sans sous-traitant", crumbs_html(crumbs), video="plombier-2")
            + prose_sections(secs, {"cycle": ["devis", "tuyaux", "cles"]}, "e")
            + confiance_block(douteux=True)
            + faq_section(faq, h2="Vos questions sur l’entreprise", line="Qui intervient, sous-traitance, assurance, suivi.")
            + form_section()
            + "</main>\n" + footer(*CLOSE))
    write("/notre-entreprise/", body)

def page_faq():
    secs = [x for x in TP["faq"] if x["faq"]]
    allq = faq_of(secs)
    crumbs = [("Questions fréquentes", "/faq/")]
    parts = "".join(faq_section([tuple(q) for q in x["faq"]], h2=x["h2"], line=line, sid=f"q-{i + 1}")
                    for i, (x, line) in enumerate(zip(secs, ["Combien, quand, et comment le prix est annoncé.", "Délais, gestes d’urgence, travaux sans casse.",
                                                             "Qui intervient chez vous, et qui rappeler ensuite.", "Facture, prise en charge et responsabilités.",
                                                             "Chauffe-eau, débouchage, matériel fourni."])))
    body = (head(f"Questions fréquentes sur le plombier et le dépannage | {BRAND}",
                 "Prix, devis, urgences, assurance et dégât des eaux, chauffe-eau, débouchage : les réponses de nos plombiers du Gard.",
                 "/faq/", ld={"crumbs": crumbs, "faq": allq}) + nav("/faq/") + '<main id="top">\n'
            + hero("Questions fréquentes sur la plomberie",
                   "Prix et devis, urgences, assurance, chauffe-eau, débouchage : les réponses de nos plombiers. Une autre question ? Un conseil au téléphone est gratuit, 7 jours sur 7.",
                   "tuyaux", "Devis gratuit, prix annoncé avant travaux", crumbs_html(crumbs), video="sanitaire")
            + page_index([(f"q-{i + 1}", x["h2"]) for i, x in enumerate(secs)] + [("demande", "Poser ma question")])
            + parts + form_section()
            + "</main>\n" + footer(*CLOSE))
    write("/faq/", body)

def page_realisations():
    crumbs = [("Réalisations", "/realisations/")]
    body = (head(f"Nos chantiers de plomberie dans le Gard : avant / après | {BRAND}",
                 "Douches à l’italienne, salles de bain rénovées, WC, chauffe-eau : des chantiers réalisés par nos plombiers dans le Gard.",
                 "/realisations/", ld={"crumbs": crumbs}) + nav() + '<main id="top">\n'
            + hero("Nos chantiers de plomberie dans le Gard",
                   "Salles de bain rénovées de A à Z, douches à l’italienne, WC et lave-mains, chauffe-eau remplacés : avant / après, des interventions réalisées par nos plombiers.",
                   "sdb-grise", "Devis gratuit, prix annoncé avant travaux", crumbs_html(crumbs), video="douche")
            + realisations_section(h2="Avant / après", ks=(0, 1, 2, 3, 4, 5), line="Six chantiers réalisés par nos plombiers.").replace(
                '<a class="btn btn--secondary" href="/realisations/">Voir tous nos chantiers</a>', f'<a class="btn btn--secondary" href="{MAIN_HREF}">Demander un devis</a>')
            + confiance_block() + form_section()
            + "</main>\n" + footer(*CLOSE))
    write("/realisations/", body)

def page_zones():
    secs = []
    desc = dict(zip([x["id"] for x in SECTEURS], [p for _, p in tp("home", "Plombier à Nîmes")["h3"]]))
    for i, sct in enumerate(SECTEURS):
        cs = sorted((c for c in COMMUNES if c["secteur"] is sct), key=lambda c: c["nom"])
        links = "".join(f'<li><a href="/plombier/{c["slug"]}/">{E(c["nom"])}</a></li>' for c in cs)
        secs.append(f"""  <section class="section section--prose{" ground-surface" if i % 2 else ""} zone-sect" id="{sct['id']}" aria-labelledby="{sct['id']}-h">
    <div class="wrap">
      <div class="section-head"><h2 id="{sct['id']}-h">Plombier secteur {E(sct['nom'])}</h2><p>{E(desc[sct["id"]])} {len(cs)} communes, chacune avec sa page.</p></div>
      <ul class="links-cols" style="columns: 4 200px">{links}</ul>
    </div>
  </section>
""")
    crumbs = [("Zones d’intervention", "/zones-intervention/")]
    jump = "".join(f'<a class="btn btn--secondary" href="#{x["id"]}">{E(x["court"])}</a>' for x in SECTEURS)
    finder = f"""  <section class="section section--prose" id="trouver" aria-labelledby="trouver-h">
    <div class="wrap grid grid--top">
      <div class="span-5 section-head"><h2 id="trouver-h">Trouver ma commune</h2><p>Tapez le nom de votre commune, ou choisissez un secteur.</p></div>
      <div class="span-6 start-7 stack-4">
        <div class="field"><label for="q-commune">Commune du Gard</label>
          <input id="q-commune" type="search" list="communes-list" autocomplete="off" placeholder="Ex. Vauvert, Anduze, Pont-Saint-Esprit"></div>
        <datalist id="communes-list">{"".join(f'<option value="{E(c["nom"])}">' for c in sorted(COMMUNES, key=lambda c: c["nom"]))}</datalist>
        <div class="btn-row" style="flex-wrap: wrap">{jump}</div>
      </div>
    </div>
    <script>
      (() => {{ const m = {json.dumps({c["nom"]: c["slug"] for c in COMMUNES}, ensure_ascii=False)};
        const q = document.getElementById('q-commune');
        const go = () => {{ const s = m[q.value.trim()]; if (s) location.href = '/plombier/' + s + '/'; }};
        q.addEventListener('change', go); q.addEventListener('keydown', e => {{ if (e.key === 'Enter') go(); }}); }})();
    </script>
  </section>
"""
    body = (head(f"Zones d’intervention : plombier dans tout le Gard | {BRAND}",
                 "Les 350 communes du Gard où Plombi Express intervient, réparties en six secteurs : Nîmes, Alès, Uzès, Bagnols-sur-Cèze, Beaucaire, Sommières.",
                 "/zones-intervention/", ld={"crumbs": crumbs}) + nav("/zones-intervention/") + '<main id="top">\n'
            + hero("Plombier dans les 350 communes du Gard",
                   "Six secteurs, de Nîmes aux Cévennes et de la Camargue gardoise au Gard rhodanien. C’est un plombier de votre secteur qui se déplace.",
                   "hero", "Devis gratuit, prix annoncé avant travaux", crumbs_html(crumbs), second=("Trouver ma commune", "#trouver"))
            + finder + "".join(secs) + form_section()
            + "</main>\n" + footer(*CLOSE))
    write("/zones-intervention/", body)

def page_commune(c):
    s = c["secteur"]
    a = article(c["nom"])
    pop = f"{c['population']:,}".replace(",", " ") if c["population"] else None
    voisines = "".join(f'<li><a href="/plombier/{o["slug"]}/">{E(o["nom"])}</a></li>' for o in c["voisines"])
    pop_line = f"{E(c['nom'])} compte {pop} habitants. " if pop else ""
    local = f"""  <section class="section section--prose" id="secteur" aria-labelledby="secteur-h">
    <div class="wrap grid grid--top">
      <div class="span-5 section-head">
        <h2 id="secteur-h">Plombier {E(a)} et dans les communes voisines</h2>
        <p>{pop_line}La commune fait partie de notre secteur {E(s['nom'])} : c’est un plombier de ce secteur qui se déplace, pas un dépanneur de l’autre bout du département.</p>
        <p style="margin-top: var(--s-5)"><a class="link" href="/zones-intervention/#{s['id']}">Voir tout le secteur {E(s['court'])}</a></p>
      </div>
      <ul class="links-cols span-6 start-7" style="columns: 2">{voisines}</ul>
    </div>
  </section>
"""
    faq = [(f"Intervenez-vous {a} le week-end ?", f"Oui, nous sommes joignables {HOURS}, y compris le week-end et le soir. Appelez le {PHONE} : nous vous annonçons un délai réaliste.")] + HOME_FAQ[:3] + HOME_FAQ[4:7]
    crumbs = [("Zones d’intervention", "/zones-intervention/"), (s["court"] if s["court"] != c["nom"] else s["nom"], f"/zones-intervention/#{s['id']}"), (c["nom"], f"/plombier/{c['slug']}/")]
    body = (head(f"Plombier {c['nom']} (30) : dépannage 7j/7 | {BRAND}",
                 f"Plombier {a} (Gard) : fuite, débouchage, chauffe-eau, dégât des eaux, salle de bain. Plombier de votre secteur, prix annoncé avant travaux, facture pour l’assurance.",
                 f"/plombier/{c['slug']}/", moment=False, ld={"crumbs": crumbs, "faq": faq, "service": "Plomberie et dépannage", "area": f"{c['nom']} (Gard)"})
            + nav("/zones-intervention/") + '<main id="top">\n'
            + hero(f"Plombier {a}, 7 jours sur 7",
                   f"Fuite d’eau, canalisation bouchée ou chauffe-eau en panne {a} : un seul numéro, et c’est le plombier de notre équipe le plus proche qui intervient. Prix annoncé avant travaux.",
                   "hero", "Devis gratuit, prix annoncé avant travaux", crumbs_html(crumbs), proof=True)
            + assurances_band()
            + services_section(h2=f"De quoi avez-vous besoin {a} ?", commune=c["nom"])
            + urgence_strip()
            + chapters_section()
            + local
            + faq_section(faq, h2=f"Questions sur le plombier {a}")
            + form_section(commune=c["nom"], h2=f"Demande d’intervention {a}")
            + "</main>\n" + footer(f"Une fuite {a} ?", CLOSE[1]))
    write(f"/plombier/{c['slug']}/", body)

def page_simple(path, title, desc, h1, lead, photo, sections, current=None, moment=False):
    crumbs = [(h1.split(" et ")[0], path)]
    body = (head(title, desc, path, moment, ld={"crumbs": crumbs}) + nav(current) + '<main id="top">\n'
            + hero(h1, lead, photo, "Devis gratuit, prix annoncé avant travaux", crumbs_html(crumbs)) + sections
            + "</main>\n" + footer(*CLOSE))
    write(path, body)

def legal(path, title, h1, paras):
    ps = "".join(f"<p>{p}</p>" for p in paras)
    write(path, f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(h1)} du site {BRAND}.">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<style>body{{font:16px/1.6 system-ui,sans-serif;color:#0d0f12;background:#f5f6f8;max-width:62ch;margin:64px auto;padding:0 24px}}a{{color:#1559d6}}li{{margin:6px 0}}</style></head>
<body><h1>{E(h1)}</h1>{ps}<p><a href="/">Retour au site</a></p></body></html>
""")

def sitemap():
    urls = ["/", "/urgence-plombier/", "/prestations/", "/zones-intervention/", "/notre-entreprise/", "/realisations/", "/faq/", "/contact/"]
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
    page_realisations()
    page_faq()
    page_entreprise()
    page_simple("/contact/", f"Contact et demande d’intervention | {BRAND}",
                "Formulaire de demande d’intervention de plomberie dans le Gard : nous rappelons pour fixer l’heure de passage.",
                "Contact et demande d’intervention",
                "Décrivez la panne, laissez un numéro et la commune : nous rappelons pour fixer l’heure de passage, partout dans le Gard.",
                "devis", form_section(photo="sdb-blanche") + faq_section(FAQ_GEN))
    legal("/confidentialite/", f"Confidentialité | {BRAND}", "Confidentialité",
          ["Le responsable du traitement est SOS RENOV (Plombi Express), 22 rue Canteduc, 30000 Nîmes. Le formulaire de demande d’intervention recueille votre nom, votre téléphone, votre e-mail, votre commune et la description de la panne. Ces informations servent uniquement à vous rappeler et à préparer l’intervention. Elles sont acheminées par le service FormSubmit (formsubmit.co), qui transmet votre demande par e-mail à l’entreprise ; elles ne sont ni vendues ni cédées à des tiers.",
           "Pour consulter ou effacer vos données, écrivez-nous par le formulaire du site."])
    legal("/credits/", f"Crédits photographiques | {BRAND}", "Crédits photographiques",
          ["Les vidéos des en-têtes (goutte d’eau, robinets, douches, évacuations, plombier au travail) proviennent de Mixkit, sous la <a href=\"https://mixkit.co/license/#videoFree\">licence Mixkit</a>, recadrée et teintée.",
           "Les photos de chantiers (avant / après) sont celles de nos plombiers. Les logos des assureurs appartiennent à leurs propriétaires respectifs et illustrent des sinistres pris en charge sur nos factures.",
           "Les photos des prestations ont été fournies par l’entreprise ; les autres photos viennent du site Teddy-ets, l’autre enseigne de notre entreprise. La vidéo « Comment ça se passe » est un montage de plans Mixkit (même licence).",
           "Les autres photographies proviennent d’Unsplash, sous la <a href=\"https://unsplash.com/license\">licence Unsplash</a>.",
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
