# Contenus du site MIA Intelligence

Les pages du site sont générées par `outils/construire.py`. Ne modifiez pas les fichiers `index.html` à la main : ils sont réécrits à chaque génération.

## Ajouter une capsule

1. Créer le fichier `contenu/capsules/capsule-N.html` (N = numéro de la capsule) avec le corps de l'article :
   - une réponse directe en 3 à 5 lignes dans `<div class="reponse"><h2>En bref</h2><p>…</p></div>` ;
   - des sections `<div class="section-card"><div class="section-header"><h2>Titre</h2></div><p>…</p></div>` ;
   - une FAQ de 5 à 8 questions : `<div class="faq-section"><h2>Questions fréquentes</h2><details class="faq-item"><summary>Question ?</summary><p>Réponse.</p></details>…</div>`.
   Le haut de page, la ligne « Capsule n° X — Mois Année — Dernière mise à jour », l'encadré final vers l'appel découverte, la navigation et le balisage FAQPage sont ajoutés automatiquement.
2. Ajouter une entrée à la fin de `contenu/capsules.json` (numéro, adresse, titre, mot-clé en italique, mois, dates, description).
3. Lancer `python3 outils/construire.py`. La capsule apparaît sur `/capsule-ia/`, sur l'accueil (les trois dernières) et dans `sitemap.xml`.

## Réglages à compléter

- Lien de paiement Stripe et adresse du formulaire : `assets/js/reglages.js`.
- Lien de réservation, épisodes des « Aventures de MIA » : en haut de `outils/construire.py`.

## Textes légaux

Dossier `contenu/legal/`. La page `/cgv/` attend le texte des conditions générales de vente.
