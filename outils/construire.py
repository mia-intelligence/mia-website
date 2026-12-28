#!/usr/bin/env python3
"""Génère toutes les pages du site MIA Intelligence.

Utilisation, depuis la racine du dépôt :
    python3 outils/construire.py

Les pages générées sont écrites à la racine (index.html, audit-ia-pme/index.html…)
et sont celles que GitHub Pages publie. Ne pas les modifier à la main : modifier ce
script ou les fichiers du dossier contenu/, puis relancer la commande.

Pour ajouter une capsule : voir contenu/LISEZ-MOI.md.
"""
import html
import json
import re
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SITE = "https://mia-intelligence.com"

# ------------------------------------------------------------------ réglages
LIEN_RESERVATION = "https://calendar.app.google/S4BXzZDGD834A9uy6"
LINKEDIN = "https://www.linkedin.com/in/laetitia-colore/"
FRANCE_NUM = "https://www.francenum.gouv.fr/activateurs/mia-mediation-intelligence-appliquee"
GOOGLE_ANALYTICS = "G-F2ZTMXY1S1"
TELEPHONE = "06 17 81 33 05"
TELEPHONE_LIEN = "+33617813305"
EMAIL = "contact@mia-intelligence.com"
# Passer à True quand au moins un épisode des « Aventures de MIA » est publié,
# et renseigner les liens des vidéos dans EPISODES.
EPISODES_EN_LIGNE = False
EPISODES = [
    ("Épisode 1", "Chacun son métier", "chouette", ""),
    ("Épisode 2", "Le plombier et ses comptes rendus", "renard", ""),
    ("Épisode 3", "Le meilleur pain du quartier", "chouette", ""),
]
DATE_SITE = "2026-12-01"

NBSP = " "


# ---------------------------------------------------------------- typographie
def typo_texte(t: str) -> str:
    """Apostrophes typographiques et espaces insécables à la française."""
    t = t.replace("&nbsp;", NBSP)
    t = t.replace("'", "’")
    t = re.sub(r" ([;:?!»])", NBSP + r"\1", t)
    t = t.replace("« ", "«" + NBSP)
    t = re.sub(r"(\d) (€|%|h\b)", r"\1" + NBSP + r"\2", t)
    t = re.sub(r"n° ?(\d)", "n°" + NBSP + r"\1", t)
    return t


_DECOUPE = re.compile(r"(<script\b.*?</script>|<style\b.*?</style>|<!--.*?-->|<[^>]+>)", re.S)


def typo_html(page: str) -> str:
    morceaux = _DECOUPE.split(page)
    return "".join(m if i % 2 else typo_texte(m) for i, m in enumerate(morceaux))


def attr(t: str) -> str:
    """Texte destiné à un attribut HTML (alt, content…)."""
    return html.escape(typo_texte(t), quote=True)


# ------------------------------------------------------------------- briques
def image(base, alt, largeur, hauteur, ext="jpg", lazy=True, classe=""):
    charge = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"'
    cl = f' class="{classe}"' if classe else ""
    return (f'<picture{cl}><source srcset="/assets/{base}.webp" type="image/webp">'
            f'<img src="/assets/{base}.{ext}" alt="{attr(alt)}" width="{largeur}" height="{hauteur}"{charge}></picture>')


def mascotte(nom, taille, lazy=True):
    alts = {"chouette": "La chouette de MIA", "renard": "Le renard de MIA"}
    return (f'<span class="mascotte m-{taille}">'
            + image(f"mascottes/{nom}-rond", alts[nom], 300, 300, "png", lazy) + "</span>")


def kw(texte):
    return f'<span class="kw">{texte}</span>'


def rdv(libelle, classe="btn btn-plein", origine=""):
    return (f'<a class="{classe}" href="{LIEN_RESERVATION}" target="_blank" rel="noopener" '
            f'data-rdv="{attr(origine or libelle)}">{libelle}</a>')


def logo_france_num():
    return image("logo/france-num-activateur", "Activatrice France Num", 360, 328)


TVA = "TVA non applicable, article 293 B du CGI."


def entete():
    return f"""<a class="evitement" href="#contenu">Aller au contenu</a>
<header class="entete">
<div class="contenu">
<a class="logo" href="/" aria-label="MIA Intelligence, accueil">{image("logo/logo-mia-blanc", "MIA Intelligence", 480, 223, "png", lazy=False)}</a>
<button class="burger" type="button" aria-expanded="false" aria-controls="menu" aria-label="Menu"><span></span><span></span><span></span></button>
<nav aria-label="Menu principal">
<ul class="menu" id="menu">
<li class="a-sous-menu"><button type="button" aria-expanded="false" aria-controls="sous-menu-cam">Méthode CAM</button>
<ul class="sous-menu" id="sous-menu-cam">
<li><a href="/audit-ia-pme/">Comprendre</a></li>
<li><a href="/automatisation-applications-metier/">Automatiser</a></li>
<li><a href="/formation-ia-entreprise/">Maîtriser</a></li>
</ul></li>
<li><a href="/automatisation-applications-metier/#mia-apps">MIA Apps</a></li>
<li><a href="/qui-sommes-nous/">Qui sommes-nous ?</a></li>
<li><a href="/capsule-ia/">Capsule IA</a></li>
<li>{rdv("Réserver un appel", "cta-menu", "Menu")}</li>
</ul>
</nav>
</div>
</header>"""


def pied():
    return f"""<footer class="pied">
<div class="contenu"><div>
<div class="identite">
{image("logo/logo-mia-blanc", "MIA Intelligence", 480, 223, "png")}
<p>MIA Intelligence · Laëtitia Coloré, entreprise individuelle · Saint-Maximin-la-Sainte-Baume, Var</p>
<p><a href="tel:{TELEPHONE_LIEN}">{TELEPHONE}</a> · <a href="mailto:{EMAIL}">{EMAIL}</a></p>
</div>
<div class="droite">
<a class="label-fn" href="{FRANCE_NUM}" target="_blank" rel="noopener"><span class="ecrin">{logo_france_num()}</span><span class="nom">Activatrice France Num</span></a>
<nav aria-label="Liens du pied de page"><ul>
<li><a href="/test-ia/">Test gratuit</a></li>
<li><a href="/mentions-legales/">Mentions légales</a></li>
<li><a href="/cgv/">CGV</a></li>
<li><a href="/confidentialite/">Confidentialité</a></li>
<li><a href="{LINKEDIN}" target="_blank" rel="noopener">LinkedIn</a></li>
</ul></nav>
</div>
</div></div>
</footer>"""


def fenetre_abonnement():
    return f"""<dialog class="fenetre" id="abonnement" aria-labelledby="titre-abonnement">
<div class="interieur">
<h2 id="titre-abonnement">Mon IA, ma boîte</h2>
<p>Un accompagnement de 12 mois pour installer l'IA dans votre entreprise.</p>
<ul class="recap">
<li><strong>120 € par mois</strong> · Engagement de 12 mois</li>
<li>Une visio d'une heure par mois</li>
<li>Une messagerie, avec une réponse sous 48 heures</li>
<li>{TVA}</li>
</ul>
<label class="case"><input type="checkbox" required><span>J'accepte les <a href="/cgv/" target="_blank" rel="noopener">CGV</a> et l'engagement de 12 mois.</span></label>
<div class="actions">
<a class="btn btn-plein payer inactif" role="button" aria-disabled="true">Je m'abonne</a>
<button class="btn btn-discret fermer-abonnement" type="button">Fermer</button>
</div>
</div>
</dialog>"""


def bouton_abonnement(classe="btn btn-nuit"):
    return f'<a class="{classe} ouvrir-abonnement" href="/contact/">Je m\'abonne</a>'


def jsonld_service():
    return {
        "@context": "https://schema.org",
        "@type": "ProfessionalService",
        "@id": SITE + "/#organisation",
        "name": "MIA Intelligence",
        "url": SITE,
        "logo": SITE + "/assets/logo/favicon-512.png",
        "image": SITE + "/assets/logo/partage-mia-intelligence.jpg",
        "description": typo_texte("MIA Intelligence aide les PME et TPE de Provence à relier leurs outils, automatiser leurs tâches et former leurs équipes à l'IA."),
        "telephone": TELEPHONE_LIEN,
        "email": EMAIL,
        "address": {
            "@type": "PostalAddress",
            "addressLocality": "Saint-Maximin-la-Sainte-Baume",
            "postalCode": "83470",
            "addressRegion": "Var",
            "addressCountry": "FR",
        },
        "areaServed": ["Var", "Bouches-du-Rhône", typo_texte("Provence-Alpes-Côte d'Azur"), "France"],
        "founder": {
            "@type": "Person",
            "name": "Laëtitia Coloré",
            "jobTitle": "Fondatrice de MIA Intelligence, Activatrice France Num",
            "sameAs": [LINKEDIN],
        },
        "memberOf": {"@type": "Organization", "name": "France Num", "url": "https://www.francenum.gouv.fr"},
        "sameAs": [LINKEDIN, FRANCE_NUM],
        "hasOfferCatalog": {
            "@type": "OfferCatalog",
            "name": "Offres MIA Intelligence",
            "itemListElement": [
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": n}}
                for n in ["Audit IA Business", "Automatisation et applications métier (MIA Apps)",
                          "Formations IA", "Mon IA, ma boîte"]
            ],
        },
    }


def jsonld_faq(questions):
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": typo_texte(q),
             "acceptedAnswer": {"@type": "Answer", "text": typo_texte(r)}}
            for q, r in questions
        ],
    }


def script_ld(donnees):
    return ('<script type="application/ld+json">'
            + json.dumps(donnees, ensure_ascii=False, indent=1).replace("</", "<\\/") + "</script>")


PAGES_SITEMAP = []


def page(chemin, titre, description, corps, *, ld=(), og_image="logo/partage-mia-intelligence.jpg",
         indexable=True, priorite="0.8", maj=DATE_SITE, abonnement=False, precharge="", scripts=""):
    """Assemble et écrit une page. `chemin` : '' pour l'accueil, 'contact/' pour /contact/."""
    url = f"{SITE}/{chemin}"
    robots = "" if indexable else '\n<meta name="robots" content="noindex, follow">'
    lds = "\n".join(script_ld(d) for d in (jsonld_service(), *ld))
    doc = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titre}</title>
