#!/usr/bin/env python3
"""Génère les pages « question de client » (/questions/…), et seulement elles.

Utilisation, depuis la racine du dépôt :
    python3 outils/questions.py

Les autres pages du site ne sont pas modifiées. Les informations sur l'entreprise
(données structurées) sont reprises de la page /contact/ en ligne, car elle est plus
à jour que outils/construire.py.
Pour ajouter une question : voir contenu/LISEZ-MOI.md.
"""
import html
import json
import re

import construire as c

QUESTIONS = json.loads((c.RACINE / "contenu" / "questions.json").read_text(encoding="utf-8"))


def organisation():
    contact = (c.RACINE / "contact" / "index.html").read_text(encoding="utf-8")
    bloc = re.search(r'<script type="application/ld\+json">(.*?)</script>', contact, re.S).group(1)
    return json.loads(bloc)


def texte_brut(fragment):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", fragment))).strip()


def bloc_video(q):
    if not q["video_youtube"]:
        return ""
    titre = c.attr(q["video_titre"])
    return f"""<div class="video-question">
<button type="button" class="short-avent" data-video="{q["video_youtube"]}" aria-label="Lire la vidéo {titre}"><img src="/assets/{q["video_image"]}.webp" alt="{titre}" width="540" height="960" loading="lazy" decoding="async"><span class="lecture" aria-hidden="true"></span></button>
<div>
<p class="surtitre">En vidéo, moins d'une minute</p>
<h2>Et si on ne les oubliait plus ?</h2>
<p>{q["video_texte"]}</p>
<p class="mention">Scénario fictif, pour illustrer ce que l'on fait. Vidéo créée avec l'IA.</p>
</div>
</div>"""


def page_question(q):
    chemin = f"questions/{q['slug']}/"
    url = f"{c.SITE}/{chemin}"
    fragment = (c.RACINE / "contenu" / "questions" / f"{q['slug']}.html").read_text(encoding="utf-8")
    faq = [(texte_brut(a), texte_brut(b))
           for a, b in re.findall(r"<summary>(.*?)</summary>(.*?)</details>", fragment, re.S)]
    fragment = fragment.replace("<!-- VIDEO -->", bloc_video(q))
    corps = f"""<section class="hero hero-page hero-simple">
<div class="contenu">
<div class="bloc">
<p class="surtitre">Vos questions</p>
<h1 class="hero-titre">{q["titre"]} {c.kw(q["mot_cle"])}</h1>
<p class="article-meta">Dernière mise à jour : {q["mise_a_jour_affichee"]}</p>
<p class="article-auteur">Par l'équipe de MIA Intelligence, à Saint-Maximin-la-Sainte-Baume (Var)</p>
</div>
<div class="hero-mascottes">{c.mascotte("renard", 120, lazy=False)}</div>
</div>
</section>
<article class="article">
{fragment}
<div class="encadre-final">
{c.mascotte("chouette", 100)}
<div class="texte">
<h2>On regarde ça {c.kw("ensemble ?")}</h2>
<p>On s'appelle 30 minutes. C'est gratuit, et on regarde ce qui vous fait perdre du temps.</p>
{c.rdv("Réserver mon appel de 30 minutes", origine="Question : " + q["slug"])}
</div>
</div>
</article>"""
    corps = corps.replace("La chouette de MIA", "Le hibou de MIA").replace("Le renard de MIA", "La renarde de MIA")
    article = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": c.typo_texte(f"{q['titre']} {q['mot_cle']}"),
        "description": c.typo_texte(q["description"]),
        "datePublished": q["date_publication"],
        "dateModified": q["date_mise_a_jour"],
        "inLanguage": "fr-FR",
        "mainEntityOfPage": url,
        "author": {"@id": c.SITE + "/#organisation"},
        "publisher": {"@id": c.SITE + "/#organisation"},
    }
    scripts = '\n<script src="/assets/js/avent.js" defer></script>' if q["video_youtube"] else ""
    c.page(chemin, q["titre_seo"], q["description"], corps, ld=[article, c.jsonld_faq(faq)], scripts=scripts)
    return url


def plan_du_site(url, maj):
    fichier = c.RACINE / "sitemap.xml"
    plan = re.sub(rf"  <url><loc>{re.escape(url)}</loc>.*?</url>\n", "", fichier.read_text(encoding="utf-8"))
    ligne = f"  <url><loc>{url}</loc><lastmod>{maj}</lastmod><priority>0.7</priority></url>\n"
    fichier.write_text(plan.replace("</urlset>", ligne + "</urlset>"), encoding="utf-8")


def main():
    donnees = organisation()
    c.jsonld_service = lambda: donnees
    for q in QUESTIONS:
        plan_du_site(page_question(q), q["date_mise_a_jour"])
    print(f"{len(QUESTIONS)} page(s) « question » écrite(s).")


if __name__ == "__main__":
    main()
