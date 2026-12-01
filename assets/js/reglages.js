/*
  RÉGLAGES DU SITE — à compléter par Laëtitia.
  Ce fichier est le seul endroit à modifier pour brancher le paiement et le formulaire.

  1. lienPaiementAbonnement
     Lien de paiement (Revolut) de l'abonnement « Mon IA, ma boîte »
     (120 € par mois), entre les guillemets. Si ce champ est vide, le bouton de paiement mène à la page Contact.

  2. adresseFormulaire
     Coller ici l'adresse d'envoi du service de formulaire (Formspree, Web3Forms, Brevo…),
     entre les guillemets. Les messages doivent arriver sur contact@mia-intelligence.com.
     Tant que ce champ est vide, le bouton « Envoyer » ouvre la messagerie du visiteur
     avec un e-mail déjà rempli.
*/
window.MIA_REGLAGES = {
  lienPaiementAbonnement: "https://checkout.revolut.com/pay/14cde9ad-6672-478c-b720-1ae65b2b2761",
  adresseFormulaire: ""
};