<meta name="description" content="{attr(description)}">{robots}
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="MIA Intelligence">
<meta property="og:title" content="{attr(titre)}">
<meta property="og:description" content="{attr(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/assets/{og_image}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/logo/favicon-32.png">
<link rel="apple-touch-icon" href="/assets/logo/favicon-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@1,500&family=Inter:wght@400;500;600&family=Montserrat:wght@600&display=swap" rel="stylesheet">{precharge}
<link rel="stylesheet" href="/assets/css/site.css">
<script async src="https://www.googletagmanager.com/gtag/js?id={GOOGLE_ANALYTICS}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{GOOGLE_ANALYTICS}');</script>
{lds}
</head>
<body>
{entete()}
<main id="contenu">
{corps}
</main>
{pied()}
{fenetre_abonnement() if abonnement else ""}
<script src="/assets/js/reglages.js" defer></script>
<script src="/assets/js/site.js" defer></script>{scripts}
</body>
</html>
"""
    doc = typo_html(doc)
    cible = RACINE / chemin / "index.html"
    cible.parent.mkdir(parents=True, exist_ok=True)
    cible.write_text(doc, encoding="utf-8")
    if indexable:
        PAGES_SITEMAP.append((url, maj, priorite))


def hero_page(surtitre, titre, texte="", fond=None, alt_fond="", mascottes=(), suite=""):
    fond_html = ""
    if fond:
        fond_html = image(f"heros/{fond}", alt_fond, 1600, 900, lazy=False, classe="hero-fond") + '<div class="hero-voile"></div>'
    masc = ""
    if mascottes:
        masc = '<div class="hero-mascottes">' + "".join(mascotte(m, 120, lazy=False) for m in mascottes) + "</div>"
    txt = f'<p class="hero-texte">{texte}</p>' if texte else ""
    classe = "hero hero-page" + ("" if fond else " hero-simple")
    return f"""<section class="{classe}">
{fond_html}
<div class="contenu">
<div class="bloc">
<h1 class="surtitre">{surtitre}</h1>
<p class="hero-titre">{titre}</p>
{txt}
{suite}
</div>
{masc}
</div>
</section>"""


def constats(liste):
    return ('<ul class="grille g-2" style="list-style:none">'
            + "".join(f'<li class="carte constat"><p>{c}</p></li>' for c in liste) + "</ul>")


def bloc_faq(questions):
    return ('<div class="faq">'
            + "".join(f'<div class="faq-question"><h3>{q}</h3><p>{r}</p></div>' for q, r in questions)
            + "</div>")


def appel_final(titre, texte=""):
    txt = f"<p>{texte}</p>" if texte else '<p class="sr">Trente minutes, gratuites et sans engagement.</p>'
    return f"""<section class="appel-final">
<div class="contenu">
<h2 class="titre">{titre}</h2>
{txt}
{rdv("Réserver mon appel de 30 minutes", origine="Appel final")}
</div>
</section>"""


CARTES_APPS = [
    ("Suivi commercial", "Prospects, clients, devis et relances au même endroit."),
    ("Suivi de chantier", "Planning, documents, photos et suivi des équipes."),
    ("Pilotage et organisation", "Indicateurs, stocks, commandes et tâches."),
]

COMMUNES = ("Saint-Maximin-la-Sainte-Baume · Brignoles · Barjols · Rians · Tourves · Pourrières · Nans-les-Pins · "
            "Saint-Zacharie · Cotignac · Salernes · Aups · Draguignan · Pertuis · Peyrolles-en-Provence · "
            "Aix-en-Provence · Aubagne · Marseille · Toulon")


def bloc_zone(avec_carte=True, niveau="h2"):
    carte = ""
    if avec_carte:
        carte = f"""<div class="carte-contact">
{mascotte("renard", 100)}
<h3>Parlons de {kw("votre entreprise.")}</h3>
<p>Trente minutes pour faire le point, sans engagement. Au téléphone, en visio ou chez vous.</p>
<div class="groupe-btn">
{rdv("Réserver mon appel de 30 minutes", origine="Carte contact")}
<a class="btn btn-contour" href="/contact/">Nous écrire</a>
</div>
</div>"""
    return f"""<section class="section sombre" id="zone">
<div class="contenu zone-contact">
<div class="zone">
<p class="surtitre">Où nous intervenons</p>
<{niveau} class="titre">Dans le Var, {kw("et autour.")}</{niveau}>
<p class="intro">Nous nous déplaçons chez vous dans le Var, le Pays d'Aix et la région marseillaise. Partout ailleurs, nous travaillons en visio.</p>
<p class="communes">{COMMUNES}</p>
</div>
{carte}
</div>
</section>"""


# ------------------------------------------------------------------ capsules
def charger_capsules():
    capsules = json.loads((RACINE / "contenu" / "capsules.json").read_text(encoding="utf-8"))
    capsules.sort(key=lambda c: c["numero"], reverse=True)
    for c in capsules:
        c["url"] = f"/capsule-ia/{c['slug']}/"
        c["titre_complet"] = f"{c['titre']} {c['mot_cle']}".strip()
    return capsules


def carte_capsule(c, avec_mois):
    mois = f'<span class="mois">{c["mois"]}</span>' if avec_mois else ""
    return (f'<a class="carte carte-capsule" href="{c["url"]}">'
            f'<span class="pastille-numero">Capsule n° {c["numero"]}</span>'
            f'<span class="nom">{c["titre_complet"]}</span>{mois}'
            f'<span class="lire">Lire la capsule →</span></a>')


def pages_capsules(capsules):
    par_ancienne = {c["ancienne_url"]: c["url"] for c in capsules if c.get("ancienne_url")}
    # Liste
    corps = hero_page("La Capsule IA", f"L'actualité de l'IA, {kw('sans jargon.')}",
                      "Chaque mois, nous trions ce qui change vraiment pour votre entreprise.",
                      mascottes=("chouette",))
    corps += ('<section class="section casse-fond"><div class="contenu">'
              '<h2 class="sr">Toutes les capsules</h2><div class="grille g-3">'
              + "".join(carte_capsule(c, True) for c in capsules) + "</div></div></section>")
    corps += appel_final(f"Parlons de {kw('votre entreprise.')}",
                         "Trente minutes pour faire le point, sans engagement. Au téléphone, en visio ou chez vous.")
    page("capsule-ia/", "La Capsule IA : l'actualité de l'IA pour les PME, sans jargon | MIA Intelligence",
         "La Capsule IA : chaque mois, nous trions ce qui change vraiment pour votre entreprise. L'actualité de l'IA, sans jargon.",
         corps, priorite="0.8")

    # Articles
    ordre = sorted(capsules, key=lambda c: c["numero"])
    for i, c in enumerate(ordre):
        fragment = (RACINE / "contenu" / "capsules" / f"capsule-{c['numero']}.html").read_text(encoding="utf-8")
        for ancienne, nouvelle in par_ancienne.items():
            fragment = fragment.replace(f"https://mia-intelligence.com/{ancienne}", nouvelle).replace(f'href="{ancienne}', f'href="{nouvelle}')
        questions = []
        for m in re.finditer(r"<summary>(.*?)</summary>(.*?)</details>", fragment, re.S):
            brut = lambda x: html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", x))).strip()
            questions.append((brut(m.group(1)), brut(m.group(2))))
        nav = []
        if i > 0:
            p = ordre[i - 1]
            nav.append(f'<a href="{p["url"]}"><span>← Capsule précédente</span><strong>{p["titre_complet"]}</strong></a>')
        if i < len(ordre) - 1:
            s = ordre[i + 1]
            nav.append(f'<a href="{s["url"]}"><span>Capsule suivante →</span><strong>{s["titre_complet"]}</strong></a>')
        else:
            nav.append('<a href="/capsule-ia/"><span>Toutes les capsules</span><strong>La Capsule IA</strong></a>')
        illustration = ""
        if c.get("image"):
            illustration = '<figure class="illustration">' + image(c["image"], c["image_alt"], 1200, c["image_hauteur"], lazy=False) + "</figure>"
        titre_h1 = c["titre"] + (f' {kw(c["mot_cle"])}' if c["mot_cle"] else "")
        corps = f"""<section class="hero hero-page hero-simple">
<div class="contenu">
<div class="bloc">
<p class="surtitre">La Capsule IA</p>
<h1 class="hero-titre">{titre_h1}</h1>
<p class="article-meta">Capsule n° {c["numero"]} — {c["mois"]} — Dernière mise à jour : {c["mise_a_jour_affichee"]}</p>
<p class="article-auteur">Par Laëtitia Coloré, fondatrice de MIA Intelligence, Activatrice France Num</p>
</div>
<div class="hero-mascottes">{mascotte("chouette", 120, lazy=False)}</div>
</div>
</section>
<article class="article">
{illustration}
{fragment}
<div class="encadre-final">
{mascotte("renard", 100)}
<div class="texte">
<h2>Parlons de {kw("votre entreprise.")}</h2>
<p>Trente minutes pour faire le point, sans engagement. Au téléphone, en visio ou chez vous.</p>
{rdv("Réserver mon appel de 30 minutes", origine="Capsule IA")}
</div>
</div>
<nav class="navigation-capsules" aria-label="Navigation entre les capsules">{"".join(nav)}</nav>
</article>"""
        ld = [{
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": typo_texte(c["titre_complet"]),
            "description": typo_texte(c["description"]),
            "datePublished": c["date_publication"],
            "dateModified": c["date_mise_a_jour"],
            "inLanguage": "fr-FR",
            "mainEntityOfPage": SITE + c["url"],
            "author": {"@type": "Person", "name": "Laëtitia Coloré", "url": SITE + "/qui-sommes-nous/"},
            "publisher": {"@id": SITE + "/#organisation"},
        }]
        if questions:
            ld.append(jsonld_faq(questions))
        maj = c["date_mise_a_jour"] if len(c["date_mise_a_jour"]) == 10 else c["date_mise_a_jour"] + "-01"
        page(c["url"].strip("/") + "/", f"{c['titre_complet']} | La Capsule IA, MIA Intelligence",
             c["description"], corps, ld=ld, priorite="0.7", maj=maj,
             og_image=(c["image"] + ".jpg") if c.get("image") else "logo/partage-mia-intelligence.jpg")


# ------------------------------------------------------------------- accueil
SECTEURS = [
    ("pme", "PME", "une PME", "Des services qui ne se parlent pas, des chiffres éparpillés : nous relions vos outils pour piloter plus sereinement."),
    ("artisanat", "Artisanat", "une entreprise artisanale", "Devis, commandes, factures : moins de paperasse, plus de temps à l'atelier."),
    ("btp", "BTP", "une entreprise du BTP", "Plannings d'équipes, suivi de chantier, photos et documents réunis au même endroit."),
    ("commerce", "Commerce", "un commerce", "Commandes, stocks, fidélité : vos outils travaillent pendant que vous servez vos clients."),
    ("services", "Services", "une entreprise de services", "Rendez-vous, relances, facturation : un suivi client fluide, sans ressaisie."),
    ("industrie", "Industrie", "une entreprise industrielle", "Production, stocks, indicateurs : les bonnes informations, au bon moment."),
    ("liberal", "Professions libérales", "un cabinet", "Dossiers, rendez-vous, comptes rendus : plus de temps pour vos clients."),
]

CAM = [
    ("c", "C", "Comprendre", ("chouette",), "Nous comprenons",
     "Nous observons votre façon de travailler, repérons les pertes de temps et choisissons avec vous par quoi commencer.",
     "Diagnostiquer · Prioriser · Conserver", "Découvrir l'audit", "/audit-ia-pme/"),
    ("a", "A", "Automatiser", ("renard",), "Nous automatisons",
     "Nous créons vos applications, relions vos outils entre eux et automatisons les tâches qui le méritent.",
     "Créer · Connecter · Automatiser", "Découvrir nos expertises", "/automatisation-applications-metier/"),
    ("m", "M", "Maîtriser", ("chouette", "renard"), "Vous maîtrisez",
     "Nous formons vos équipes pour qu'elles utilisent leurs outils avec confiance, et vous pilotez avec les bons chiffres.",
     "Former · Mesurer · Piloter", "Découvrir l'accompagnement", "/formation-ia-entreprise/"),
]

CHIFFRES = [("15 ans", "d'entrepreneuriat"), ("+300", "personnes formées"), ("10 à 80", "salariés par équipe accompagnée")]
EXPERTISES = ["Stratégie et marketing", "Développement", "Bases de données", "Cybersécurité", "Communication", "Ressources humaines"]
ETHIQUE = ("Une IA éthique et responsable",
           "Toute l'équipe partage les mêmes règles : vos données restent les vôtres, et l'IA est utilisée de façon éthique et responsable.")


def bloc_chiffres():
    return ('<ul class="chiffres">'
            + "".join(f'<li><span class="nombre">{n}</span><span class="legende">{l}</span></li>' for n, l in CHIFFRES)
            + "</ul>")


def bloc_ethique():
    return f'<div class="encadre-nuit"><p class="accroche">{ETHIQUE[0]}</p><p>{ETHIQUE[1]}</p></div>'


def page_accueil(capsules):
    pastilles = "".join(
        f'<li><button type="button" class="pastille-secteur" aria-pressed="false" data-secteur="{i}" '
        f'data-mot="{attr(mot)}" data-texte="{attr(phrase)}">{lib}</button></li>'
        for i, lib, mot, phrase in SECTEURS)
    onglets = "".join(
        f'<button type="button" class="onglet-cam" role="tab" id="onglet-{i}" aria-controls="panneau-{i}" '
        f'aria-selected="{"true" if n == 0 else "false"}"><span class="lettre">{lettre}</span><span class="mot">{mot}</span></button>'
        for n, (i, lettre, mot, *_r) in enumerate(CAM))
    panneaux = "".join(
        f'<div class="panneau-cam" role="tabpanel" id="panneau-{i}" aria-labelledby="onglet-{i}">'
        f'<div class="duo">{"".join(mascotte(m, 150) for m in masc)}</div>'
        f'<div class="texte"><h3>{titre}</h3><p>{texte}</p><p class="etapes">{etapes}</p>'
        f'<a class="lien-fleche" href="{url}">{lien} →</a></div></div>'
        for i, _l, _m, masc, titre, texte, etapes, lien, url in CAM)
    cartes_apps = "".join(f'<div class="carte"><h3 class="titre-3">{t}</h3><p>{d}</p></div>' for t, d in CARTES_APPS)
    episodes = ""
    if EPISODES_EN_LIGNE:
        cartes = "".join(
            f'<a class="carte carte-capsule" href="{lien}" target="_blank" rel="noopener">{mascotte(m, 110)}'
            f'<span class="mois" style="margin-top:18px">{jour}</span><span class="nom" style="margin-top:0">{titre}</span></a>'
            for jour, titre, m, lien in EPISODES if lien)
        episodes = f"""<section class="section blanc">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Les aventures de MIA</p>
<h2 class="titre">À la rencontre {kw("de votre savoir-faire.")}</h2>
<p class="intro">La chouette et le renard découvrent vos métiers, un épisode à la fois.</p>
</div>
<div class="grille g-3">{cartes}</div>
</div>
</section>"""
    dernieres = "".join(carte_capsule(c, False) for c in capsules[:3])
    corps = f"""<section class="hero hero-accueil">
{image("video/hero-poster", "", 1600, 900, lazy=False, classe="hero-fond")}
<video class="hero-video" autoplay muted loop playsinline poster="/assets/video/hero-poster.jpg" aria-hidden="true" tabindex="-1">
<source src="/assets/video/hero-boucle.mp4" type="video/mp4">
</video>
<div class="hero-voile"></div>
<div class="contenu">
<div class="bloc">
<h1 class="surtitre">Consultante IA dans le Var, au service des TPE et PME de Provence</h1>
<p class="hero-titre">MIA relie vos outils.<br>Vous gardez {kw("la main.")}</p>
<p class="hero-texte">Nous créons vos applications, automatisons vos tâches et adaptons l'intelligence artificielle à votre métier, sans tout remplacer.</p>
<div class="groupe-btn">
{rdv("Réserver un appel de 30 minutes", origine="Haut de page accueil")}
<a class="btn btn-contour" href="#methode">Découvrir la méthode MIA CAM</a>
</div>
</div>
</div>
</section>

<section class="secteurs" data-secteurs>
<div class="contenu">
<h2 class="titre">Vous dirigez <span class="kw" data-mot-cle>une entreprise</span> ? Cette page est pour vous.</h2>
<p class="phrase" data-phrase aria-live="polite">Artisan, commerçant, profession libérale ou PME : choisissez votre secteur, la page s'adapte.</p>
<ul class="pastilles">{pastilles}</ul>
</div>
</section>

<section class="section blanc serre">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Ce que vous y gagnez</p>
<h2 class="titre">Votre savoir-faire, {kw("mieux outillé.")}</h2>
</div>
<div class="grille g-4">
<div class="carte casse"><h3 class="gain">Plus de temps</h3><p>Pour votre métier, vos clients et vos équipes.</p></div>
<div class="carte casse"><h3 class="gain">Une rentabilité maîtrisée</h3><p>Suivre vos coûts et repérer les gains possibles.</p></div>
<div class="carte casse"><h3 class="gain">Plus de visibilité</h3><p>Les bonnes informations pour prendre vos décisions.</p></div>
<div class="carte casse"><h3 class="gain">Plus d'autonomie</h3><p>Des équipes qui maîtrisent leurs outils.</p></div>
</div>
</div>
</section>

<section class="section" id="methode">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Notre méthode</p>
<h2 class="titre">MIA CAM : trois étapes {kw("à votre rythme.")}</h2>
<p class="intro">Nous partons de votre façon de travailler. Nous construisons avec vous. Vous gardez la main.</p>
</div>
<div class="onglets" role="tablist" aria-label="Méthode MIA CAM">{onglets}</div>
{panneaux}
</div>
</section>

<section class="section sombre" id="mia-apps">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Expertise dédiée · MIA Apps</p>
<h2 class="titre">Votre métier mérite {kw("ses propres outils.")}</h2>
<p class="intro">Des applications métier construites à partir de briques éprouvées, puis adaptées à votre organisation et à vos outils.</p>
</div>
<div class="grille g-3">{cartes_apps}</div>
<div class="groupe-btn" style="justify-content:space-between;align-items:center;margin-top:32px">
<p class="mention" style="margin:0">Exemples de possibilités, sur devis après définition du périmètre.</p>
<a class="btn btn-clair" href="/contact/">Imaginons votre application</a>
</div>
</div>
</section>

<section class="section" id="pour-commencer">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Pour commencer</p>
<h2 class="titre">Un parcours clair, {kw("des prix affichés.")}</h2>
</div>
<div class="grille g-3">
<div class="carte"><p class="chiffre-etape" aria-hidden="true">1</p><h3 class="titre-3">Un appel de 30 minutes</h3><p class="prix-simple">Gratuit</p><p>Vous nous parlez de votre entreprise. Nous vous disons honnêtement si nous pouvons vous aider.</p></div>
<div class="carte"><p class="chiffre-etape" aria-hidden="true">2</p><h3 class="titre-3">L'Audit IA Business</h3><p class="prix-simple">À partir de 350 €</p><p>Nous venons chez vous et mettons à plat vos process. Vous repartez avec un plan d'action.</p></div>
<div class="carte"><p class="chiffre-etape" aria-hidden="true">3</p><h3 class="titre-3">La mise en place</h3><p class="prix-simple">Sur devis</p><p>Nous créons vos outils, les relions entre eux et formons vos équipes.</p></div>
</div>
<div class="encart-abonnement">
<div><h3 class="titre-3">Mon IA, ma boîte</h3><p>Un an d'accompagnement pour installer l'IA dans votre entreprise et devenir autonome. Engagement de 12 mois.</p><p><a class="lien-fleche" href="/mon-ia-ma-boite/">Découvrir Mon IA, ma boîte →</a></p></div>
<div class="cote"><p class="prix-abonnement">120 € par mois</p>{bouton_abonnement()}</div>
</div>
<p class="mention">{TVA}</p>
<p style="margin-top:20px"><a class="lien-fleche" href="/test-ia/">Faire le test gratuit : mon entreprise est-elle prête pour l'IA ? →</a></p>
</div>
</section>
{episodes}
<section class="section blanc" id="qui-sommes-nous">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Qui sommes-nous ?</p>
<h2 class="titre">Une équipe d'experts {kw("mobilisée pour vous.")}</h2>
<p class="intro">Pour développer votre entreprise et la faire entrer dans l'ère de l'IA. Laëtitia Coloré, fondatrice de MIA, coordonne chaque projet : vous gardez un seul interlocuteur.</p>
</div>
<div class="photo-large">{image("photos/equipe-table-de-travail", "Une équipe au travail autour d'une table", 1429, 551)}</div>
{bloc_chiffres()}
<ul class="etiquettes">{"".join(f"<li>{e}</li>" for e in EXPERTISES)}</ul>
{bloc_ethique()}
<div class="ligne-fn">
<a class="ecrin" href="{FRANCE_NUM}" target="_blank" rel="noopener">{logo_france_num()}</a>
<p>Laëtitia Coloré est <a href="{FRANCE_NUM}" target="_blank" rel="noopener">Activatrice France Num</a>, le réseau d'experts du numérique référencés par l'État pour accompagner les TPE et PME.</p>
</div>
<p style="margin-top:20px"><a class="lien-fleche" href="/qui-sommes-nous/">En savoir plus sur l'équipe →</a></p>
</div>
</section>

<section class="section" id="capsule-ia">
<div class="contenu">
<div class="entete-capsules">
{mascotte("chouette", 110)}
<div>
<p class="surtitre">La Capsule IA</p>
<h2 class="titre">L'actualité de l'IA, {kw("sans jargon.")}</h2>
<p class="intro">Chaque mois, nous trions ce qui change vraiment pour votre entreprise.</p>
</div>
</div>
<div class="grille g-3 casse-fond">{dernieres}</div>
<p class="pied-liste"><a class="lien-fleche" href="/capsule-ia/">Toutes les capsules →</a></p>
</div>
</section>
{bloc_zone()}"""
    page("", "Consultante IA dans le Var : accompagnement TPE et PME | MIA",
         "Laëtitia Coloré, consultante IA dans le Var, accompagne les TPE et PME : audit, automatisation, applications métier et formation. Audit dès 350 €.",
         corps, priorite="1.0", abonnement=True,
         precharge='\n<link rel="preload" as="image" href="/assets/video/hero-poster.webp" type="image/webp">')


# --------------------------------------------------------------------- audit
FAQ_AUDIT = [
    ("Combien coûte un audit IA pour une PME ?", "L'Audit IA Business coûte 350 € pour une entreprise de moins de 10 salariés, et 850 € de 10 à 30 salariés. Au-delà de 30 salariés, le prix est fixé sur devis. Un acompte est demandé à la réservation. TVA non applicable."),
    ("Combien de temps dure l'audit ?", "4 heures pour une entreprise de moins de 10 salariés, une journée de 10 à 30 salariés. Au-delà, la durée est fixée avec vous selon votre organisation. L'audit se déroule chez vous, ou en visio si vous préférez."),
    ("Faut-il être à l'aise avec l'informatique ?", "Non. Nous partons de votre façon de travailler, pas de la technique. Vous nous montrez vos outils, vos fichiers et vos habitudes, et nous vous expliquons tout avec des mots simples."),
    ("Que contient le plan d'action ?", "Une synthèse écrite de vos process, vos tâches classées par priorité (urgent, à améliorer, ça marche) et les premières actions à mener, dans l'ordre."),
    ("Intervenez-vous dans tout le Var ?", "Oui. Depuis Saint-Maximin-la-Sainte-Baume, nous nous déplaçons dans tout le Var, le Pays d'Aix et la région marseillaise. Partout ailleurs, l'audit se fait en visio."),
]


def page_audit():
    corps = hero_page("Audit IA pour PME et TPE dans le Var", f"Nous comprenons {kw('votre entreprise.')}",
                      "Avant de toucher à vos outils, nous prenons le temps de voir comment vous travaillez vraiment.",
                      fond="bureau", mascottes=("chouette",),
                      suite=rdv("Réserver un appel gratuit", origine="Haut de page audit"))
    corps += f"""
<section class="section serre">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Vous vous reconnaissez ?</p>
<h2 class="titre">Une entreprise qui grandit, {kw("des outils qui ne suivent pas.")}</h2>
</div>
{constats(["Le même devis est retapé dans trois logiciels.", "Personne ne sait où est la dernière version du fichier.", "Vous découvrez les problèmes en fin de mois.", "Chaque équipe a sa méthode, et rien ne se recoupe."])}
</div>
</section>

<section class="section blanc">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Pendant l'audit</p>
<h2 class="titre">Comment se déroule {kw("un audit IA ?")}</h2>
</div>
<div class="grille g-3">
<div class="etape-photo"><div class="photo">{image("photos/diagnostiquer-tableau", "Une personne note l'organisation d'une entreprise sur un tableau blanc", 965, 539)}</div><h3>Diagnostiquer</h3><p>Nous nous posons avec vous et mettons à plat tous vos process. Nous écrivons vos habitudes pour voir où vous perdez du temps et des informations.</p></div>
<div class="etape-photo"><div class="photo">{image("photos/prioriser-post-it", "Une personne classe des post-it de couleur sur un mur", 1440, 549)}</div><h3>Prioriser</h3><p>Rouge, orange, vert : nous classons chaque tâche. Nous vous conseillons sur votre développement et sur ce que vos équipes peuvent faire.</p></div>
<div class="etape-photo"><div class="photo">{image("photos/conserver-bureau-mia", "Un carnet MIA Intelligence posé sur un bureau, à côté d'un ordinateur et d'un café", 656, 434)}</div><h3>Conserver</h3><p>Ce qui marche, nous le gardons et l'améliorons, pour faire monter toutes vos équipes en compétences.</p></div>
</div>
</div>
</section>

<section class="section" id="prix">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Pour commencer</p>
<h2 class="titre">Combien coûte {kw("un audit IA ?")}</h2>
</div>
<div class="grille g-2">
<div class="carte"><h3 class="titre-3">L'appel découverte</h3><p class="prix">Gratuit</p><p>Trente minutes pour nous parler de votre entreprise. Nous vous disons honnêtement si nous pouvons vous aider, et quel audit vous convient.</p>
<ul class="liste-simple"><li>30 minutes</li><li>Visio ou téléphone</li><li>Sans engagement</li></ul></div>
<div class="carte carte-nuit"><h3 class="titre-3">L'Audit IA Business</h3><p>Nous venons chez vous et faisons avec vous les trois étapes. Vous repartez avec une synthèse écrite et un plan d'action concret.</p>
<table class="tarifs">
<caption class="sr">Prix de l'Audit IA Business selon la taille de l'entreprise</caption>
<thead class="sr"><tr><th scope="col">Taille</th><th scope="col">Durée</th><th scope="col">Prix</th></tr></thead>
<tbody>
<tr><th scope="row">Moins de 10 salariés</th><td>4 h</td><td>350 €</td></tr>
<tr><th scope="row">10 à 30 salariés</th><td>1 journée</td><td>850 €</td></tr>
<tr><th scope="row">Plus de 30 salariés</th><td>Sur mesure</td><td>Sur devis</td></tr>
</tbody>
</table>
<p class="petit">Un acompte est demandé à la réservation de l'audit.</p></div>
</div>
<p class="mention">{TVA} Présentiel, ou visio si vous préférez.</p>
<p style="margin-top:20px"><a class="lien-fleche" href="/test-ia/">Faire le test gratuit : mon entreprise est-elle prête pour l'IA ? →</a></p>
</div>
</section>

<section class="section blanc">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Questions fréquentes</p>
<h2 class="titre">Vos questions {kw("sur l'audit IA.")}</h2>
</div>
{bloc_faq(FAQ_AUDIT)}
</div>
</section>
{appel_final(f"Prêt à faire le point ? {kw('Parlons-en.')}", "Trente minutes, gratuites et sans engagement.")}"""
    page("audit-ia-pme/", "Audit IA pour PME dans le Var et en Provence | MIA Intelligence",
         "Audit IA Business pour PME et TPE : nous mettons à plat vos process, repérons les pertes de temps et vous remettons un plan d'action. Dès 350 €.",
         corps, ld=[jsonld_faq(FAQ_AUDIT)], og_image="heros/bureau.jpg", priorite="0.9")


# ------------------------------------------------------------ automatisation
FAQ_AUTO = [
    ("Combien coûte l'automatisation pour une PME ?", "Chaque projet est différent, le prix est donc fixé sur devis, après l'audit ou l'appel découverte. Vous savez exactement ce que vous payez avant que nous commencions."),
    ("Faut-il changer de logiciels ?", "Non. Nous relions les outils que vous utilisez déjà. Nous ne remplaçons que ce qui ne fonctionne vraiment pas."),
    ("Combien de temps prend la mise en place ?", "Cela dépend de votre projet. Le calendrier est fixé avec vous dans le devis, et vous le suivez ensuite dans votre espace en ligne."),
    ("À qui appartiennent mes données ?", "À vous. Vos données restent dans vos outils, et vous en gardez la propriété."),
    ("Qui s'occupe de la maintenance ?", "Nous pouvons assurer la maintenance technique de vos automatisations, avec un abonnement mensuel prévu dans votre devis."),
]


def page_automatisation():
    mises = [
        ("Communication", "Vos publications préparées et programmées à partir de vos idées."),
        ("Administration", "Devis, factures et relances : saisis une fois, envoyés au bon moment."),
        ("Relation client", "Chaque demande est suivie, chaque client relancé. Rien ne se perd."),
        ("Tableau de bord", "Vos chiffres clés réunis sur un seul écran, toujours à jour."),
    ]
    cartes = "".join(f'<div class="carte casse"><h3 class="titre-3">{t}</h3><p class="prix">Sur devis</p><p>{d}</p></div>' for t, d in mises)
    cartes_apps = "".join(f'<div class="carte"><h3 class="titre-3">{t}</h3><p>{d}</p></div>' for t, d in CARTES_APPS)
    corps = hero_page("Automatisation et applications métier pour PME en Provence",
                      f"Nous automatisons {kw('vos tâches répétitives.')}",
                      "Nous relions vos outils entre eux pour que les ressaisies, les oublis et les relances à la main disparaissent.",
                      fond="atelier", mascottes=("renard",))
    corps += f"""
<section class="section serre">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Vous vous reconnaissez ?</p>
<h2 class="titre">Des journées pleines, {kw("mais pas de votre métier.")}</h2>
</div>
{constats(["Vous relancez vos clients un par un, à la main.", "Vos devis et factures passent d'un logiciel à l'autre.", "Vous publiez sur les réseaux quand vous avez le temps.", "Vos chiffres arrivent trop tard pour décider."])}
<p style="margin-top:24px"><a class="lien-fleche" href="/questions/relancer-ses-devis/">Comment relancer vos devis sans y passer vos soirées ? →</a></p>
</div>
</section>

<section class="section blanc">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Ce que nous mettons en place</p>
<h2 class="titre">Que peut-on automatiser {kw("dans une PME ?")}</h2>
<p class="intro">Nous composons avec les outils que vous utilisez déjà. Nous ne remplaçons que ce qui ne fonctionne vraiment pas.</p>
</div>
<div class="grille g-4">{cartes}</div>
<p class="mention">Chaque projet est différent : vous recevez un devis détaillé avant que nous commencions.</p>
</div>
</section>

<section class="section sombre" id="mia-apps">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Expertise dédiée · MIA Apps</p>
<h2 class="titre">Votre métier mérite {kw("ses propres outils.")}</h2>
<p class="intro">Une application à la mesure de votre métier, construite à partir de briques éprouvées (commandes, facturation, suivi de chantier, stock), puis adaptée à votre organisation et reliée à vos outils actuels.</p>
</div>
<div class="grille g-3">{cartes_apps}</div>
<div class="groupe-btn" style="justify-content:space-between;align-items:center;margin-top:32px">
<p class="mention" style="margin:0">Exemples de possibilités, non présentés comme des réalisations clients. Sur devis.</p>
<a class="btn btn-clair" href="/contact/">Imaginons votre application</a>
</div>
</div>
</section>

<section class="section">
<div class="contenu deux-colonnes">
<div>
<p class="surtitre">Pendant la mise en place</p>
<h2 class="titre">Vous suivez votre projet {kw("en temps réel.")}</h2>
<p class="intro" style="margin-bottom:28px">Chaque client a son espace en ligne. Vous y voyez où en est votre projet, ce qu'il reste à faire, et ce dont nous avons besoin de votre côté.</p>
<ul class="liste-points">
<li>Le calendrier de votre projet, étape par étape</li>
<li>La liste de ce que vous avez à fournir</li>
<li>Une messagerie pour poser vos questions</li>
</ul>
</div>
<figure>
<div class="capture">{image("photos/mia-pilotage-client-fictif", "Capture de l'espace de suivi de projet : avancement, calendrier des étapes et liste des éléments à fournir", 941, 938)}</div>
<figcaption>Exemple avec un client fictif : une boulangerie qui lance la commande en ligne.</figcaption>
</figure>
</div>
</section>

<section class="section blanc">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Questions fréquentes</p>
<h2 class="titre">Vos questions {kw("sur l'automatisation.")}</h2>
</div>
{bloc_faq(FAQ_AUTO)}
</div>
</section>
{appel_final(f"Par où commencer ? {kw('Parlons-en.')}", "Trente minutes, gratuites et sans engagement, pour voir ce qui vous ferait gagner le plus de temps.")}"""
    page("automatisation-applications-metier/",
         "Automatisation et applications métier pour PME · Var et Provence | MIA Intelligence",
         "Nous relions vos outils, automatisons vos tâches répétitives et créons des applications à la mesure de votre métier. Devis sur mesure, PME du Var et de Provence.",
         corps, ld=[jsonld_faq(FAQ_AUTO)], og_image="heros/atelier.jpg", priorite="0.9")


# ----------------------------------------------------------------- formation
FAQ_FORMATION = [
    ("Mes formations peuvent-elles être financées ?", "Oui. Nos formations sont finançables par votre OPCO via nos organismes partenaires certifiés Qualiopi."),
    ("Faut-il un niveau particulier ?", "Non. Pour le parcours en groupe, un test d'entrée valide votre niveau, et vous commencez là où vous en êtes."),
    ("Combien de personnes par session ?", "De 6 à 12 participants pour les formations en groupe. En dessous de 6 inscrits, la session est reportée."),
    ("Proposez-vous des formations IA dans le Var ?", "Oui. MIA Intelligence est basée à Saint-Maximin-la-Sainte-Baume et forme les dirigeants et les équipes des TPE et PME du Var, en présentiel dans vos locaux ou en visio."),
    ("Où ont lieu les formations ?", "Dans vos locaux, partout dans le Var : Saint-Maximin-la-Sainte-Baume, Brignoles, Draguignan, Fréjus, Toulon. Nous nous déplaçons aussi à Aix-en-Provence, Aubagne et Marseille. Partout ailleurs, la formation se fait en visio, aux mêmes conditions."),
    ("Peut-on arrêter « Mon IA, ma boîte » ?", "L'engagement est de 12 mois. Vous pouvez résilier à l'échéance avec un préavis d'un mois ; sans résiliation, l'accompagnement est reconduit pour 12 mois."),
]


def page_formation():
    corps = hero_page("Formation IA pour les entreprises du Var et de Provence",
                      f"Vous maîtrisez {kw('vos outils.')}",
                      "Nous formons vos équipes pour qu'elles utilisent leurs outils avec confiance, et vous pilotez avec les bons chiffres.",
                      fond="fin-de-journee", mascottes=("chouette", "renard"))
    corps += f"""
<section class="section serre">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Vous vous reconnaissez ?</p>
<h2 class="titre">Des outils achetés, {kw("mais peu utilisés.")}</h2>
</div>
{constats(["Vos équipes n'utilisent qu'une partie de leurs logiciels.", "Chacun a appris seul, et chacun fait à sa façon.", "L'IA vous intrigue, mais vous ne savez pas par où commencer.", "Vous ne savez pas mesurer ce que vos outils vous rapportent."])}
</div>
</section>

<section class="section blanc">
<div class="contenu">
<div class="entete-section">
<h2 class="titre">Comment former vos équipes {kw("à l'IA ?")}</h2>
</div>
<div class="grille g-3">
<div class="etape-simple"><h3>Former</h3><p>Nous partons de situations réelles de votre entreprise, pour que chacun reparte avec des gestes utiles dès le lendemain.</p></div>
<div class="etape-simple"><h3>Mesurer</h3><p>Nous suivons ce que les outils changent vraiment : temps gagné, tâches simplifiées, usages adoptés.</p></div>
<div class="etape-simple"><h3>Piloter</h3><p>Vous disposez des bons chiffres pour décider, et vos équipes savent faire évoluer leurs outils seules.</p></div>
</div>
</div>
</section>

<section class="section" id="formations">
<div class="contenu">
<div class="entete-section">
<h2 class="titre">Quelle formation {kw("pour votre entreprise ?")}</h2>
</div>
<div class="grille g-2">
<div class="carte formation"><h3 class="titre-3">Initiation à l'IA</h3><p class="prix">Sur devis</p><p>2 heures, en visio ou en présentiel. Comprendre ce que l'IA générative peut faire pour votre métier, et découvrir Claude, l'assistant que nous utilisons au quotidien, sur vos propres exemples.</p></div>
<div class="carte formation"><h3 class="titre-3">Le parcours de formations en groupe</h3><p class="prix">Sur devis</p><p>Quatre journées de 7 heures, de 6 à 12 participants. Chacun commence à son niveau, validé par un test d'entrée :</p>
<ol>
<li>Communiquer efficacement pour être visible et compris</li>
<li>Structurer sa communication et gagner du temps avec les outils digitaux et l'IA</li>
<li>Piloter sa communication et son marketing comme un dirigeant</li>
<li>Automatiser et piloter son activité avec l'IA</li>
</ol></div>
<div class="carte formation"><h3 class="titre-3">La formation individuelle</h3><p class="prix">Sur devis</p><p>Un apprentissage de l'IA adapté à votre niveau et à votre métier, à votre rythme.</p></div>
<div class="carte formation"><h3 class="titre-3">La prise en main de vos nouveaux outils</h3><p class="prix">Sur devis</p><p>Après une mise en place, nous accompagnons vos équipes jusqu'à ce qu'elles soient autonomes.</p></div>
</div>
<p class="mention">Toutes les formations se déroulent en présentiel ou en visio, aux mêmes conditions.</p>
</div>
</section>

<section class="section blanc" id="mon-ia-ma-boite">
<div class="contenu">
<div class="bloc-abonnement">
<h2 class="titre">Mon IA, ma boîte : {kw("un an pour devenir autonome.")}</h2>
<p class="intro">Un accompagnement de 12 mois pour installer l'IA dans votre entreprise. C'est vous qui construisez, avec nos conseils à chaque étape.</p>
<div class="colonnes">
<div>
<h3>Les étapes</h3>
<ol class="parcours-12">
<li><span class="quand">Mois 1 et 2</span><span class="quoi">Installer</span></li>
<li><span class="quand">Mois 3 et 4</span><span class="quoi">Mettre à plat</span></li>
<li><span class="quand">Mois 5 à 7</span><span class="quoi">Construire</span></li>
<li><span class="quand">Mois 8 à 10</span><span class="quoi">Connecter</span></li>
<li><span class="quand">Mois 11 et 12</span><span class="quoi">Devenir autonome</span></li>
</ol>
</div>
<div>
<h3>Ce qui est compris</h3>
<ul class="liste-points">
<li>Une visio d'une heure par mois</li>
<li>Une messagerie, avec une réponse sous 48 heures</li>
</ul>
</div>
</div>
<div class="bas">
<p class="prix-abonnement">120 € par mois</p>
<p class="engagement">Engagement de 12 mois</p>
{bouton_abonnement()}
</div>
<p class="mention">Les agents et automatisations sur mesure font l'objet d'un devis séparé. {TVA}</p>
<p style="margin-top:16px"><a class="lien-fleche" href="/mon-ia-ma-boite/">Découvrir Mon IA, ma boîte →</a></p>
</div>
</div>
</section>

<section class="section" id="financement">
<div class="contenu">
<div class="financement">
<h2 class="titre">Faites financer {kw("votre formation.")}</h2>
<p class="intro">Formations finançables par votre OPCO via nos organismes partenaires certifiés Qualiopi.</p>
<p class="mention">Déclaration d'activité enregistrée sous le numéro 93830896883 auprès du préfet de région Provence-Alpes-Côte d'Azur. Cet enregistrement ne vaut pas agrément de l'État.</p>
</div>
</div>
</section>

<section class="section blanc">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Questions fréquentes</p>
<h2 class="sr">Questions fréquentes sur les formations</h2>
</div>
{bloc_faq(FAQ_FORMATION)}
</div>
</section>
{bloc_zone(avec_carte=False)}
{appel_final(f"Envie de faire monter vos équipes en compétences ? {kw('Parlons-en.')}")}"""
    page("formation-ia-entreprise/", "Formation IA pour entreprises · Var et Provence | MIA Intelligence",
         "Formations à l'IA et aux outils digitaux pour dirigeants et équipes, en présentiel ou en visio. Financement OPCO possible. Accompagnement « Mon IA, ma boîte ».",
         corps, ld=[jsonld_faq(FAQ_FORMATION)], og_image="heros/fin-de-journee.jpg", priorite="0.9", abonnement=True)


# ----------------------------------------------------------- qui sommes-nous
def page_equipe():
    expertises = [
        ("Stratégie et marketing", "Pour mettre l'IA au service de vos vrais objectifs d'entreprise, pas l'inverse."),
        ("Développement", "Quand votre projet demande une application sur mesure."),
        ("Bases de données", "Pour des données bien rangées, fiables et faciles à retrouver."),
        ("Cybersécurité", "Pour protéger vos fichiers, vos accès et les données de vos clients."),
        ("Communication", "Pour faire vivre votre image et vos réseaux sociaux au quotidien."),
        ("Ressources humaines", "Pour accompagner vos équipes quand leurs outils changent."),
    ]
    cartes = "".join(f'<div class="carte"><h3 class="expertise">{t}</h3><p>{d}</p></div>' for t, d in expertises)
    corps = hero_page("Laëtitia Coloré et l'équipe MIA Intelligence", f"Une équipe d'experts {kw('mobilisée pour vous.')}",
                      "MIA Intelligence aide les PME et les TPE de Provence à faire entrer leur entreprise dans l'ère de l'IA, sans tout remplacer. Notre conviction : l'IA est un outil au service de votre développement, jamais une fin en soi.")
    corps += f"""
<section class="section">
<div class="contenu">
<h2 class="sr">La fondatrice</h2>
<p class="fondatrice">Laëtitia Coloré a fondé MIA après 15 ans d'entrepreneuriat et 6 ans dans la stratégie et le marketing. Elle utilise l'automatisation et l'IA au quotidien depuis 2024, et coordonne chaque projet : vous gardez un seul interlocuteur, du premier appel à l'autonomie de vos équipes.</p>
{bloc_chiffres()}
<div class="photo-large">{image("photos/equipe-table-de-travail", "Une équipe au travail autour d'une table", 1429, 551)}</div>
</div>
</section>

<section class="section blanc serre">
<div class="contenu">
<h2 class="titre">Un label reconnu</h2>
<div class="ligne-fn">
<a class="ecrin" href="{FRANCE_NUM}" target="_blank" rel="noopener">{logo_france_num()}</a>
<p>Laëtitia Coloré est Activatrice France Num. France Num est l'initiative de l'État pour la transformation numérique des TPE et PME : ses activateurs sont des professionnels référencés pour accompagner les entreprises.</p>
</div>
<p style="margin-top:16px"><a class="lien-fleche" href="{FRANCE_NUM}" target="_blank" rel="noopener">Voir notre fiche France Num</a></p>
</div>
</section>

<section class="section">
<div class="contenu">
<h2 class="sr">Nos expertises</h2>
<div class="grille g-3">{cartes}</div>
{bloc_ethique()}
</div>
</section>

<section class="appel-final">
<div class="contenu">
<h2 class="titre">Vous êtes expert et partagez ces valeurs ? {kw("Rejoignez notre réseau.")}</h2>
<p class="sr">Écrivez-nous pour rejoindre le réseau.</p>
<a class="btn btn-plein" href="/contact/">Nous écrire</a>
</div>
</section>"""
    page("qui-sommes-nous/", "Laëtitia Coloré et l'équipe MIA · Agence IA dans le Var",
         "Laëtitia Coloré, fondatrice de MIA Intelligence et Activatrice France Num, et son équipe accompagnent les TPE et PME du Var et de Provence pour adopter l'IA.",
         corps, og_image="photos/equipe-table-de-travail.jpg")


# ------------------------------------------------------------------- contact
def page_contact():
    secteurs = "".join(f"<option>{lib}</option>" for _i, lib, _m, _p in SECTEURS)
    corps = hero_page("Contact", f"Parlons de {kw('votre entreprise.')}",
                      "Trente minutes pour faire le point, sans engagement. Au téléphone, en visio ou chez vous.")
    corps += f"""
<section class="section">
<div class="contenu">
<div class="reservation">
{mascotte("renard", 120, lazy=False)}
<div class="texte">
<h2>Réserver mon appel de 30 minutes</h2>
<p>Trente minutes, gratuites et sans engagement.</p>
{rdv("Réserver mon appel de 30 minutes", origine="Page contact")}
</div>
</div>
<div class="contact-grille">
<form class="formulaire" id="formulaire-contact" method="post" action="mailto:{EMAIL}" enctype="text/plain"
 data-objet="Demande depuis le site MIA Intelligence"
 data-merci="{attr("Merci, votre message est bien parti. Nous vous répondons rapidement.")}"
 data-erreur="{attr("L'envoi n'a pas fonctionné. Vous pouvez nous écrire à " + EMAIL + ".")}">
<h2>Nous écrire</h2>
<div class="champs">
<div class="champ"><label for="c-nom">Nom</label><input id="c-nom" name="nom" type="text" autocomplete="name" required data-libelle="Nom"></div>
<div class="champ"><label for="c-entreprise">Entreprise</label><input id="c-entreprise" name="entreprise" type="text" autocomplete="organization" required data-libelle="Entreprise"></div>
<div class="champ"><label for="c-salaries">Nombre de salariés</label><select id="c-salaries" name="nombre_de_salaries" required data-libelle="Nombre de salariés"><option value="">Choisir</option><option>Moins de 10</option><option>10 à 30</option><option>Plus de 30</option></select></div>
<div class="champ"><label for="c-secteur">Secteur</label><select id="c-secteur" name="secteur" required data-libelle="Secteur"><option value="">Choisir</option>{secteurs}</select></div>
<div class="champ"><label for="c-email">E-mail</label><input id="c-email" name="email" type="email" autocomplete="email" required data-libelle="E-mail"></div>
<div class="champ"><label for="c-tel">Téléphone <span class="facultatif">(facultatif)</span></label><input id="c-tel" name="telephone" type="tel" autocomplete="tel" data-libelle="Téléphone"></div>
<div class="champ large"><label for="c-message">Message</label><textarea id="c-message" name="message" required data-libelle="Message"></textarea></div>
<label class="champ-case"><input type="checkbox" name="consentement" value="oui" required><span>J'accepte que mes données soient utilisées pour répondre à ma demande. <a href="/confidentialite/">Confidentialité</a></span></label>
</div>
<button class="btn btn-plein" type="submit">Envoyer</button>
<p id="retour-formulaire" role="status" aria-live="polite"></p>
</form>
<div class="coordonnees">
<h2>Coordonnées</h2>
<ul>
<li><a href="tel:{TELEPHONE_LIEN}">{TELEPHONE}</a></li>
<li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
<li>Saint-Maximin-la-Sainte-Baume (83470), Var</li>
</ul>
<div class="ligne-fn">
<a class="ecrin" href="{FRANCE_NUM}" target="_blank" rel="noopener">{logo_france_num()}</a>
<p>Vous nous avez trouvés sur France Num ? Votre premier rendez-vous est gratuit.</p>
</div>
</div>
</div>
</div>
</section>
{bloc_zone(avec_carte=False)}"""
    page("contact/", "Contact et rendez-vous | MIA Intelligence, Saint-Maximin-la-Sainte-Baume",
         "Trente minutes pour faire le point, sans engagement. Au téléphone, en visio ou chez vous. MIA Intelligence, Saint-Maximin-la-Sainte-Baume, Var.",
         corps, priorite="0.8")


# ---------------------------------------------------------------- test gratuit
def page_test():
    dims = json.loads((RACINE / "contenu" / "test-ia.json").read_text(encoding="utf-8"))
    donnees = json.dumps(dims, ensure_ascii=False).replace("</", "<\\/")
    donnees = typo_texte(donnees)
    corps = hero_page("Test gratuit", f"Mon entreprise est-elle {kw('prête pour l\'IA ?')}",
                      "Un test en 18 questions pour savoir où vous en êtes vraiment, et ce que vous pouvez faire concrètement dès maintenant.",
                      mascottes=("chouette",))
    corps += f"""
<section class="section" id="test-ia" data-test>
<div class="contenu test">
<div data-ecran="intro">
<ul class="etiquettes"><li>5 minutes</li><li>18 questions</li><li>Score personnalisé</li><li>Sans inscription</li></ul>
<p style="margin:28px 0 40px"><button class="btn btn-plein" type="button" data-action="demarrer">Démarrer le test</button></p>
<ul class="chiffres">
<li><span class="nombre">58 %</span><span class="legende">des dirigeants pensent que l'IA est une question de survie à 3 ans</span><span class="source">Bpifrance Le Lab, juin 2025</span></li>
<li><span class="nombre">2 sur 3</span><span class="legende">ne savent pas par où commencer dans leur propre entreprise</span><span class="source">Bpifrance Le Lab, 2025</span></li>
<li><span class="nombre">5 %</span><span class="legende">seulement utilisent l'IA pour automatiser de vraies tâches quotidiennes</span><span class="source">Baromètre France Num, 2025</span></li>
</ul>
</div>
<div data-ecran="questions" hidden>
<div class="progression"><p><span data-role="etape"></span><span data-role="compte"></span></p><div class="piste"><div class="avance" data-role="avance"></div></div></div>
<div class="theme"><p class="numero" data-role="numero"></p><div><h2 class="titre-3" data-role="theme" tabindex="-1"></h2><p data-role="description"></p></div></div>
<div data-role="questions"></div>
<div class="groupe-btn" style="justify-content:space-between;margin-top:28px">
<button class="btn btn-discret" type="button" data-action="retour">Retour</button>
<button class="btn btn-plein" type="button" data-action="suite" data-suite="Suite" data-fin="Voir mon résultat">Suite</button>
</div>
</div>
<div data-ecran="resultat" hidden>
<div class="encadre-nuit resultat">
<h2 class="titre-3" tabindex="-1" data-role="titre-resultat">Votre résultat</h2>
<p class="score"><span data-role="score">0</span> sur 72</p>
<p class="niveau" data-role="niveau"></p>
<p data-role="commentaire"></p>
</div>
<h3 class="titre-3" style="margin:40px 0 20px">Détail par dimension</h3>
<div class="grille g-3" data-role="details"></div>
<div class="encadre-final" style="margin-top:40px">
{mascotte("renard", 100)}
<div class="texte">
<h2>Transformez ce test {kw("en plan d'action.")}</h2>
<p>En 30 minutes, nous relisons vos résultats avec vous et repérons les deux ou trois actions à fort impact pour votre entreprise. C'est gratuit. Ce test n'est pas une analyse : le compte rendu complet de votre activité, c'est l'Audit IA Business, à partir de 350 €.</p>
<div class="groupe-btn">
{rdv("Réserver mon appel de 30 minutes", origine="Test gratuit")}
<a class="btn btn-contour" href="/audit-ia-pme/">Découvrir l'audit</a>
</div>
</div>
</div>
<p style="margin-top:24px"><button class="btn btn-discret" type="button" data-action="recommencer">Recommencer le test</button></p>
</div>
<script type="application/json" id="donnees-test">{donnees}</script>
<script type="application/json" id="niveaux-test">{typo_texte(json.dumps(NIVEAUX_TEST, ensure_ascii=False))}</script>
<noscript><p>Ce test a besoin de JavaScript pour fonctionner.</p></noscript>
</div>
</section>"""
    page("test-ia/", "Mon entreprise est-elle prête pour l'IA ? Test gratuit en 18 questions | MIA Intelligence",
         "Test gratuit en 18 questions et 5 minutes, sans inscription : découvrez si votre entreprise est prête pour l'IA et par où commencer.",
         corps, priorite="0.7", scripts='\n<script src="/assets/js/test-ia.js" defer></script>')


NIVEAUX_TEST = [
    [24, "Pas encore prêt(e)", "L'IA serait contre-productive dans votre situation actuelle. Commençons par structurer vos bases : c'est ce qui fera vraiment la différence."],
    [44, "En bonne voie", "Vous avez les fondations. 2 ou 3 dimensions clés à renforcer, et vous pouvez déployer vos premiers outils avec un vrai retour sur investissement."],
    [60, "Prêt(e) à démarrer", "Votre entreprise est bien positionnée. Un accompagnement ciblé suffit pour lancer les premiers cas d'usage et mesurer les gains concrets."],
    [72, "Prêt(e) à accélérer", "Vous pouvez déployer l'IA sur plusieurs axes simultanément. Le potentiel de gain dans votre entreprise est immédiat et mesurable."],
]


# -------------------------------------------------------------- pages légales
def pages_legales():
    for chemin, fichier, titre, desc in [
        ("mentions-legales/", "mentions-legales", "Mentions légales", "Mentions légales du site mia-intelligence.com : éditeur, hébergement, propriété intellectuelle et données personnelles."),
        ("confidentialite/", "confidentialite", "Politique de confidentialité", "Politique de confidentialité de MIA Intelligence : données collectées, finalités, durées de conservation et droits."),
        ("cgv/", "cgv", "Conditions générales de vente", "Conditions générales de vente de MIA Intelligence : devis, prix, paiement, formations, données personnelles et résiliation."),
        ("cookies/", "cookies", "Gestion des cookies", "Gestion des cookies sur le site mia-intelligence.com : cookies utilisés et moyens de les gérer."),
    ]:
        texte = (RACINE / "contenu" / "legal" / f"{fichier}.html").read_text(encoding="utf-8")
        corps = hero_page(titre, titre) .replace(f'<p class="hero-titre">{titre}</p>\n', "") \
            .replace('<h1 class="surtitre">', '<h1 class="hero-titre">')
        corps += f'\n<div class="legal">\n{texte}\n</div>'
        page(chemin, f"{titre} | MIA Intelligence", desc, corps, priorite="0.2")
    # Page 404
    corps = hero_page("x", "x").replace('<p class="hero-titre">x</p>\n', "") \
        .replace('<h1 class="surtitre">x</h1>', '<h1 class="hero-titre">Cette page n\'existe pas.</h1>')
    corps += """
<div class="legal">
<p>La page que vous cherchez a peut-être changé d'adresse.</p>
<p><a class="btn btn-plein" href="/">Retour à l'accueil</a></p>
</div>"""
    page("404/", "Page introuvable | MIA Intelligence", "Page introuvable.", corps, indexable=False)
    (RACINE / "404.html").write_text((RACINE / "404" / "index.html").read_text(encoding="utf-8"), encoding="utf-8")
    (RACINE / "404" / "index.html").unlink()
    (RACINE / "404").rmdir()


# -------------------------------------------------------------- redirections
REDIRECTIONS = {
    "je-comprends.html": "/audit-ia-pme/",
    "audit.html": "/test-ia/",
    "diagnostic.html": "/test-ia/",
    "j-automatise.html": "/automatisation-applications-metier/",
    "comment-ca-fonctionne.html": "/automatisation-applications-metier/",
    "je-maitrise.html": "/formation-ia-entreprise/",
    "formation-claude-mensuel.html": "/formation-ia-entreprise/",
    "mon-claude-ma-boite.html": "/mon-ia-ma-boite/",
    "qui-suis-je.html": "/qui-sommes-nous/",
    "questions-frequentes.html": "/",
    "mentions-legales.html": "/mentions-legales/",
    "politique-confidentialite.html": "/confidentialite/",
    "cookies.html": "/cookies/",
}


def redirections(capsules):
    table = dict(REDIRECTIONS)
    for c in capsules:
        if c.get("ancienne_url"):
            table[c["ancienne_url"]] = c["url"]
    for ancienne, cible in table.items():
        absolue = SITE + cible
        canonique = absolue.split("#")[0]
        doc = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cette page a changé d’adresse | MIA Intelligence</title>
<link rel="canonical" href="{canonique}">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/logo/favicon-32.png">
<meta http-equiv="refresh" content="0; url={absolue}">
<script>window.location.replace("{absolue}");</script>
</head>
<body>
<p>Cette page a changé d’adresse. <a href="{absolue}">Cliquez ici si rien ne se passe.</a></p>
</body>
</html>
"""
        (RACINE / ancienne).write_text(doc, encoding="utf-8")
    return table


# ------------------------------------------------------- sitemap, robots, llms
def fichiers_referencement(capsules):
    lignes = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url, maj, prio in PAGES_SITEMAP:
        lignes.append(f"  <url><loc>{url}</loc><lastmod>{maj}</lastmod><priority>{prio}</priority></url>")
    lignes.append("</urlset>")
    (RACINE / "sitemap.xml").write_text("\n".join(lignes) + "\n", encoding="utf-8")
    (RACINE / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    liste = "\n".join(f"- [Capsule n° {c['numero']} — {c['titre_complet']}]({SITE}{c['url']}) ({c['mois']})" for c in capsules)
    llms = f"""# MIA Intelligence

> MIA Intelligence aide les PME et TPE de Provence à relier leurs outils, automatiser leurs tâches et former leurs équipes à l'IA. Saint-Maximin-la-Sainte-Baume, Var, France.

## Qui

- MIA Intelligence est le nom commercial de Laëtitia Coloré, entreprise individuelle.
- Laëtitia Coloré, fondatrice, coordonne chaque projet : 15 ans d'entrepreneuriat, plus de 300 personnes formées.
- Laëtitia Coloré est Activatrice France Num : {FRANCE_NUM}
- Site : {SITE}
- Contact : {EMAIL} · {TELEPHONE}
- LinkedIn : {LINKEDIN}

## La méthode MIA CAM

- Comprendre : nous observons votre façon de travailler, repérons les pertes de temps et choisissons avec vous par quoi commencer. {SITE}/audit-ia-pme/
- Automatiser : nous créons vos applications, relions vos outils entre eux et automatisons les tâches qui le méritent. {SITE}/automatisation-applications-metier/
- Maîtriser : nous formons vos équipes pour qu'elles utilisent leurs outils avec confiance, et vous pilotez avec les bons chiffres. {SITE}/formation-ia-entreprise/

## Offres et prix

TVA non applicable, article 293 B du CGI.

| Offre | Durée | Prix |
| --- | --- | --- |
| Appel découverte | 30 minutes | Gratuit |
| Audit IA Business, moins de 10 salariés | 4 h | 350 € |
| Audit IA Business, 10 à 30 salariés | 1 journée | 850 € |
| Audit IA Business, plus de 30 salariés | Sur mesure | Sur devis |
| Automatisation et applications métier (MIA Apps) | Selon le projet | Sur devis |
| Formations IA | Selon la formation | Sur devis |
| Mon IA, ma boîte (accompagnement, {SITE}/mon-ia-ma-boite/) | Engagement de 12 mois | 120 € par mois |

Formations finançables par votre OPCO via nos organismes partenaires certifiés Qualiopi.

## Où

Nous nous déplaçons chez vous dans le Var, le Pays d'Aix et la région marseillaise. Partout ailleurs, nous travaillons en visio.

{COMMUNES}

## La Capsule IA

Chaque mois, nous trions ce qui change vraiment pour votre entreprise.

{liste}
"""
    (RACINE / "llms.txt").write_text(typo_texte(llms), encoding="utf-8")


# ------------------------------------------------------------ Mon IA, ma boîte
FAQ_ABONNEMENT = [
    ("Peut-on arrêter « Mon IA, ma boîte » ?", "L'engagement est de 12 mois. Vous pouvez résilier à l'échéance avec un préavis d'un mois ; sans résiliation, l'accompagnement est reconduit pour 12 mois."),
    ("Combien coûte l'accompagnement ?", "120 € par mois, avec un engagement de 12 mois. TVA non applicable, article 293 B du CGI."),
    ("Faut-il déjà utiliser l'IA ?", "Non. Les deux premiers mois servent à installer votre assistant IA et à prendre les premiers réflexes."),
    ("Qui construit, concrètement ?", "Vous. Nous vous conseillons, nous vous montrons et nous corrigeons le tir, mais c'est vous qui créez vos projets et vos modèles : c'est la seule façon d'être autonome au bout des douze mois."),
    ("Les automatisations sont-elles comprises ?", "Non. Les agents et automatisations sur mesure font l'objet d'un devis séparé."),
]


def page_abonnement():
    etapes = [
        ("Mois 1 et 2", "Installer", "Nous configurons votre assistant IA pour votre activité : compte, projets, instructions personnalisées et premiers réflexes au quotidien."),
        ("Mois 3 et 4", "Mettre à plat", "Nous passons en revue vos tâches répétitives et vos documents types. Nous décidons avec vous ce que l'IA prend en charge et ce qui reste à vous."),
        ("Mois 5 à 7", "Construire", "Vous créez vos modèles de travail : devis, réponses clients, publications, comptes rendus. Nous vous guidons, vous gardez la main."),
        ("Mois 8 à 10", "Connecter", "L'IA entre dans vos outils du quotidien : agenda, messagerie, fichiers. Les premières routines tournent sans vous."),
        ("Mois 11 et 12", "Devenir autonome", "Vous savez faire évoluer vos usages seul. Nous faisons le bilan de l'année et fixons la suite, avec ou sans nous."),
    ]
    parcours = "".join(
        f'<li class="carte etape-parcours"><p class="quand">{q}</p><h3 class="titre-3">{t}</h3><p>{d}</p></li>'
        for q, t, d in etapes)
    publics = [
        ("Dirigeants de TPE et de PME", "Vous portez tout : commercial, devis, organisation, communication. L'IA peut vous épauler sur chaque front, encore faut-il savoir comment lui demander."),
        ("Artisans", "Votre valeur est sur le chantier ou à l'atelier, pas derrière un écran. Objectif : que l'IA vous libère de la paperasse et des écrits, sans vous compliquer la vie."),
        ("Commerçants", "Vos journées se passent en boutique, au contact des clients. Objectif : que l'IA prépare vos réponses, vos publications et vos courriers pendant que vous servez."),
    ]
    cartes_publics = "".join(f'<div class="carte"><h3 class="titre-3">{t}</h3><p>{d}</p></div>' for t, d in publics)
    conditions = [
        ("Démarrage", "Un appel découverte gratuit de 30 minutes, ou un démarrage directement en ligne."),
        ("Engagement", "12 mois : le temps d'installer de vraies habitudes et d'arriver à l'autonomie."),
        ("Résiliation", "À l'échéance des 12 mois, avec un préavis d'un mois. Sans résiliation, l'accompagnement est reconduit pour 12 mois."),
        ("Facturation", "120 € par mois, chaque mois. Pas de paiement annuel."),
    ]
    cartes_conditions = "".join(f'<div class="carte casse"><h3 class="titre-3">{t}</h3><p>{d}</p></div>' for t, d in conditions)
    corps = hero_page("Accompagnement IA sur 12 mois pour TPE et PME",
                      f"Mon IA, ma boîte : {kw('un an pour devenir autonome.')}",
                      "Un accompagnement de 12 mois pour installer l'IA dans votre entreprise. C'est vous qui construisez, avec nos conseils à chaque étape.",
                      fond="fin-de-journee", mascottes=("chouette", "renard"),
                      suite='<div class="groupe-btn">' + bouton_abonnement("btn btn-plein")
                      + rdv("Réserver un appel de 30 minutes", "btn btn-contour", "Haut de page Mon IA, ma boîte") + "</div>")
    corps += f"""
<section class="section serre">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Vous vous reconnaissez ?</p>
<h2 class="titre">Utiliser l'IA, oui. {kw("Bien l'utiliser, c'est autre chose.")}</h2>
</div>
{constats(["Vous utilisez l'IA, sans savoir si vous l'utilisez bien.", "Vous n'avez personne à qui poser vos questions.", "Les nouveautés sortent vite, et les tutoriels ne parlent jamais de votre métier.", "Autour de vous, personne ne pratique vraiment."])}
</div>
</section>

<section class="section blanc">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Pour qui ?</p>
<h2 class="titre">Pensé pour ceux qui {kw("font tourner leur boîte.")}</h2>
</div>
<div class="grille g-3 casse-fond">{cartes_publics}</div>
<p class="mention">Pas besoin d'avoir déjà travaillé avec MIA.</p>
</div>
</section>

<section class="section" id="parcours">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Le parcours</p>
<h2 class="titre">Combien de temps dure {kw("l'accompagnement ?")}</h2>
<p class="intro">Douze mois, découpés en cinq étapes. Chaque étape s'appuie sur la précédente, pour que l'IA devienne un vrai outil de travail et pas un gadget de plus.</p>
</div>
<ol class="grille g-3 parcours-cartes">{parcours}</ol>
</div>
</section>

<section class="section blanc">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Le contenu</p>
<h2 class="titre">Ce qui est compris, {kw("et ce qui ne l'est pas.")}</h2>
</div>
<div class="grille g-2">
<div class="carte carte-nuit"><h3 class="titre-3">Compris chaque mois</h3>
<ul class="liste-points" style="margin-top:16px">
<li>Une visio d'une heure par mois : bilan, nouveautés, cas pratiques, objectif du mois suivant</li>
<li>Une messagerie, avec une réponse sous 48 heures</li>
<li>Un suivi dans la durée : rien ne se perd d'un mois sur l'autre</li>
</ul>
<p class="petit">La messagerie n'est pas un service d'urgence : c'est un fil de questions et de réponses, au rythme de votre activité.</p></div>
<div class="carte casse"><h3 class="titre-3">Non compris</h3>
<ul class="liste-points" style="margin-top:16px">
<li>Les agents et automatisations sur mesure font l'objet d'un devis séparé.</li>
<li>Une formation structurée avec support pédagogique : voir <a href="/formation-ia-entreprise/#formations">nos formations</a>.</li>
</ul></div>
</div>
</div>
</section>

<section class="section serre">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Quel outil ?</p>
<h2 class="titre">Avec l'outil {kw("que vous utilisez déjà.")}</h2>
<p class="intro">Nous utilisons Claude au quotidien. L'accompagnement se fait aussi avec ChatGPT, Mistral, Gemini ou un autre outil : nous en parlons lors de l'appel découverte.</p>
</div>
</div>
</section>

<section class="section blanc" id="conditions">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Comment ça marche</p>
<h2 class="titre">Des conditions {kw("simples et claires.")}</h2>
</div>
<div class="grille g-4">{cartes_conditions}</div>
<div class="encart-abonnement">
<div><h3 class="titre-3">Mon IA, ma boîte</h3><p>Un an d'accompagnement pour installer l'IA dans votre entreprise et devenir autonome. Engagement de 12 mois.</p></div>
<div class="cote"><p class="prix-abonnement">120 € par mois</p>{bouton_abonnement()}</div>
</div>
<p class="mention">Les agents et automatisations sur mesure font l'objet d'un devis séparé. {TVA}</p>
</div>
</section>

<section class="section">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Questions fréquentes</p>
<h2 class="titre">Vos questions {kw("sur l'accompagnement.")}</h2>
</div>
{bloc_faq(FAQ_ABONNEMENT)}
</div>
</section>
{appel_final(f"Envie d'en parler d'abord ? {kw('Parlons-en.')}", "Trente minutes, gratuites et sans engagement.")}"""
    page("mon-ia-ma-boite/", "Mon IA, ma boîte : accompagnement IA sur 12 mois pour TPE et PME | MIA Intelligence",
         "Mon IA, ma boîte : un accompagnement de 12 mois pour installer l'IA dans votre entreprise et devenir autonome. Une visio par mois, une messagerie, 120 € par mois.",
         corps, ld=[jsonld_faq(FAQ_ABONNEMENT)], og_image="heros/fin-de-journee.jpg", priorite="0.8", abonnement=True)


# ------------------------------------------------------------------ page AIM
VIDEO_AIM = "FYEPJSXx-KE"
FAQ_AIM = [
    ("Peut-on revoir le workshop ?", "Oui. Le workshop a eu lieu le 25 septembre 2026 à l'AIM Marseille, à l'Orange Vélodrome. La vidéo complète est en haut de cette page."),
    ("À qui s'adressait ce workshop ?", "Aux commerçants, artisans et dirigeants de TPE qui se demandent si l'IA peut leur servir à autre chose qu'à écrire des posts, et à tous ceux qui les accompagnent : experts-comptables, chambres consulaires, collectivités, réseaux d'entreprises."),
    ("Faut-il s'y connaître en informatique pour suivre ?", "Non. Il n'y a rien à installer, rien à comprendre techniquement, et un seul mot de jargon dans les quarante minutes. Si vous tenez un commerce, vous suivrez la vidéo sans difficulté."),
    ("Je n'ai pas pu venir le 25. Ai-je tout raté ?", "Non. La vidéo est en haut de cette page. Vous pouvez aussi laisser votre adresse un peu plus haut pour recevoir le récap complet, avec ce qui a été montré sur scène et les chiffres."),
]


def page_aim():
    points = [
        "Aucune slide. Aucune démo enregistrée. Ce qui s'affichait à l'écran s'est construit devant la salle, pendant que je parlais.",
        "Une seule journée de commerce, du matin à la fermeture. Ce sont les moments les plus banals qui coûtent le plus cher.",
        "À deux reprises, c'est la salle qui a décidé de la suite. Depuis son siège, sans monter sur scène.",
        "Une chose s'est passée hors de l'écran. Dans ma poche. Vous comprendrez en regardant la vidéo.",
        "Et une dernière phrase, à la toute fin, que je ne peux pas écrire ici.",
    ]
    cartes = "".join(f'<li class="carte"><p class="chiffre-etape" aria-hidden="true">{i}</p><p>{t}</p></li>' for i, t in enumerate(points, 1))
    corps = hero_page("Workshop IA · AIM Marseille 2026 · Orange Vélodrome",
                      f"Le Commerce {kw('de Demain')}",
                      "Une commerçante seule dans sa boutique. Une journée entière, de l'ouverture à la fermeture. Et l'intelligence artificielle au travail à côté d'elle, en direct, sans rien d'enregistré.",
                      fond="atelier", mascottes=("chouette", "renard"),
                      suite='<p class="article-meta">Vendredi 25 septembre 2026, 14 h · Workshop de 40 minutes · Par Laëtitia Coloré, fondatrice de MIA Intelligence</p>'
                      '<div class="groupe-btn" style="margin-top:28px"><a class="btn btn-plein" href="#video">Voir la vidéo</a>'
                      '<a class="btn btn-contour" href="#recevoir-le-recap">Recevoir le récap</a></div>')
    corps += f"""
<section class="section" id="video">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">La vidéo</p>
<h2 class="titre">Revoir {kw("le workshop.")}</h2>
<p class="intro">Je n'ai pas montré l'IA qui fait joli. J'ai montré l'IA qui fait gagner de l'argent à une commerçante seule dans sa boutique. Quarante minutes, une seule journée de travail déroulée du matin au soir, et des chiffres que vous pouvez vérifier.</p>
</div>
<div class="lecteur"><iframe src="https://www.youtube-nocookie.com/embed/{VIDEO_AIM}" title="{attr("Le Commerce de Demain, workshop IA à l'AIM Marseille 2026")}" loading="lazy" allow="accelerometer; encrypted-media; gyroscope; picture-in-picture; fullscreen" allowfullscreen></iframe></div>
<p style="margin-top:16px"><a class="lien-fleche" href="https://youtu.be/{VIDEO_AIM}" target="_blank" rel="noopener">Voir la vidéo sur YouTube →</a></p>
</div>
</section>

<section class="section blanc">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Le rendez-vous</p>
<h2 class="titre">L'AIM Marseille, {kw("à l'Orange Vélodrome.")}</h2>
<p class="intro">L'AIM (Artificial Intelligence Marseille) est revenue pour sa quatrième édition les 24 et 25 septembre 2026 à l'Orange Vélodrome. Deux jours consacrés au basculement des entreprises et des économies vers l'intelligence artificielle, avec des keynotes données depuis la pelouse du stade.</p>
<p class="intro" style="margin-top:16px">Mon workshop, « Le Commerce de Demain », a eu lieu le vendredi 25 septembre à 14 h et a duré quarante minutes. Il s'adressait aux commerçants, aux artisans, aux dirigeants de TPE, et à tous ceux qui les accompagnent.</p>
</div>
<p style="margin-top:20px"><a class="lien-fleche" href="https://aim-marseille.com/fr" target="_blank" rel="noopener">Le site de l'AIM 2026 →</a></p>
</div>
</section>

<section class="section">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Sur scène</p>
<h2 class="titre">Ce qui s'est passé {kw("sur scène.")}</h2>
<p class="intro">Le reste est dans la vidéo.</p>
</div>
<ol class="grille g-3" style="list-style:none">{cartes}</ol>
</div>
</section>

<section class="section sombre" id="recevoir-le-recap">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Le récap</p>
<h2 class="titre">Vous n'avez pas pu venir ? {kw("Recevez le récap.")}</h2>
<p class="intro">Laissez votre adresse : vous recevrez le récap complet du workshop, avec ce qui a été montré, les chiffres, et ce que ça donne dans votre métier.</p>
</div>
<form class="recap" id="recap-form"
 data-merci="{attr("C'est noté. Le récap part sur votre adresse. À très vite.")}"
 data-erreur="{attr("L'envoi n'a pas abouti. Écrivez-nous à " + EMAIL + ", nous vous envoyons le récap.")}">
<div class="champ"><label for="recap-email">Votre adresse e-mail</label><input type="email" id="recap-email" required autocomplete="email"></div>
<label class="champ-case"><input type="checkbox" id="recap-consent" required><span>J'accepte que MIA Intelligence conserve mon adresse e-mail pour m'envoyer le récap du workshop et me recontacter à ce sujet. Vos données ne sont jamais transmises à des tiers et vous pouvez demander leur suppression à tout moment en écrivant à {EMAIL}.</span></label>
<div class="groupe-btn">
<button type="submit" class="btn btn-plein" id="recap-submit">Recevoir le récap</button>
{rdv("Réserver un appel de 30 minutes", "btn btn-contour", "Page AIM")}
</div>
<p id="recap-message" role="status" aria-live="polite"></p>
</form>
</div>
</section>

<section class="section blanc">
<div class="contenu">
<div class="entete-section">
<p class="surtitre">Questions fréquentes</p>
<h2 class="titre">Vos questions {kw("sur le workshop.")}</h2>
</div>
{bloc_faq(FAQ_AIM)}
</div>
</section>
{appel_final(f"Et dans votre commerce ? {kw('Parlons-en.')}", "Trente minutes, gratuites et sans engagement.")}"""
    evenement = {
        "@context": "https://schema.org",
        "@type": "Event",
        "name": "Le Commerce de Demain — workshop IA",
        "startDate": "2026-09-25T14:00+02:00",
        "endDate": "2026-09-25T14:40+02:00",
        "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
        "description": typo_texte("Workshop de 40 minutes à l'AIM Marseille : une journée de commerce déroulée du matin au soir, avec l'intelligence artificielle au travail en direct. Sans slide, sans démo enregistrée, et deux moments où la salle a décidé de la suite."),
        "location": {"@type": "Place", "name": "Orange Vélodrome", "address": {
            "@type": "PostalAddress", "streetAddress": "3 boulevard Michelet", "addressLocality": "Marseille",
            "postalCode": "13008", "addressCountry": "FR"}},
        "superEvent": {"@type": "Event", "name": "AIM — Artificial Intelligence Marseille 2026",
                       "startDate": "2026-09-24", "endDate": "2026-09-25", "url": "https://aim-marseille.com/fr"},
        "performer": {"@type": "Person", "name": "Laëtitia Coloré",
                      "jobTitle": "Fondatrice de MIA Intelligence, Activatrice France Num", "sameAs": LINKEDIN},
        "organizer": {"@id": SITE + "/#organisation"},
    }
    page("aim/", "Le Commerce de Demain : workshop IA à l'AIM Marseille 2026 | MIA Intelligence",
         "Workshop « Le Commerce de Demain » à l'AIM Marseille, le 25 septembre 2026 : une journée de commerce, l'IA au travail en direct, sans slide ni démo enregistrée. La vidéo est en ligne.",
         corps, ld=[evenement, jsonld_faq(FAQ_AIM)], og_image="heros/atelier.jpg", priorite="0.6",
         scripts='\n<script src="/assets/js/aim.js" defer></script>')


def main():
    capsules = charger_capsules()
    page_accueil(capsules)
    page_audit()
    page_automatisation()
    page_formation()
    page_equipe()
    pages_capsules(capsules)
    page_contact()
    page_test()
    page_abonnement()
    page_aim()
    pages_legales()
    table = redirections(capsules)
    fichiers_referencement(capsules)
    print(f"{len(PAGES_SITEMAP)} pages indexables écrites, {len(table)} redirections.")


if __name__ == "__main__":
    main()
